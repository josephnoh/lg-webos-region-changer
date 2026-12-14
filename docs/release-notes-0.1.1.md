# v0.1.1 실험판 — macOS 15 이상

[국문 README](https://github.com/josephnoh/lg-webos-region-changer/blob/main/README.md) · [English README](https://github.com/josephnoh/lg-webos-region-changer/blob/main/README_EN.md) · [설치 및 TV 준비](https://github.com/josephnoh/lg-webos-region-changer/blob/main/docs/installation_KR.md)

Apple Silicon은 `arm64.dmg`, Intel은 `x86_64.dmg`를 받으세요. APP ZIP은 동일한 독립 실행 앱을 담은 대안입니다. 사용자가 Python·Node·개발 환경을 설치할 필요는 없습니다. 다운로드한 파일은 `SHA256SUMS.txt`와 대조하세요.

- 국문 기본 README와 별도 영문 README, 한국어·영어 GUI를 제공합니다.
- Developer Mode와 Homebrew Channel의 조건별 설치·연결 절차를 안내합니다. 기존 Root가 있거나 Root 상태를 모르면 Developer Mode를 재설치하지 마세요.
- 이 앱은 최초 Root 확보, TV 앱 설치, SSH 활성화나 재부팅을 자동 실행하지 않습니다. 먼저 승인된 Root SSH로 조회만 진행하세요.
- 변경 허용 조합은 **65SK9000PUA / webOS 4.4.3 / 펌웨어 05.50.70 → 한국(KR/KOR)**입니다. 실제 TV 검색·모델 확인은 성공했지만 SSH가 거절되어 이 앱의 인증 후 조회·변경·복구·전원 재투입 후 유지는 실기기 미검증입니다.
- macOS 두 아키텍처에서 테스트 52개가 통과했습니다. Windows는 49개 통과·macOS 전용 3개 제외이며, Windows GUI 배포본은 제공하지 않습니다.
- 설치 앱은 임시 서명이며 **Apple 공증을 받지 않았습니다**. 출처와 해시를 확인한 뒤 필요하면 macOS 개인정보 보호 및 보안에서 실행을 허용하세요.
- 구형 RSA 호환은 macOS 내장 OpenSSH와 기존 비암호화 개인키를 사용하며, 비밀번호 단독·대화형 암호화 키 로그인은 지원하지 않습니다. 해당 경로도 실기기 미검증입니다.

자체 작성 코드·문서·이미지에 대해 배포자가 보유하는 저작권과 관련 권리는 **CC0 1.0에 따라 법률이 허용하는 최대 범위에서 포기**합니다. 외부 라이브러리와 LG·webOS 등 제3자 권리는 유지됩니다. 소프트웨어는 있는 그대로 제공되며 사용 판단·검증·백업과 결과의 위험은 사용자가 부담합니다. 법률이 허용하는 최대 범위에서 무보증·책임 제한이 적용되며, 강행법규상 배제할 수 없는 책임까지 사라지는 것은 아닙니다. [책임 고지](https://github.com/josephnoh/lg-webos-region-changer/blob/main/DISCLAIMER.md) · [라이선스](https://github.com/josephnoh/lg-webos-region-changer/blob/main/LICENSE) · [외부 고지](https://github.com/josephnoh/lg-webos-region-changer/blob/main/THIRD_PARTY_NOTICES.md)

공개본은 지원 중인 Python 3.13으로 CI 빌드한 앱을 사용하며, 구형 Python으로 만든 0.1.0 로컬 파일은 공개하지 않습니다. `build-provenance.json`에 CI 소스와 최종 문서·권리 고지·최소 OS 메타데이터 패키징의 커밋을 기록했습니다. 모든 실제 TV 조작에는 별도 확인이 필요하며 이번 공개 작업에서는 TV 설정을 변경하지 않았습니다.
