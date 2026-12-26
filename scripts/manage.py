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
manual = home / ".local/bin/tty-ko"
program = manual.with_name("fbterm")
assets = {
    home / ".terminfo/f/fbterm": "terminfo/f/fbterm",
    home / ".local/share/man/man1/fbterm.1": "fbterm.1",
}
latest = state / "latest"
files = {
    cfg / "start": "start",
    cfg / "keys.scm": "keys.scm",
    manual: "tty-ko",
    home / ".fbtermrc": "fbtermrc",
    home / ".config/btop/btop.conf": "btop.conf",
    home / ".config/btop/themes/TTY-Night.theme": "TTY-Night.theme",
}
paths = [*files, cfg / "current", cfg / "program", cfg / "version"]
legacy_files = [profile, cfg / "login.sh", cfg / "launch"]
legacy_hook = """
# BEGIN tty-ko
if [ -r "$HOME/.config/tty-ko/login.sh" ]; then
    . "$HOME/.config/tty-ko/login.sh"
fi
# END tty-ko
"""


def run(*args):
    subprocess.run(args, check=True)


def snapshot(dest, *, migrate=False):
    (dest / "manual-only").touch()
    for path in paths + list(assets) + (legacy_files if migrate else []):
        if path.is_symlink() and path != cfg / "current":
            raise SystemExit(f"Review symlink before installing: {path}")
        if path.exists() or path.is_symlink():
            target = dest / path.relative_to(home)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target, follow_symlinks=False)


def restore(dest):
    # 이전 설치본의 백업에는 수동 실행기가 없고 로그인 설정은 항상 포함된다.
    legacy = not (dest / "manual-only").exists()
    managed = [path for path in paths if not legacy or path != manual]
    if (dest / "local-fbterm").exists():
        managed.extend(assets)
        if (dest / "fbterm").exists():
            (dest / "fbterm").replace(program)
        else:
            program.unlink(missing_ok=True)
    if legacy or (dest / ".profile").exists():
        managed.extend(legacy_files)
    for path in reversed(managed):
        source = dest / path.relative_to(home)
        if source.is_symlink() or source.exists():
            path.unlink(missing_ok=True)
            shutil.copy2(source, path, follow_symlinks=False)
        else:
            path.unlink(missing_ok=True)


def migrated_profile():
    text = profile.read_text() if profile.exists() else ""
    if legacy_hook in text:
        return text.replace(legacy_hook, "")
    # 과거 단독 설치가 덧붙인 블록은 내용이 정확히 일치할 때만 제거한다.
    pos = text.rfind('case "$-" in')
    if pos >= 0 and hashlib.sha256(text[pos:].encode()).hexdigest() == (
        "10468fea73b6c0a9bb29da6362fb531a36202896d2e012e043e316f9d3a96aa4"
    ):
        return text[:pos]
    if "# BEGIN tty-ko" in text or "tty_ko_program=" in text:
        raise SystemExit("Review the existing fbterm login hook in ~/.profile first.")
    return None


def rollback():
    if not latest.is_symlink():
        raise SystemExit("No active tty-ko snapshot.")
    dest = latest.resolve(strict=True)
    save = Path(tempfile.mkdtemp(prefix="removed-", dir=state))
    snapshot(save, migrate=(dest / ".profile").exists() or not (dest / "manual-only").exists())
    if dest.parent != state or not dest.name.startswith("before-"):
        raise SystemExit("Unrecognized backup path.")
    if (dest / "local-fbterm").exists():
        if program.exists():
            program.replace(save / "fbterm")
    else:
        old = f"/usr/local/libexec/fbterm-tty-ko-{os.getuid()}-{dest.name}"
        run("sudo", "rm", "-f", "--", old)
    restore(dest)
    latest.unlink()
    if (dest / "previous").is_symlink():
        latest.symlink_to((dest / "previous").resolve())
    print("Restored", dest, "Saved outgoing files in", save)


def install():
    text = migrated_profile()
    out = (home / ".local/opt/tty-ko/candidate").resolve(strict=True)
    run("sha256sum", "-c", out / "checksums")
    if program.is_symlink() or (program.exists() and not program.is_file()):
        raise SystemExit(f"Review existing path before installing: {program}")
    for name in assets.values():
        if not (out / name).is_file():
            raise SystemExit("Rebuild the candidate with ./build.sh first.")
    program.parent.mkdir(parents=True, exist_ok=True)
    state.mkdir(parents=True, exist_ok=True)
    dest = Path(tempfile.mkdtemp(prefix="before-", dir=state))
    snapshot(dest, migrate=text is not None)
    if latest.is_symlink():
        (dest / "previous").symlink_to(latest.resolve())
    try:
        # Rename the previous inode so rollback preserves ownership and capabilities.
        with tempfile.TemporaryDirectory(dir=program.parent) as stage:
            helper = Path("scripts/stage-fbterm.sh").resolve()
            with (out / "fbterm").open("rb") as source:
                subprocess.run(["sudo", "/bin/sh", helper, str(os.getgid())],
                               stdin=source, cwd=stage, check=True)
            staged = Path(stage) / "fbterm"
            run("cmp", staged, out / "fbterm")
            (dest / "local-fbterm").touch()
            if program.exists():
                try:
                    program.replace(dest / "fbterm")
                except OSError:
                    (dest / "local-fbterm").unlink()
                    raise
            staged.replace(program)
        for path, name in assets.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.unlink(missing_ok=True)
            shutil.copyfile(out / name, path)
        for path, name in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(Path("config") / name, path)
            path.chmod(0o700 if name in ("tty-ko", "start") else 0o600)
        (cfg / "program").unlink(missing_ok=True)
        (cfg / "version").unlink(missing_ok=True)
        (cfg / "current").unlink(missing_ok=True)
        (cfg / "current").symlink_to(out)
        if text is not None:
            profile.write_text(text)
            run("sh", "-n", profile)
            for old in legacy_files[1:]:
                old.unlink(missing_ok=True)
        link = dest / "active"
        link.symlink_to(dest)
        link.replace(latest)
    except BaseException:
        restore(dest)
        raise
    print("Installed. Run tty-ko from a local console. Backup:", dest)


if os.geteuid() == 0:
    raise SystemExit("Use your regular account.")
os.umask(0o077)
{"install": install, "rollback": rollback}[sys.argv[1]]()
