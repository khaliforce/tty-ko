"""Activate a tested build, preserving a stack of previous configurations."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

home = Path.home()
state = home / ".local/state/tty-ko"
cfg = home / ".config/tty-ko"
profile = home / ".profile"
latest = state / "latest"
files = {
    cfg / "start": "start",
    cfg / "login.sh": "login.sh",
    cfg / "keys.scm": "keys.scm",
    cfg / "launch": "launch",
    home / ".fbtermrc": "fbtermrc",
    home / ".config/btop/btop.conf": "btop.conf",
    home / ".config/btop/themes/TTY-Night.theme": "TTY-Night.theme",
}
paths = [*files, cfg / "current", cfg / "program", cfg / "version", profile]
hook = """
# BEGIN tty-ko
if [ -r "$HOME/.config/tty-ko/login.sh" ]; then
    . "$HOME/.config/tty-ko/login.sh"
fi
# END tty-ko
"""


def run(*args):
    subprocess.run(args, check=True)


def snapshot(dest):
    for path in paths:
        if path.is_symlink() and path != cfg / "current":
            raise SystemExit(f"Review symlink before installing: {path}")
        if path.exists() or path.is_symlink():
            target = dest / path.relative_to(home)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target, follow_symlinks=False)


def restore(dest):
    for path in reversed(paths):
        source = dest / path.relative_to(home)
        if source.is_symlink() or source.exists():
            path.unlink(missing_ok=True)
            shutil.copy2(source, path, follow_symlinks=False)
        else:
            path.unlink(missing_ok=True)


def login_text():
    text = profile.read_text() if profile.exists() else ""
    if hook in text:
        return text
    # Replace only the recognized legacy console block.
    pos = text.rfind('case "$-" in')
    if pos >= 0 and hashlib.sha256(text[pos:].encode()).hexdigest() == (
        "10468fea73b6c0a9bb29da6362fb531a36202896d2e012e043e316f9d3a96aa4"
    ):
        text = text[:pos]
    if "fbterm" in text or "# BEGIN tty-ko" in text:
        raise SystemExit("Review the existing fbterm login hook in ~/.profile first.")
    return text + hook


def rollback():
    if not latest.is_symlink():
        raise SystemExit("No active tty-ko snapshot.")
    dest = latest.resolve(strict=True)
    save = Path(tempfile.mkdtemp(prefix="removed-", dir=state))
    snapshot(save)
    if dest.parent != state or not dest.name.startswith("before-"):
        raise SystemExit("Unrecognized backup path.")
    program = f"/usr/local/libexec/fbterm-tty-ko-{os.getuid()}-{dest.name}"
    run("sudo", "rm", "-f", "--", program)
    restore(dest)
    latest.unlink()
    if (dest / "previous").is_symlink():
        latest.symlink_to((dest / "previous").resolve())
    print("Restored", dest, "Saved outgoing files in", save)


def install():
    text = login_text()
    out = (home / ".local/opt/tty-ko/candidate").resolve(strict=True)
    run("sha256sum", "-c", out / "checksums")
    version = subprocess.check_output(
        ["dpkg-query", "-W", "-f=${Version}", "fbterm"], text=True)
    if not version:
        raise SystemExit("Install Debian fbterm first.")
    state.mkdir(parents=True, exist_ok=True)
    dest = Path(tempfile.mkdtemp(prefix="before-", dir=state))
    snapshot(dest)
    if latest.is_symlink():
        (dest / "previous").symlink_to(latest.resolve())
    program = f"/usr/local/libexec/fbterm-tty-ko-{os.getuid()}-{dest.name}"
    run("sudo", "install", "-D", "-o", "root", "-g", str(os.getgid()),
        "-m", "0750", out / "fbterm", program)
    try:
        run("sudo", "/usr/sbin/setcap", "cap_sys_tty_config=ep", program)
        for path, name in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(Path("config") / name, path)
            path.chmod(0o700 if name in ("launch", "start") else 0o600)
        (cfg / "program").write_text(program + "\n")
        (cfg / "version").write_text(version + "\n")
        (cfg / "current").unlink(missing_ok=True)
        (cfg / "current").symlink_to(out)
        profile.write_text(text)
        run("sh", "-n", profile)
        link = dest / "active"
        link.symlink_to(dest)
        link.replace(latest)
    except BaseException:
        restore(dest)
        run("sudo", "rm", "-f", "--", program)
        raise
    print("Installed for the next login. Backup:", dest)


if os.geteuid() == 0:
    raise SystemExit("Use your regular account.")
os.umask(0o077)
{"install": install, "rollback": rollback}[sys.argv[1]]()
