# tty-ko 사용법

Debian 13의 텍스트 콘솔에서 한글 파일명을 읽고 한글을 입력할 수 있도록
FbTerm과 uim-fep(벼루)를 함께 실행합니다. 패치에는 터미널 색상, 마우스 입력과
한글 조합 취소 시 배경 복원에 필요한 변경이 포함되어 있습니다.

**로그인하면 기존 셸이 열립니다.** 한글이 필요한 콘솔에서만 다음 명령을 실행하세요.

```sh
tty-ko
```

셸에서 `exit`를 입력하면 원래 콘솔로 돌아옵니다. 다른 콘솔에서는 기본 셸을 그대로 쓰거나
[tty-gui](https://github.com/khaliforce/tty-gui)의 `tty-open`으로 그래픽 프로그램을 실행할 수 있습니다.
FbTerm 안에서 `tty-ko`를 중복 실행하거나 SSH를 통해 실행할 수는 없습니다.

## 설치

Debian 13 amd64에서 UTF-8 로캘, Bash, sudo 권한과 네트워크 연결이 필요합니다.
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

저장소가 비공개인 경우 접근 권한이 있는 계정에서 `gh repo clone khaliforce/tty-ko`를
사용할 수 있습니다. 설치 중 패키지 설치와 실행 파일 권한 설정에 sudo를 사용합니다.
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
- 배포판의 FbTerm 패키지 버전이 달라지면 기본 실행 파일을 사용합니다.
  이 경우 패치 기능을 쓰려면 빌드와 검증을 다시 진행하세요.

저장소에서 `./uninstall.sh`를 실행하면 직전 설치 전의 파일로 복원합니다.
이전 버전으로 복원하면 그때의 로그인 설정도 돌아올 수 있습니다.
백업은 `~/.local/state/tty-ko/`에 남으며 패키지, 그룹, 로캘과 빌드 디렉터리는 유지됩니다.

빌드 절차와 패치 출처는 [영문 문서](README.md#source-provenance)를 참고하세요.
