# tty-ko — Linux 콘솔에서 한글 입력, 트루컬러, 마우스 지원

[English](README.md) · [FbTerm 개선판](https://github.com/khaliforce/fbterm/blob/feat/tty-korean-color-mouse/README.ko.md)

Debian 13 가상 콘솔에서 `tty-ko`를 실행하면 데스크톱을 시작하지 않고도 한글 파일명을 읽고 한글을 입력할 수 있습니다. 개선한 FbTerm과 uim-fep 2.0.2의 벼루 입력기를 함께 실행합니다. 셸에서 `exit`를 입력하면 원래 콘솔로 돌아옵니다.

## 달라진 점

- **사용자별 설치** — Debian fbterm 패키지 없이 개선판을 `~/.local/bin/fbterm`에 설치합니다. 전용 설명서와 terminfo를 제공하며 앱이 256색과 지원 화면의 트루컬러를 자동으로 감지할 수 있습니다.
- **한글 입력** — 한영 키, 오른쪽 Alt, Ctrl+Space 또는 Shift+Space로 전환하고 마지막 줄에서 입력 모드를 확인할 수 있습니다. 조합 중인 글자를 지우면 검은 네모가 남지 않고 원래 배경색이 돌아옵니다.
- **한글 조합 중 마우스 사용** — 마우스를 지원하는 앱에서 클릭하거나 드래그하고 휠을 돌려도 입력란에 마우스 제어 문자가 섞이지 않습니다.
- **화면 표시** — 밝은 ANSI 색상, 256색, 24비트 RGB와 OSC 색상 질의를 지원합니다. Herdr와 Codex에서 제어 문자가 남는 현상과 Intel i915 콘솔에서 화면 갱신이 늦는 문제를 고쳤습니다.
- **글꼴과 시스템 모니터** — 한글 표시에 Noto Sans Mono CJK KR을 사용하고 btop에 기본 테마와 브라유 그래프를 적용합니다.
- **콘솔별 수동 실행** — tty1에서만 `tty-ko`를 실행하고 tty3에서는 기본 셸이나 [tty-open](https://github.com/khaliforce/tty-gui)을 사용할 수 있습니다. 새로 설치할 때 로그인 시작 파일을 변경하지 않습니다.
- **설정 복원** — 설치 스크립트가 고정된 소스를 검증하고 패치를 빌드·테스트한 뒤 기존 설정을 백업합니다. `./uninstall.sh`로 이전 설정을 복원할 수 있습니다.

## 설치

FbTerm과 uim을 빌드할 때마다 `nproc`로 현재 프로세스가 사용할 수 있는 CPU 수를 확인해 병렬 작업 수로 사용합니다. Debian 13 amd64와 Armbian riscv64(MangoPi MQ Pro)에서 빌드와 가상 터미널 검사를 통과했습니다. MQ Pro의 실제 화면 출력은 아직 확인하지 못했습니다. `/tmp` 공간이 작으면 `TMPDIR=/var/tmp ./install.sh`를 실행하세요.

설치에는 UTF-8 로캘, Bash, sudo 권한과 네트워크 연결이 필요합니다.
설치 전에 btop을 닫고 다른 콘솔에서 로그인할 수 있는지 확인하세요.
설치 스크립트는 일반 사용자로 실행합니다.

```sh
sudo apt-get update
sudo apt-get install git ca-certificates
git clone https://github.com/khaliforce/tty-ko.git
cd tty-ko
./install.sh
./check.sh
```

설치 중 패키지 설치와 실행 파일 권한 설정에 sudo를 사용합니다.
소스와 패치를 검증하고 빌드한 뒤 현재 계정의 설정을 백업합니다.

- `tty-ko`를 찾지 못하면 `~/.local/bin/tty-ko`로 실행하거나
  `export PATH="$HOME/.local/bin:$PATH"`로 경로를 추가하세요.
- `locale charmap`의 출력이 `UTF-8`인지 확인하세요. 영문 UTF-8 로캘도 지원합니다.
- `ls -l /dev/fb0`로 프레임버퍼를 확인하세요. 장치 소유 그룹이 `video`이고
  읽기와 쓰기 권한이 필요할 때만 `sudo usermod -aG video "$USER"`를 실행한 뒤 다시 로그인하세요.
- 마우스는 GPM을 사용합니다. `systemctl status gpm`과 `/dev/gpmctl`을 확인하세요.
  장치에 따라 `sudo dpkg-reconfigure gpm`으로 설정을 조정할 수 있습니다.

## 입력과 화면

| 기능 | 사용 방법 |
| --- | --- |
| 한영 전환 | 한영 키 또는 오른쪽 Alt, Ctrl+Space, Shift+Space |
| 한글 입력 확인 | 한글 모드에서 `gksrmf`를 입력해 **한글**이 표시되는지 확인 |
| 조합 취소 | Backspace로 조합을 지운 뒤 원래 배경색이 돌아오는지 확인 |
| 마우스 | 마우스를 지원하는 앱에서 클릭·드래그·휠을 한글 조합 중에도 확인 |
| 화면 모니터링 | `btop`의 기본 테마와 브라유 그래프 확인 |
| 콘솔 복귀 | 실행 중인 프로그램을 닫고 셸에서 `exit` 입력 |

오른쪽 Alt를 AltGr로 쓰는 키보드는 `~/.fbtermrc`에서
`right-alt-ctrl-space=no`로 바꾸고 FbTerm을 다시 시작하세요.

## 변경되는 파일과 복원

- `~/.local/bin/tty-ko`에 수동 실행 명령을 설치합니다.
- `~/.config/tty-ko/`에는 입력기 설정과 현재 빌드를 가리키는 링크가 저장됩니다.
- 기존 `~/.fbtermrc`와 btop 설정 및 테마를 백업한 뒤 저장소의 기본값을 적용합니다.
- 직접 빌드한 FbTerm은 키 매핑을 위해 `cap_sys_tty_config=ep` 권한을 사용합니다.
  실행 파일은 root와 설치 사용자의 기본 그룹만 실행할 수 있으므로 개인 기본 그룹을 권장합니다.
- 새 설치에서는 `~/.profile`을 변경하지 않습니다. 이전 버전에서 설치한 자동 실행 블록을
  확인할 수 있을 때만 백업 후 제거합니다. 별도의 자동 실행 제어 파일은 필요 없습니다.
- 실행기는 항상 `~/.local/bin/fbterm`을 사용합니다. Debian의 fbterm 패키지를 설치하거나 삭제하지 않습니다. 홈 파일시스템에서 파일 권한 기능을 지원해야 합니다.
- `~/.terminfo/f/fbterm`에 256색과 RGB 정의를, `~/.local/share/man/man1/fbterm.1`에 `man fbterm` 설명서를 설치합니다.

24비트 이상 프레임버퍼에서는 실행 후 `echo "$TERM $COLORTERM"`으로 `fbterm truecolor`를, `tput colors`로 `256`을 확인할 수 있습니다.
terminfo 항목을 찾지 못하면 `TERM=linux`로 돌아가고 `COLORTERM`은 해제됩니다.
호환 모드는 `FBTERM_TERM=linux tty-ko`로 선택합니다. 원격 장비에 해당 항목이 없으면 `TERM=linux ssh host`로 접속하세요.

저장소에서 `./uninstall.sh`를 실행하면 직전 설치 전의 파일로 복원합니다.
이전 버전으로 복원하면 그때의 로그인 설정도 돌아올 수 있습니다.
백업은 `~/.local/state/tty-ko/`에 남으며 패키지, 그룹, 로캘과 빌드 디렉터리는 유지됩니다.

빌드 절차와 패치 출처는 [영문 문서](README.md#source-provenance)를 참고하세요.

## Debian 13 설치 테스트

인터넷에 연결된 Docker 호스트에서 `./tests/debian13.sh`를 실행하세요.
스크립트가 [테스트용 Dockerfile](tests/Dockerfile.debian13)로 로컬 이미지
`tty-ko-test:debian13`을 만듭니다. Debian 13 기본 이미지의 갱신 여부를 확인하고
가능한 경우 기존 빌드 캐시를 사용합니다.

매번 새 컨테이너에 저장소를 읽기 전용으로 연결한 뒤 테스트 계정으로 신규 설치,
기능 검사, 재설치, 이전 로그인 설정 복원을 검증합니다. 종료하면 컨테이너는
자동으로 삭제되고 전용 이미지는 남습니다. 평소 `tty-ko` 실행에는 Docker가 필요 없습니다.
