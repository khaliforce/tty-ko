# tty-ko — Korean input, True Color and mouse support on Linux consoles

[한국어](README.ko.md) · [FbTerm fork](https://github.com/khaliforce/fbterm)

Run `tty-ko` on a Debian 13 virtual console to read Korean filenames and type Hangul without starting a desktop. It pairs patched FbTerm with uim-fep 2.0.2 and Byeoru. Type `exit` to return to your original shell.

## What improves

- **Hangul input** — Toggle with Hangul, Right Alt, Ctrl+Space or Shift+Space. Check the current mode on the last line. Cancelling an unfinished syllable restores the background beneath it.
- **Mouse input during composition** — Click, drag and scroll in mouse-aware applications without inserting mouse reports into the text you are typing.
- **Display** — Use bright ANSI colors, 256 colors and 24-bit RGB. The FbTerm patches handle OSC color queries, prevent stray control characters in Herdr and Codex and fix stale frames on Intel i915 consoles.
- **Fonts and monitoring** — Read Korean text in Noto Sans Mono CJK KR. The installer configures btop with its Default theme and Braille graphs.
- **Independent consoles** — Start manually on tty1 and keep tty3 available for a plain shell or [tty-open](https://github.com/khaliforce/tty-gui). New installations leave login startup files alone.
- **Recovery** — The installer checks pinned sources, builds and tests the patches, and backs up your settings before activation. Use `./uninstall.sh` to restore the previous configuration.

## Install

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
5. Check the patched executable path with `cat ~/.config/tty-ko/program`.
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
| `/usr/local/libexec/fbterm-tty-ko-UID-before-*` | Root-owned 0750 copy, primary group, `cap_sys_tty_config=ep` for key mapping |
| `~/.config/tty-ko/` | Launchers, current build link, package version, binary path and Byeoru keys |
| `~/.fbtermrc` | Noto Sans Mono CJK KR, size 20, width 10, 1000 history lines |
| `~/.config/btop/` | btop.conf and the optional themes/TTY-Night.theme |
| `~/.local/bin/tty-ko` | Manual launcher for the current user |
| `~/.local/state/tty-ko/` | Private snapshots for rollback |

The existing Debian fbterm package supplies terminfo and a fallback.
If its version changes or the custom copy disappears, the launcher
warns and uses `/usr/bin/fbterm`. If uim-fep fails, the start script opens
interactive Bash. Earlier standalone binaries remain separate.
Runtime sockets, previous backups and unrelated shell settings are excluded.

## Recovery and upgrades

A fresh installation leaves `~/.profile` unchanged. Upgrades remove the
recognized login block from earlier versions and back up the previous
configuration, including any existing launcher. No startup flag is needed.

Run `./uninstall.sh` once per activation to restore the previous managed
files and remove the corresponding privileged binary. It saves outgoing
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

Run `./tests/debian13.sh` on a Docker host with internet access. It mounts
this checkout read-only, creates a disposable account inside Debian 13,
installs from scratch, verifies the software and checks that rollback
restores the original profile and manual launcher after a legacy upgrade. It does not pass host devices to Docker.
The 1024 soft file descriptor limit applies only to the PTY test, so a
container with an unusually high default limit can start the child promptly.

## Source provenance

| Program | Pinned base | Personal source |
| --- | --- | --- |
| fbterm 1.7-5 | [Debian 09d702f](https://salsa.debian.org/debian/fbterm/-/commit/09d702fac9310d6035948eeb4a660987633988f6) | [e7af2397](https://github.com/khaliforce/fbterm/commit/e7af239745247caf1112913c405980158a787d5c) on `feat/tty-korean-color-mouse` |
| uim 2.0.2 | `83323ea5` | [b6a8999f](https://github.com/khaliforce/uim/commit/b6a8999fac16336b9e63240c7933a5e30bcc2ea9) on `fix/fep-mouse-reports` |

`versions` and `patches/` pin the source independently of branch movement.
The build verifies the patched fbterm src tree, applies the Debian series,
then builds with Autotools and GPM and runs `make check`. It verifies the entire patched uim tree
and builds the console components with Meson, SigScheme and libgcroots.
`tests/tty.cpp` exercises color parsing, Korean text, OSC and SGR mouse
reports. `tests/fep.py` drives a pseudo-terminal through Byeoru with mixed
keyboard and mouse events. These checks live here, outside the fbterm fork.

To update, review the source diffs first. With sibling checkouts on the
desired commits, run the following from this directory.

~~~sh
. ./versions
git -C ../fbterm diff --binary "$FB_BASE" HEAD -- src > patches/fbterm.patch
git -C ../fbterm rev-parse HEAD:src
git -C ../uim diff --binary "$UIM_BASE" HEAD > patches/uim.patch
git -C ../uim rev-parse HEAD 'HEAD^{tree}'
~~~

Record those three hashes as `FB_SRC`, `UIM_COMMIT` and `UIM_TREE`.
Update the links above. If rebasing onto new bases, update both base
hashes first. Rebuild, test and commit the patches and pins together.
