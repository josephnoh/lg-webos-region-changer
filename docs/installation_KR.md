# 설치 및 TV 준비

[English](installation.md) · [프로젝트 소개](../README_KR.md) · [v0.1.1 다운로드](https://github.com/josephnoh/lg-webos-region-changer/releases/tag/v0.1.1)

Mac 앱 설치와 TV 접속 준비는 별개입니다. 앱을 설치하고 여는 것만으로 TV가 변경되지는 않습니다. 국가 변경에는 **사용 권한이 있는 Root SSH 연결**이 필요합니다. Homebrew 아이콘이나 Developer Mode 계정이 있다는 사실만으로 준비가 끝난 것은 아닙니다.

## Mac 앱 설치

1. **Apple 메뉴 → 이 Mac에 관하여**에서 칩을 확인합니다. Apple 칩은 `arm64.dmg`, Intel 프로세서는 `x86_64.dmg`를 받습니다. macOS 13 이상이 필요합니다.
2. [v0.1.1 릴리스](https://github.com/josephnoh/lg-webos-region-changer/releases/tag/v0.1.1)에서 DMG를 내려받아 열고, 앱을 Applications에 복사합니다. APP ZIP도 사용할 수 있습니다. 소스 압축 파일은 개발자용입니다. `SHA256SUMS.txt`는 배포 파일의 체크섬 목록입니다.
3. Applications에서 앱을 실행합니다. 미리보기 앱은 임시 서명 상태이며 **Apple 공증을 받지 않았습니다**. 출처를 확인한 후 macOS가 안내하면 **시스템 설정 → 개인정보 보호 및 보안 → 그래도 열기**를 사용합니다. macOS 보안 기능 전체를 끌 필요는 없습니다.
4. 로컬 네트워크 권한을 요청하면 허용합니다. TV 전원을 켜고 두 기기를 같은 공유기의 사설 IPv4 네트워크에 연결합니다. 게스트 Wi-Fi, 기기 간 통신 차단, VPN 경로가 연결에 영향을 줄 수 있습니다.

일반 앱 사용에는 Python·Node 설치가 필요하지 않습니다. 외부 Root 도구는 별도 준비물이 있으며 이 배포본에 포함되지 않습니다.

## 현재 상태에 맞는 경로 선택

| 확인된 상태 | 다음 단계 |
|---|---|
| 기존에 승인된 Root SSH 접속이 됩니다 | Homebrew 설치를 건너뛰고 [최초 조회](#최초-연결은-조회만)로 이동합니다. |
| Homebrew Channel이 있습니다 | [Homebrew의 Root·SSH 상태](#homebrew-channel과-root-ssh)를 확인합니다. |
| 예전에 Root했거나 현재 Root 여부를 판단할 수 없습니다 | LG Developer Mode를 설치하지 마세요. TV 홈 화면, 이전 설치 기록, 기존 접속 정보를 먼저 확인합니다. |
| Root하지 않은 TV에서 앱 개발·설치만 원합니다 | [Developer Mode 경로](#root하지-않은-tv의-developer-mode)를 사용합니다. 국가 변경은 할 수 없습니다. |
| Root하지 않은 TV에서 Root 권한을 준비합니다 | 정확한 지원 여부와 [Root 준비 안내](#root와-homebrew-준비)를 확인합니다. |

**Homebrew Channel이 보이지 않거나 SSH가 거절된다는 이유로 LG Developer Mode부터 설치하지 마세요.** 아이콘이 없는 경우, 포트가 닫힌 경우, Root 없이 Homebrew 앱만 설치된 경우를 구분해야 합니다. Root 도구의 원본 안내는 Root 상태에서 Developer Mode를 설치하지 말라고 경고합니다. 이전 Root의 접속이 끊겼다면 기존 백업을 보관하고, 사용했던 Root 프로젝트의 복구·지원 안내부터 확인하세요. [DejaVuln 경고](https://github.com/throwaway96/dejavuln-autoroot#instructions) · [SlopBro 내부 경고](https://github.com/throwaway96/slopbro/blob/main/wwwroot/autoroot.sh)

Mac 앱의 **Homebrew 안내**에서 고르는 “모름 / 미설치 / 설치됨”은 사용자가 선택하는 설명 분기입니다. 자동 진단 결과가 아닙니다. 안내를 열거나 상태를 고르거나 오류를 확인해도 설치·Root 실행·SSH 활성화·키 등록·재부팅은 수행하지 않습니다.

![Mac 앱의 Homebrew 안내 — 설치를 실행하는 화면이 아닙니다](../screenshots/homebrew-missing-ko.png)

## 모델과 펌웨어 지원 확인

TV 정보 화면에서 모델, 소프트웨어/펌웨어 버전, webOS 버전을 확인합니다. 메뉴는 기종별로 다릅니다. 구형 TV는 보통 **설정 → 일반 → 이 TV에 관하여**, 신형은 고객지원 또는 TV 정보에 표시됩니다. 표시되는 경우 전체 모델 접미사도 기록하세요. 버전을 확인하려고 업데이트를 설치할 필요는 없습니다.

[CanI.RootMy.TV](https://cani.rootmy.tv/)에서 정확한 모델과 펌웨어를 검색하고 지원하는 방법의 원본 안내를 엽니다. 펌웨어 번호는 기종마다 다릅니다. 비슷한 모델, 같은 출시 연도, 더 큰 버전 숫자만으로 지원 여부를 추정하지 마세요.

기준 기기 **65SK9000PUA.AUS**의 경우, 검사기 프로젝트의 [모델 자료](https://github.com/webosbrew/caniroot/blob/main/src/models.gen.js)는 65인치 모델을 `m16pp`, `goldilocks`, OTA ID `HE_DTV_W18H_AFADATAA`에 연결합니다. 2026-12-14 확인한 [지원 자료](https://github.com/webosbrew/caniroot/blob/main/src/exploits.gen.js)는 **05.50.70 / webOS 4.4.3-22**에 DejaVuln·faultmanager·SlopBro를 기록하고, 해당 버전의 RootMy.TV는 패치됨으로 표시합니다. 실행 전 최신 원본 자료를 다시 확인하세요. 목록에 있다는 사실이 설치 성공을 보장하지는 않습니다.

이 앱이 국가 변경을 허용하는 범위는 별도로 **65SK9000PUA / webOS 4.4.3 / 05.50.70, 한국(KR/KOR) 대상만**입니다. 이전 사용자의 Configd·SDX 성공 보고를 근거로 정한 제한이며, 다른 기종이 Root를 지원해도 이 범위가 넓어지지는 않습니다.

## Root와 Homebrew 준비

현재 Root 상태를 확인한 후 진행하는 별도 준비 작업입니다. Root 설치·복구는 TV를 변경합니다. LG webOS Region Changer는 현재 문서 링크만 제공하며 자동 설치나 Root·복구 도구 실행 기능은 없습니다.

1. 정확한 모델·펌웨어 지원 여부와 [webOS Homebrew의 Root 개요](https://www.webosbrew.org/rooting/)를 읽습니다.
2. 호환되는 방법을 골라 최신 원본 절차를 확인합니다. Developer Mode 필요 여부는 방법마다 다릅니다.
3. 아래 준비물을 갖춘 후 진행합니다.
4. 해당 원본 절차의 앱 제거·재부팅 안내까지 따릅니다. 여러 방법의 단계를 섞지 마세요.
5. 준비가 끝나면 Homebrew Channel에서 Root 상태를 확인하고 아래 SSH 절차로 이동합니다. 앱 설치만으로 Root 성공을 판단하지 않습니다.

| 원본 프로젝트 | 준비와 진행 안내 |
|---|---|
| [DejaVuln](https://github.com/throwaway96/dejavuln-autoroot#instructions) | SlopBro 작성자가 webOS 3.5/4.x에 권하는 방법입니다. 컴퓨터와 USB가 필요합니다. FAT32 또는 NTFS 단일 파티션을 사용하고 릴리스 압축을 USB 최상위에 풉니다. 다른 TV USB는 분리하고 LG Developer Mode는 없는 상태여야 합니다. 음악/미디어 플레이어 진행 방법은 [그림 안내](https://www.webosbrew.org/guides/rooting/dejavuln/)에 있습니다. |
| [SlopBro](https://github.com/throwaway96/slopbro#running) | 컴퓨터의 Python 3.8 이상과 양방향 네트워크 통신이 필요합니다. 일반 절차에서 TV 연결 승인 창과 TV 화면의 진행 페이지를 사용합니다. 버전 지정과 문제 해결 안내를 확인하세요. 연결 승인이나 화면 실행만으로 Root 실행 완료를 판단할 수 없습니다. |
| [faultmanager](https://github.com/throwaway96/faultmanager-autoroot#instructions) | 원본 절차는 Developer Mode와 SSH에서 시작합니다. Root하지 않은 TV에서 이 방법을 선택한 경우에만 해당 절차를 따르며, Root 준비 후 재부팅 전에 LG Developer Mode를 제거해야 합니다. |

위 링크는 외부 프로젝트입니다. 여기에는 Root 실행 명령이나 페이로드를 제공하지 않습니다. 예전 RootMy.TV 슬라이더를 공통 설치 단계로 사용하지 말고 현재 펌웨어에 맞는 방법을 선택하세요. 지원·패치 상태는 바뀔 수 있습니다.

## Homebrew Channel과 Root SSH

기존 Root SSH 접속이 된다면 그대로 사용하고 이 절차는 건너뜁니다. Homebrew Channel을 통해 준비하는 경우:

1. TV의 **Homebrew Channel → Settings**를 엽니다. **Root status**를 확인합니다. Root가 정상인 경우 기대하는 표시는 `ok`입니다.
2. **Root configuration → SSH Server** 상태를 확인합니다. 상태를 읽는 것과 켜는 것은 다른 작업입니다.
3. Root를 확인했고 SSH를 켜기로 했다면 **SSH Server**를 켭니다. Homebrew 설정에는 변경 적용에 시스템 재부팅이 필요하다고 표시됩니다. TV 사용을 마친 뒤 **System reboot**로 적용합니다. 이 작업은 TV를 변경·재시작하므로 조회 전용 테스트에 포함되지 않습니다.
4. 재시작 후 IP를 다시 확인합니다. 설치할 때 설정한 인증 방식으로 Root SSH에 연결합니다. 보통 계정은 `root`, TCP 포트는 **22**입니다.

이 화면 이름과 재부팅 적용 방식은 Homebrew의 [설정 화면 원본](https://github.com/webosbrew/webos-homebrew-channel/blob/main/frontend/views/SettingsPanel.js)에 있습니다. 일부 버전은 키를 등록하기 전 초기 비밀번호를 `alpine`으로 안내하지만, 기존에 승인된 키를 우선 사용하고 설치된 버전의 [접속 안내](https://github.com/webosbrew/webos-homebrew-channel#features)를 따르세요. 기본 비밀번호나 예전 키가 지금도 유효하다고 가정하지 마세요.

Root status가 `ok`가 아니거나 설정이 비활성화되거나 앱이 없다면 이 경로를 멈추고 원본 설치·복구 안내로 돌아갑니다. TCP22 연결 거절은 SSH가 꺼졌거나 동작하지 않는 상황일 수 있으며 Root 제거의 증거는 아닙니다.

## Root하지 않은 TV의 Developer Mode

**LG의 앱 개발·설치 경로입니다. 이 앱의 서비스 국가 변경에 필요한 Root 권한을 주지는 않습니다.** 기존 Root SSH가 된다면 건너뛰고, Root 여부가 불확실한 TV에서 Homebrew 문제를 진단하려고 사용하지 마세요.

Root하지 않은 TV라면 [LG 공식 Developer Mode 안내](https://webostv.developer.lge.com/develop/getting-started/developer-mode-app)에 따라 진행합니다.

1. LG Developer 계정을 만들거나 로그인합니다.
2. TV의 LG Apps/콘텐츠 스토어에서 **Developer Mode**를 검색해 설치합니다.
3. 앱을 열고 로그인한 후 **Dev Mode Status**를 켭니다. TV가 재시작됩니다.
4. 다시 앱을 열어 상태가 켜졌는지 확인하고 개발용 연결을 등록할 때 **Key Server**를 켭니다.
5. LG 개발 도구에서 TV IP, 포트 **9922**, 계정 **prisoner**, 화면에 표시된 passphrase로 개발용 키를 가져옵니다. GUI 도구로는 [webOS Dev Manager](https://github.com/webosbrew/dev-manager-desktop)를 사용할 수 있습니다.

개발용 키·passphrase는 Root SSH 인증 정보와 다릅니다. Developer Mode가 만료되면 개발 모드로 설치한 앱이 제거될 수 있으므로 [세션 갱신 안내](https://www.webosbrew.org/devmode/#important-notes)를 확인하세요. 제한된 앱 설치 경로로 Homebrew Channel을 설치해도 Root가 자동 확보되지는 않습니다. 국가 변경에는 별도로 승인된 Root 접속과 이 앱의 정확한 지원 모델·버전이 필요합니다.

## 최초 연결은 조회만

1. Mac 앱에서 **TV 자동 검색**을 누르거나 TV IP를 입력합니다. 실제 Root SSH 포트를 사용합니다. 보통 **22**이며 Developer Mode의 9922로 대체할 수 없습니다.
2. 기존 Root SSH 개인키 또는 설정한 Root 비밀번호를 입력합니다. 구형 RSA 호환 모드를 켰다면 앱이 읽을 수 있는 기존의 암호화되지 않은 Root 개인키 파일이 필요합니다. [구형 호환 안내](#구형-rsa-호환-연결)를 확인하세요. 이번 테스트에서는 **앱 전용 SSH 키 생성 및 등록**을 사용하지 않습니다.
3. **연결 및 조회**를 누르면 **SSH 서버 신원 확인** 창에 SHA256 지문이 표시됩니다. 이전 Root 접속의 신뢰할 수 있는 기록이나 설치 담당자가 확인한 지문과 비교합니다. 개발자 SSH는 다른 서버 키를 사용할 수 있으므로 같은 Root 접속 대상끼리 비교해야 합니다. 확인할 수 없으면 취소합니다.
4. 일치하는 지문을 승인합니다. 앱은 TV 신원·UID·Configd 그룹·서비스 국가·SDX 국가/서버를 읽습니다. 국가 변경이나 키 등록 명령은 보내지 않습니다.
5. 결과를 확인하고 여기서 멈춥니다. 이후 변경에는 `Root: True`와 지원 모델·버전이 필요합니다. 신원 정보가 없거나 알 수 없으면 변경 조건을 통과하지 못합니다.

서버 지문은 **접속 대상**의 신원을 확인하고 개인키는 **사용자**를 인증합니다. 승인한 지문은 현재 앱 실행 중에 유지되고, 재접속에서 다른 키가 나오면 차단합니다. SlopBro/webOS 제어 연결의 TV 페어링 승인은 이 둘과 별개입니다. **연결 및 조회**는 TV 제어용 페어링을 요청하지 않습니다.

## 구형 RSA 호환 연결

일반 연결에서는 **구형 RSA 인증 호환 사용**을 끈 상태로 시작합니다. 기본 연결은 Paramiko 5와 RSA SHA2 인증을 사용합니다. 구형 TV에 레거시 RSA가 필요한 경우 해당 TV에만 옵션을 켜고, 앱이 읽을 수 있는 기존의 **암호화되지 않은 Root 개인키 파일**을 선택합니다. 이 모드는 비밀번호만 사용하는 접속이나 암호화된 키의 대화형 암호 입력을 지원하지 않습니다.

macOS 기본 `/usr/bin/ssh`와 `/usr/bin/ssh-keyscan`을 사용하므로 개발 환경은 필요하지 않습니다. 승인한 지문과 서버를 비교하고 엄격한 서버 키 검사를 유지합니다. 개인키는 원래 위치에서 사용하며 복사하지 않습니다. 임시 서버 키 자료는 사용 후 정리합니다. 시스템 전체 SSH 설정이나 기본 Paramiko 보안 설정을 바꾸지 않습니다. 구형 호환 모드의 실제 TV 동작은 아직 검증하지 못했습니다.

## 선택 사항: 조회 성공 후 앱 전용 키

지원되는 TV의 Root 접속이 정상이며 공개키를 추가하려는 경우에만 **앱 전용 SSH 키 생성 및 등록**을 사용합니다. 서버가 실제로 읽는 공개키 등록 위치를 먼저 확인하세요. 앱에는 `/var/luna/preferences/webosbrew_authorized_keys`와 `/home/root/.ssh/authorized_keys`가 표시되지만, 선택지에 있다는 이유로 현재 설치에 맞는 경로라고 판단할 수는 없습니다. 공개키 등록 후 새 Root 연결을 확인한 뒤 최초 연결용 비밀번호 사용을 중단합니다. 개인키는 이 Mac에 암호화되지 않은 상태로 저장되며 파일 접근 권한은 0600입니다. 이 단계는 조회가 아니라 TV 변경입니다.

## 연결 문제 해결

| 증상 | 확인할 내용 |
|---|---|
| TV를 찾지 못합니다 | 전원, 같은 네트워크, macOS 로컬 네트워크 권한, 기기 간 통신 차단을 확인합니다. 현재 IP를 직접 입력해 봅니다. |
| 연결이 거절됩니다 | IP·포트·Homebrew SSH 상태를 확인합니다. SSH 연결 협상이 시작되지 않은 것이며 Homebrew나 Root가 없다는 뜻은 아닙니다. |
| 시간이 초과됩니다 | 현재 IP, 네트워크 경로와 SSH 동작 여부를 확인합니다. |
| 인증이 실패합니다 | 기존 Root 인증 정보와 서버의 실제 공개키 등록 경로를 확인합니다. [구형 RSA 호환](#구형-rsa-호환-연결)에는 읽을 수 있는 암호화되지 않은 개인키 파일이 필요하며 비밀번호 전용 접속은 지원하지 않습니다. |
| 서버 지문이 다릅니다 | 취소하고 Root 접속 대상과 변경 원인을 확인한 후 진행합니다. |
| webOS 제어 포트만 응답합니다 | SSH와 별도 서비스입니다. TV 제어 연결 승인으로 Root SSH가 허용되지는 않습니다. |
| 미지원 기기 또는 알 수 없는 신원 정보입니다 | 조회 전용 상태를 유지합니다. 이 미리보기는 다른 모델·버전의 국가 변경을 허용하지 않습니다. |

## 실제로 확인한 범위

실제 LAN 검색과 공개 UPnP의 **65SK9000PUA** 모델 확인은 성공했습니다. Root SSH가 거절되어 해당 TV에서 인증 후 조회·키 등록·이 앱의 국가 변경·복구·재부팅 후 유지 여부는 확인하지 못했습니다. 시뮬레이터 스크린샷은 예시 자료입니다. 이전 사용자의 API 성공 보고는 별도 근거이며 이 앱의 실기기 전체 검증을 의미하지 않습니다. [검증 현황](validation.md)과 [복구 안내](recovery.md)를 참고하세요.

현재 런타임·의존성 기록은 릴리스의 `build-environment-arm64.txt`·`build-environment-x86_64.txt` 첨부 파일과 [Actions 기록](https://github.com/josephnoh/lg-webos-region-changer/actions)에 있습니다. `docs/archive/build-environment-0.1.0-*.txt`는 과거 0.1.0 빌드만 설명하는 보관 자료입니다.
