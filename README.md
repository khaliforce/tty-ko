# tty-ko — Korean input, True Color and mouse support on Linux consoles

[한국어](README.ko.md) · [FbTerm fork](https://github.com/khaliforce/fbterm)

Run `tty-ko` on a Debian 13 virtual console to read Korean filenames and type Hangul without starting a desktop. It pairs patched FbTerm with uim-fep 2.0.2 and Byeoru. Type `exit` to return to your original shell.

## What improves

- **Local installation** — Run the patched `~/.local/bin/fbterm` with its own manual and terminfo entry. Applications can detect 256 colors and, on supported displays, True Color. No Debian fbterm package is required.
- **Hangul input** — Toggle with Hangul, Right Alt, Ctrl+Space or Shift+Space. Check the current mode on the last line. Cancelling an unfinished syllable restores the background beneath it.
- **Mouse input during composition** — Click, drag and scroll in mouse-aware applications without inserting mouse reports into the text you are typing.
- **Display** — Use bright ANSI colors, 256 colors and 24-bit RGB. The FbTerm patches handle OSC color queries, prevent stray control characters in Herdr and Codex and fix stale frames on Intel i915 consoles.
- **Fonts and monitoring** — Read Korean text in Noto Sans Mono CJK KR. The installer configures btop with its Default theme and Braille graphs.
- **Independent consoles** — Start manually on tty1 and keep tty3 available for a plain shell or [tty-open](https://github.com/khaliforce/tty-gui). New installations leave login startup files alone.
- **Recovery** — The installer checks pinned sources, builds and tests the patches, and backs up your settings before activation. Use `./uninstall.sh` to restore the previous configuration.

## Install

The FbTerm and uim builds each use `nproc` to select the number of parallel jobs available to the process. Both builds and the PTY checks passed on Debian 13 amd64 and Armbian riscv64 (MangoPi MQ Pro). Physical console output on the MQ Pro still needs a connected display. If space in `/tmp` is limited, run `TMPDIR=/var/tmp ./install.sh`.

Use a regular Bash login with sudo, a UTF-8 locale, network access and a
working Linux framebuffer. Keep a second login available for recovery.
Close btop first so it cannot save its previous settings over the new ones.
Use a private primary group, as on a standard Debian user account. Review
the scripts before granting sudo access.

~~~sh
sudo apt-get update
sudo apt-get install git ca-certificates
git clone https://github.com/khaliforce/tty-ko.git
cd tty-ko
./install.sh
./check.sh
~~~

The installer fetches both source trees and their submodules over HTTPS.
No previous fbterm or uim checkout is needed.

The installer installs the packages in `packages.txt` and adds
`packages-x86.txt` on amd64/i386. It compiles both programs as the login
user, runs the regression checks, then activates them. For separate steps
run `./dependencies.sh`, `./build.sh`, then `./install.sh --candidate`.
Only activate a candidate after a successful build. A failed rebuild
leaves the last successful candidate selected.

## Host setup and first login

1. Check `locale charmap` for UTF-8. The original system used
   `LANG=ko_KR.UTF-8`. To recreate that locale, install `locales` and run
   `sudo dpkg-reconfigure locales`, select `ko_KR.UTF-8` and log in again.
   A UTF-8 English locale also supports Korean input.
2. Check `ls -l /dev/fb0` and `id`. If the device belongs to the video
   group and your account needs access, use `sudo usermod -aG video "$USER"`
   and start a fresh login. Membership gives access to graphics devices.
   The launcher needs read and write access to the framebuffer.
3. For mouse support, check `systemctl status gpm` and `/dev/gpmctl`.
   The reference machine used `device=/dev/input/mice`, `type=exps2` and
   `repeat_type=none` in `/etc/gpm.conf`. Use `sudo dpkg-reconfigure gpm`
   if needed and restart the service. Device settings are host-specific.
4. Run `tty-ko` on a plain Linux virtual console. If it is not on PATH,
   run `~/.local/bin/tty-ko`. SSH and nested terminal sessions are rejected.
5. Check the patched executable with `getcap ~/.local/bin/fbterm`.
   Run `exit` to leave the session. Other consoles are independent.

## Acceptance checks

* Toggle with Hangul or Right Alt. Ctrl+Space and Shift+Space are mapped
  in Byeoru as well. In Korean mode type `gksrmf` and confirm **한글**.
  Toggle back, check ordinary Latin keys, then switch VTs and back.
  The keyboard patch changes system key bindings on the active VT.
  The supplied ~/.fbtermrc enables both `hangul-ctrl-space=yes` and
  `right-alt-ctrl-space=yes`. Set `right-alt-ctrl-space=no` to keep AltGr.
  Restart FbTerm after changing these settings.
* Run the following and check for readable text with no stray escape payloads.

~~~sh
printf '\033[38;5;214mIndexed\033[0m  \033[38;2;12;11;255m한글 RGB\033[0m\n'
printf '\033]8;;https://example.org\033\\link\033]8;;\033\\\n'
btop
~~~

* Check the Default theme, Braille graphs, clicks, drag/release and
  wheel input in a mouse-aware application. Repeat while composing Hangul.
  RGB output depends on the framebuffer depth. `./check.sh` reports missing
  hardware or gpm separately. Containers cannot verify these physical checks.

## What is installed

| Path | Purpose |
| --- | --- |
| `~/.local/opt/tty-ko/build.*` | Private uim prefix, fbterm binary and checksums per build |
| `~/.local/bin/fbterm` | Root-owned 0750 copy, primary group, `cap_sys_tty_config=ep` for key mapping |
| `~/.config/tty-ko/` | Session script, current build link and Byeoru keys |
| `~/.terminfo/f/fbterm` | Local 256-color entry with RGB capabilities and Linux function keys |
| `~/.local/share/man/man1/fbterm.1` | Updated manual, available via `man fbterm` |
| `~/.fbtermrc` | Noto Sans Mono CJK KR, size 20, width 10, 1000 history lines |
| `~/.config/btop/` | btop.conf and the optional themes/TTY-Night.theme |
| `~/.local/bin/tty-ko` | Manual launcher for the current user |
| `~/.local/state/tty-ko/` | Private snapshots for rollback |

The launcher always runs `~/.local/bin/fbterm`. The installer leaves any
Debian fbterm package alone. It needs a home filesystem that supports
file capabilities. If uim-fep fails, the start script opens interactive Bash.

Inside the session, `echo "$TERM $COLORTERM"` should print `fbterm truecolor`
on a 24-bit or deeper framebuffer. `tput colors` should print `256`.
If the terminfo entry is unavailable, FbTerm uses `linux` and clears
`COLORTERM`. Run `FBTERM_TERM=linux tty-ko` for compatibility mode.
On hosts without this entry, use `TERM=linux ssh host` for the connection.

## Recovery and upgrades

A fresh installation leaves `~/.profile` unchanged. Upgrades remove the
recognized login block from earlier versions and back up the previous
configuration, including any existing launcher. No startup flag is needed.

Run `./uninstall.sh` once per activation to restore the previous managed
files and move the outgoing binary into the snapshot. It saves outgoing
files in `removed-*` first. Review any edits made since activation,
especially the profile on legacy upgrades. Packages, groups, locales, build folders and
snapshots remain. Do not move the compiled uim prefix or remove builds
still referenced by a snapshot. Rebuild after a home directory change.

Before upgrading Debian, keep the prior repository
revision. On the new release check package names, framebuffer access, gpm
and terminfo. Run the three separate steps above, then `./check.sh` and
the VT checks.
Debian 14 has not been validated. A new Debian package version does not
automatically port the personal patches to new source code.

## Repeat the clean-room test

Run `./tests/debian13.sh` on a Docker host with internet access. The script
builds the local image `tty-ko-test:debian13` from
[`tests/Dockerfile.debian13`](tests/Dockerfile.debian13). It checks for a
newer Debian 13 base and reuses cached layers when possible.

Each run mounts the checkout read-only in a fresh container. The test
installs tty-ko as the test user, checks the software, then verifies
reinstallation and rollback, including the old login configuration.
Docker removes the container on exit and keeps the named image for reuse.
Normal tty-ko sessions do not use Docker.
The 1024 soft file descriptor limit applies only to the PTY test, so a
container with an unusually high default limit can start the child promptly.

## Source provenance

| Program | Pinned base | Personal source |
| --- | --- | --- |
| fbterm 1.7-5 | [Debian 09d702f](https://salsa.debian.org/debian/fbterm/-/commit/09d702fac9310d6035948eeb4a660987633988f6) | [3531d592](https://github.com/khaliforce/fbterm/commit/3531d5929410dcd0f822fa6355a6b2271bb31b7f) on `feat/tty-korean-color-mouse` |
| uim 2.0.2 | `83323ea5` | [b6a8999f](https://github.com/khaliforce/uim/commit/b6a8999fac16336b9e63240c7933a5e30bcc2ea9) on `fix/fep-mouse-reports` |

`versions` and `patches/` pin the source independently of branch movement.
The build verifies the entire patched fbterm tree, applies the Debian series,
then builds with Autotools and GPM and runs `make check`. It verifies the entire patched uim tree
and builds the console components with Meson, SigScheme and libgcroots.
`tests/tty.cpp` exercises color parsing, Korean text, OSC and SGR mouse
reports. `tests/fep.py` drives a pseudo-terminal through Byeoru with mixed
keyboard and mouse events. These checks live here, outside the fbterm fork.

To update, review the source diffs first. With sibling checkouts on the
desired commits, run the following from this directory.

~~~sh
. ./versions
git -C ../fbterm diff --binary "$FB_BASE" HEAD -- src terminfo doc/fbterm.1.in debian > patches/fbterm.patch
(
    export GIT_INDEX_FILE="$(mktemp -d)/index"
    trap 'rm -f "$GIT_INDEX_FILE" && rmdir "$(dirname "$GIT_INDEX_FILE")"' EXIT
    git -C ../fbterm read-tree "$FB_BASE"
    git -C ../fbterm apply --cached "$PWD/patches/fbterm.patch"
    git -C ../fbterm write-tree
)
git -C ../uim diff --binary "$UIM_BASE" HEAD > patches/uim.patch
git -C ../uim rev-parse HEAD 'HEAD^{tree}'
~~~

Record those three hashes as `FB_TREE`, `UIM_COMMIT` and `UIM_TREE`.
Update the links above. If rebasing onto new bases, update both base
hashes first. Rebuild, test and commit the patches and pins together.
