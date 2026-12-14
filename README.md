# LG webOS Region Changer

기존에 승인된 Root SSH 연결을 사용해 LG webOS TV의 상태를 조회하고 Configd·SDX API로 **서비스 국가**를 변경하는 macOS 앱입니다. [English](README_EN.md)

**0.1.1은 실험적 미리보기입니다.** 실제 TV 자동 검색과 공개 모델 조회는 성공했지만 Root SSH 연결은 거절되었습니다. 이 앱을 통한 **인증 후 조회·국가 변경·복구·재부팅 후 유지 여부는 실제 TV에서 검증하지 못했습니다.** 현재 변경을 허용하는 조합은 이전 사용자의 API 성공 보고를 근거로 한 **65SK9000PUA / webOS 4.4.3 / 펌웨어 05.50.70 → 한국(KR/KOR)**입니다. TV의 Root 지원 여부와 이 앱의 국가 변경 지원 범위는 별개입니다.

[미리보기 다운로드](https://github.com/josephnoh/lg-webos-region-changer/releases/tag/v0.1.1) · [설치 및 TV 준비](docs/installation_KR.md) · [검증 현황](docs/validation.md) · [복구](docs/recovery.md)

![한국어 시뮬레이터 화면 — 실제 TV 조회 결과가 아닌 예시](screenshots/simulator-ko.png)

## 권리 포기·사용 책임

이 저장소에서 독자적으로 작성한 코드·문서·이미지에 대해 배포자가 보유하는 저작권 및 관련 권리는 **법률이 허용하는 최대 범위에서 CC0 1.0으로 포기**합니다. LG·webOS의 상표·펌웨어와 외부 프로젝트·라이브러리의 권리는 각 권리자에게 있으며, 해당 자료의 원래 라이선스와 고지를 유지합니다. 이 프로젝트는 LG 또는 외부 프로젝트의 공식 제품이나 보증을 받은 제품이 아닙니다.

프로그램과 설명은 **있는 그대로, 어떠한 보증 없이** 제공됩니다. 다운로드·설치·Root 작업·SSH 연결·국가 변경·복구를 수행할지 결정하고, 기기 호환성과 사용 권한을 확인하며, 백업과 사용 결과에 대한 위험을 부담하는 주체는 사용자입니다. 법률이 허용하는 최대 범위에서 배포자·작성자·기여자는 기기 고장 또는 사용 불능, 데이터·설정 손실, 보안 문제, 보증·계정·서비스 제한 및 기타 직접·간접 손해에 책임을 부담하지 않습니다.

강행법규상 배제할 수 없는 권리나 책임은 그대로 적용됩니다. 이 고지는 모든 관할에서 완전한 면책을 보장하거나 CC0에 추가 저작권 이용 조건을 붙이는 문구가 아닙니다. [CC0 원문](LICENSE) · [상세 책임 고지](DISCLAIMER.md) · [외부 라이선스](THIRD_PARTY_NOTICES.md)

## 연결 전 확인

macOS 15 이상, 같은 공유기의 사설 IPv4 네트워크에 연결된 TV, 사용 권한이 있는 Root SSH 키 또는 비밀번호가 필요합니다. **Homebrew Channel과 LG Developer Mode는 서로 다른 준비 경로이며, 둘 다 설치할 필요는 없습니다.**

| 현재 TV 상태 | 진행 방법 |
|---|---|
| 기존 Root SSH 접속이 됩니다 | Homebrew 설치를 건너뛰고 기존 연결을 사용합니다. |
| Homebrew Channel이 설치되어 있습니다 | 앱의 Root·SSH 상태를 확인합니다. [Homebrew SSH 안내](docs/installation_KR.md#homebrew-channel과-root-ssh)를 참고하세요. |
| Root 여부를 모르거나, 이전에 Root한 적이 있습니다 | **연결 문제를 해결하려고 LG Developer Mode부터 설치하지 마세요.** 앱이 보이지 않거나 SSH가 거절되어도 Root가 없다고 단정할 수 없습니다. [상태 확인](docs/installation_KR.md#현재-상태에-맞는-경로-선택)부터 진행합니다. |
| Root하지 않은 TV이며 일반 앱 설치·개발이 목적입니다 | Developer Mode의 제한된 `prisoner` 연결을 사용할 수 있지만, **이 앱의 국가 변경에는 부족합니다.** [개발자 모드 절차](docs/installation_KR.md#root하지-않은-tv의-developer-mode)를 참고하세요. |
| Root하지 않은 TV에서 국가 변경을 준비합니다 | 정확한 모델·펌웨어의 Root 지원 여부를 확인하고 해당 프로젝트 절차를 별도로 검토합니다. [Root 준비 안내](docs/installation_KR.md#root와-homebrew-준비)를 참고하세요. |

Root 실행, Homebrew 설치, SSH 활성화, 키 등록은 TV를 변경하는 작업입니다. 앱의 **Homebrew 안내**는 설명을 표시하고 버튼을 눌렀을 때 외부 문서를 여는 기능입니다. 설치나 Root 도구를 자동 실행하지 않습니다. RootMyTV·SlopBro 등 외부 도구도 포함하지 않습니다. Root 도구의 원본 안내는 Root 상태에서 LG Developer Mode를 설치하지 말라고 경고합니다. [원본 안내](https://github.com/throwaway96/dejavuln-autoroot#instructions)

## 앱 설치 및 최초 조회

1. [v0.1.1 릴리스](https://github.com/josephnoh/lg-webos-region-changer/releases/tag/v0.1.1)에서 Apple Silicon Mac은 `arm64.dmg`, Intel Mac은 `x86_64.dmg`를 받습니다. APP ZIP과 `SHA256SUMS.txt`도 릴리스에 제공합니다.
2. DMG를 열고 **LG webOS Region Changer**를 Applications에 복사합니다. Python·Node·명령줄 개발 도구는 별도로 설치하지 않아도 됩니다.
3. 미리보기 앱은 임시 서명 상태이며 **Apple 공증을 받지 않았습니다**. 게시자와 다운로드 출처를 확인한 후, 필요하면 **시스템 설정 → 개인정보 보호 및 보안 → 그래도 열기**로 실행합니다. 로컬 네트워크 권한 요청이 나오면 TV 검색을 위해 허용합니다.
4. [TV 준비 안내](docs/installation_KR.md)를 확인하고 **TV 자동 검색**을 누릅니다. 검색되지 않으면 TV 네트워크 설정의 IP를 직접 입력합니다. 게스트 Wi-Fi나 기기 간 통신 차단은 검색과 연결을 막을 수 있습니다.
5. 기존 Root SSH 키 또는 비밀번호와 포트(보통 **22**)를 입력합니다. **연결 및 조회**를 누르고 표시된 SHA256 서버 지문을 신뢰할 수 있는 기존 SSH 접속의 지문과 비교해 일치할 때만 승인합니다.
6. 모델·webOS·펌웨어·Root·국가·SDX 서버를 확인합니다. **최초 실기기 테스트는 여기까지만 진행하세요.** 이 단계는 TV 설정이나 SSH 키를 변경하지 않습니다. 이미 한국으로 설정된 TV를 테스트하려고 다른 국가로 되돌릴 필요는 없습니다.

서버 지문 승인은 현재 앱 실행 중에 유지되며 재접속에서 지문이 바뀌면 차단합니다. 예상하지 못한 지문 변경은 원인을 먼저 확인하세요. 준비 화면과 오류별 해결 방법은 [상세 설치 안내](docs/installation_KR.md)에 있습니다.

기본 SSH 연결은 Paramiko 5와 RSA SHA2 인증을 사용합니다. 선택 사항인 **구형 RSA 인증 호환**은 해당 TV 연결에 macOS 기본 OpenSSH를 사용합니다. 기존에 승인된 **암호화되지 않은 Root 개인키 파일**을 앱이 읽을 수 있어야 하며, 이 모드에서는 비밀번호만 입력하는 접속이나 암호화된 키의 대화형 암호 입력을 지원하지 않습니다. 승인한 서버 지문을 계속 확인하고, 개인키를 복사하지 않으며, 임시 서버 키 자료는 정리합니다. 시스템 전체 SSH 설정이나 Paramiko 보안 설정을 바꾸지 않으며 개발 도구도 필요하지 않습니다. 구형 호환 연결은 **실제 TV에서 아직 검증하지 못했습니다**. [상세 안내](docs/installation_KR.md#구형-rsa-호환-연결)를 참고하세요.

## 국가 변경과 백업

- **조회 및 백업**: 현재 국가 설정, 모델·버전, 서버 지문의 해시를 로컬에 저장합니다. 전체 TV나 Configd DB를 복제한 백업은 아닙니다.
- **선택한 국가로 변경**: 정확한 지원 모델·webOS·펌웨어와 Root 권한을 확인하고 별도 승인을 받습니다. 현재 한국만 선택할 수 있습니다. 자동 백업 → Configd 그룹 변경 → 조회 확인 → SDX 변경 → 재접속 → 국가·서버 세 번 연속 확인 순서로 진행합니다.
- **백업에서 복구**: 동일 서버 지문과 모델·버전에서 저장된 원래 국가·그룹을 다시 적용합니다. 복구 직전에도 백업합니다. 실기기에서는 미검증이며 Configd override의 원래 존재 여부까지 되돌리지는 못합니다.
- **앱 전용 SSH 키 생성 및 등록**: 기존 Root 연결에서 선택적으로 사용합니다. 서버의 공개키 등록 경로부터 확인하세요. 공개키만 TV에 등록하며, 새 키로 접속을 확인한 뒤 최초 연결용 비밀번호를 사용하지 않게 됩니다.

변경 중 TV 재부팅, 서비스 약관 재동의, 앱 목록 변경이 발생할 수 있습니다. 세 번 연속 조회 성공은 그 시점의 설정 확인이며, 전원 완전 차단 후 유지·앱 제공·콘텐츠 재생을 보장하지 않습니다. 쓰기 작업 전 [복구 안내](docs/recovery.md)를 확인하세요.

Area Option·Tool Option·Kernel·RootFS·EEPROM·NVRAM은 수정하지 않습니다. 임의 명령 입력, 펌웨어 업데이트, 강제 재부팅, 인증 우회 기능은 없습니다.

## 개인정보와 로컬 파일

원격 사용 기록 수집은 없습니다. 식별 정보가 포함될 수 있는 원본 SDX 헤더는 내보내지 않습니다. 익명 진단은 허용된 앱·OS 구조·지원/Root 여부·국가 필드만 포함합니다. 공개 이슈에 인증 정보, TV 덤프, 개인 백업을 첨부하지 마세요.

키와 백업은 macOS의 `~/Library/Application Support/RegionChanger/LG webOS Region Changer/`에 저장됩니다. 시뮬레이터는 별도 `simulator` 하위 폴더를 사용합니다. 백업과 개인키 파일의 접근 권한은 0600입니다. 앱이 만든 개인키는 **이 컴퓨터에 암호화되지 않은 상태로 저장**되며 TV로 전송하지 않습니다. 해당 폴더는 비공개로 보관하세요.

## 개발 및 검증

독립 실행 앱 사용자는 개발 도구를 준비할 필요가 없습니다. 소스 개발과 빌드 방법은 [영문 README](README.md#develop-and-build)를 참고하세요. macOS Intel 실행은 Rosetta 확인과 실제 Intel Mac 검증을 구분합니다. Windows는 향후 대상이며 검증된 배포본으로 안내하지 않습니다.

현재 런타임과 의존성 버전은 릴리스의 `build-environment-arm64.txt`·`build-environment-x86_64.txt` 첨부 파일과 [Actions 빌드 기록](https://github.com/josephnoh/lg-webos-region-changer/actions)에 기록합니다. `docs/archive/build-environment-0.1.0-*.txt`는 과거 0.1.0 빌드의 보관 자료이며 현재 배포 환경이 아닙니다.

[기술 분석](docs/technical-analysis.md) · [검증 현황](docs/validation.md) · [라이선스](THIRD_PARTY_NOTICES.md)

LG가 제작하거나 지원하는 공식 프로그램이 아닙니다.
