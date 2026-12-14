"""Conditional, local onboarding. Only an explicit click can open a fixed guide URL."""
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QComboBox, QDialog, QGridLayout, QLabel, QPushButton, QScrollArea,
    QVBoxLayout, QWidget,
)

INSTALL_URL = 'https://github.com/webosbrew/webos-homebrew-channel#installation'
ROOT_GUIDE_URL = 'https://www.webosbrew.org/rooting/'
COMPATIBILITY_URL = 'https://cani.rootmy.tv/'
DEVMODE_URL = 'https://www.webosbrew.org/devmode/'
LG_DEVMODE_URL = 'https://webostv.developer.lge.com/develop/app-test/using-devmode-app/'
DEV_MANAGER_URL = 'https://github.com/webosbrew/dev-manager-desktop'
RELEASES_URL = 'https://github.com/webosbrew/webos-homebrew-channel/releases/latest'
ROOT_WARNING_URL = 'https://github.com/RootMyTV/RootMyTV.github.io#post-installation-advice-important'

TEXT = {
    'ko': {
        'title': 'Developer Mode · Homebrew 설치·연결 안내',
        'intro': 'Homebrew Channel 앱 설치 상태',
        'states': ['설치 여부를 모릅니다', '설치되어 있지 않습니다', '설치되어 있습니다'],
        'root_intro': 'Root 권한 상태 — 앱 설치 상태와 별도로 선택하세요',
        'root_states': ['모릅니다 / 예전에 Root했을 수 있습니다',
                        'Root하지 않은 TV임을 확인했습니다', '기존 Root 권한이 있습니다'],
        'requirements': '앱 설치: 앱을 TV에 추가하는 단계입니다.\n'
                        'Root 권한: 이 앱의 국가 변경에 필요한 관리자 권한입니다.\n'
                        'Root SSH: 기존 Root 권한으로 접속하는 경로입니다. Developer Mode SSH와 다릅니다.\n\n'
                        '승인된 Root SSH 접근이 이미 있다면 Homebrew Channel은 선택 사항입니다.',
        'unknown': ('설치·Root 상태부터 확인하세요',
                    'TV 홈 화면에서 Homebrew Channel이 있는지 확인하세요. '
                    'SSH 연결 실패만으로 앱 미설치나 Root 권한 부재를 판단할 수는 없습니다.'),
        'missing': ('Homebrew Channel이 없는 경우',
                    'Homebrew Channel 설치만으로 Root 권한이나 국가 변경 권한이 생기지는 않습니다.'),
        'installed': ('Homebrew Channel이 있는 경우',
                      '앱의 설정에서 Root status와 SSH 서버 상태를 확인하세요. '
                      '앱이 있어도 Root 권한이나 SSH 연결이 준비되지 않았을 수 있습니다.'),
        'root_unknown': ('Root 여부를 확인하기 전에는 설치를 진행하지 마세요',
                         '1. TV의 모델·webOS·펌웨어와 과거 Root 작업 기록을 확인하세요. '
                         'Homebrew Channel이 있으면 설정의 Root status도 확인하세요.\n\n'
                         '2. 이미 Root했거나 그럴 가능성이 있으면 Developer Mode 앱을 설치·재설치하지 마세요. '
                         '기존 Homebrew 시작 설정과 충돌할 수 있습니다. 아래 주의사항을 확인하세요.\n\n'
                         '3. Root가 없다고 확인된 경우에만 위 선택을 바꾸면 앱 설치용 Developer Mode 단계가 표시됩니다. '
                         '국가 변경이 목적이면 모델·펌웨어 호환성과 별도의 Root 준비가 필요합니다.'),
        'no_root': ('Root 없는 TV: 앱 설치용 Developer Mode 경로',
                    '국가 변경에는 사용할 수 없는 앱 설치 경로입니다. '
                    '필요 항목: LG 개발자 계정, Developer Mode 앱, 같은 네트워크의 PC와 webOS Dev Manager.\n\n'
                    '1. LG 안내에서 개발자 계정을 준비하세요.\n\n'
                    '2. Root하지 않은 TV에서 LG Content Store의 Developer Mode 앱을 설치하고 계정으로 로그인하세요.\n\n'
                    '3. 앱에서 Dev Mode를 켜고 TV에 표시되는 재시작 절차를 따르세요. '
                    '다시 앱을 열어 Dev Mode Status를 확인하고 기기 등록용 Key Server를 켜세요.\n\n'
                    '4. PC의 webOS Dev Manager에 TV 주소와 화면의 Passphrase로 기기를 추가하세요. '
                    '개발자 연결은 prisoner / 9922이며 이 앱의 root / 22 연결과 다릅니다.\n\n'
                    '5. Homebrew Channel이 필요하면 아래 최신 배포의 .ipk를 내려받아 Dev Manager로 설치하세요. '
                    '이미 설치되어 있으면 이 단계를 건너뛰세요. 앱을 설치해도 Root 권한은 생기지 않습니다.\n\n'
                    '6. Developer Mode의 남은 시간을 갱신하세요. 만료되면 이 경로로 설치한 앱이 제거됩니다. '
                    '국가 변경은 지원되는 별도 Root 준비 후 승인된 Root SSH가 있어야 합니다.'),
        'existing_root': ('기존 Root: Homebrew·SSH 연결 복구 경로',
                          'Developer Mode 앱을 설치·재설치하지 마세요. '
                          '기존 Root 환경에서 사용하는 방식으로 연결을 복구하세요.\n\n'
                          '1. 승인된 Root SSH가 이미 작동하면 Homebrew Channel 설치 없이 연결 화면으로 돌아가도 됩니다.\n\n'
                          '2. Homebrew Channel이 없고 필요하다면, 기존 Root 접근을 사용하는 업스트림 설치 문서를 따르세요. '
                          '앱 설치와 Root 서비스 권한 설정은 별도 단계입니다. 기존 접근도 없으면 자동으로 복구할 수 없습니다.\n\n'
                          '3. 앱이 있으면 설정의 Root status가 ok인지 확인하세요. '
                          '기존 앱을 갱신할 때는 Homebrew Channel 자체 업데이트 안내와 현재 버전의 주의사항을 따르세요.\n\n'
                          '4. SSH 서버 상태, TV 주소, 기존 개인 키를 확인하세요. 기본 Root SSH는 root / 22입니다. '
                          'SSH 활성화·키 등록·재시작이 필요하면 업스트림 절차를 별도로 따르세요.\n\n'
                          '5. 준비가 끝나면 이 앱의 “연결 및 조회”로 돌아오세요. '
                          '조회 전용 테스트 중에는 상태만 확인하고 TV 설정을 변경하지 마세요.'),
        'scope': '이 화면은 안내만 표시합니다. 설치·Root·SSH 활성화·키 등록·재부팅을 실행하거나 TV에 연결하지 않습니다.',
        'install': 'Homebrew 설치 문서',
        'root': 'Root 준비·호환성 안내',
        'compatibility': '모델·펌웨어 호환성 확인',
        'devmode': 'Developer Mode 단계 안내',
        'lg_devmode': 'LG 개발자 안내',
        'dev_manager': 'webOS Dev Manager',
        'releases': 'Homebrew 최신 배포',
        'root_warning': '기존 Root·Developer Mode 주의사항',
        'external': '문서 버튼을 누를 때만 외부 브라우저가 열립니다. '
                    'LG 개발자 안내 외의 링크는 독립적인 커뮤니티 프로젝트입니다.',
        'devmode_blocked': 'Root하지 않은 TV임을 확인한 경우에만 앱 설치 단계를 이용하세요.',
        'close': '닫기 · 연결 화면으로 돌아가기',
    },
    'en': {
        'title': 'Developer Mode · Homebrew setup & connection',
        'intro': 'Homebrew Channel app installation',
        'states': ["I'm not sure", 'Not installed', 'Already installed'],
        'root_intro': 'Root privileges — select separately from app installation',
        'root_states': ['Unknown / may have been rooted before',
                        'I confirmed this TV has not been rooted', 'Existing root privileges'],
        'requirements': 'App installation adds an app to the TV.\n'
                        'Root privileges provide the administrator access required for country changes.\n'
                        'Root SSH connects with existing root privileges; Developer Mode SSH is different.\n\n'
                        'Homebrew Channel is optional if you already have authorized root SSH access.',
        'unknown': ('Check installation and root status first',
                    'Look for Homebrew Channel on the TV home screen. '
                    'An SSH failure does not establish whether the app or root is absent.'),
        'missing': ('If Homebrew Channel is not installed',
                    'Installing Homebrew Channel does not by itself grant root privileges or enable country changes.'),
        'installed': ('If Homebrew Channel is installed',
                      'Check Root status and the SSH server status in its settings. '
                      'An installed app does not guarantee working root privileges or SSH access.'),
        'root_unknown': ('Establish root status before installing anything',
                         '1. Check the model, webOS, firmware and any previous rooting records. '
                         'If Homebrew Channel is present, check Root status in its settings.\n\n'
                         '2. Do not install or reinstall Developer Mode if the TV is rooted or may have been rooted. '
                         'It can conflict with existing Homebrew startup configuration; read the warning below.\n\n'
                         '3. Only after confirming the TV has not been rooted, change the selection above to see '
                         'Developer Mode app installation steps. Country changes require a separate, compatible '
                         'root setup for the model and firmware.'),
        'no_root': ('Unrooted TV: Developer Mode for app installation',
                    'This app installation path cannot enable country changes. '
                    'Prepare an LG developer account, the Developer Mode app and a PC running webOS Dev Manager on the same network.\n\n'
                    '1. Prepare a developer account using the LG guide.\n\n'
                    '2. On the confirmed unrooted TV, install Developer Mode from LG Content Store and sign in.\n\n'
                    '3. Enable Dev Mode and follow the TV restart prompt. Reopen the app, check Dev Mode Status '
                    'and enable Key Server for device registration.\n\n'
                    '4. Add the TV in webOS Dev Manager using its address and displayed Passphrase. '
                    'Developer SSH uses prisoner / 9922; this app uses root / 22.\n\n'
                    '5. If you want Homebrew Channel, download its latest .ipk below and install it with Dev Manager. '
                    'Skip this if already installed. App installation does not provide root.\n\n'
                    '6. Renew the Developer Mode timer; expiration removes apps installed through this path. '
                    'Country changes need a separate supported root setup and authorized root SSH access.'),
        'existing_root': ('Existing root: recover Homebrew or SSH access',
                          'Do not install or reinstall Developer Mode. Use the recovery method for the existing root setup.\n\n'
                          '1. If authorized root SSH already works, return to the connection screen without installing Homebrew Channel.\n\n'
                          '2. If Homebrew Channel is absent and wanted, follow its upstream installation guide using existing root access. '
                          'App installation and root service elevation are separate. Missing root access cannot be recovered automatically here.\n\n'
                          '3. If the app is present, check that Root status is ok. Follow Homebrew Channel self-update guidance '
                          'and warnings for the installed version before updating.\n\n'
                          '4. Check the SSH server status, TV address and existing private key. Root SSH defaults to root / 22. '
                          'If enabling SSH, registering a key or restarting is necessary, follow upstream instructions separately.\n\n'
                          '5. Return to Connect & inspect once ready. During read-only testing, inspect status without changing TV settings.'),
        'scope': 'This screen only provides guidance. It does not connect to the TV, install, root, enable SSH, register keys or reboot.',
        'install': 'Homebrew installation guide',
        'root': 'Root setup and compatibility guide',
        'compatibility': 'Check model and firmware support',
        'devmode': 'Developer Mode setup steps',
        'lg_devmode': 'LG developer guide',
        'dev_manager': 'webOS Dev Manager',
        'releases': 'Latest Homebrew release',
        'root_warning': 'Existing root / Developer Mode warning',
        'external': 'Only clicking a guide button opens your browser. Links other than the LG developer guide '
                    'belong to independent community projects.',
        'devmode_blocked': 'App installation steps are available only after confirming this TV has not been rooted.',
        'close': 'Close · return to connection screen',
    },
}


class HomebrewGuide(QDialog):
    def __init__(self, language='ko', parent=None):
        super().__init__(parent)
        self.text = TEXT[language]
        self.setWindowTitle(self.text['title'])
        self.resize(760, 900)
        self.setStyleSheet(
            'QDialog,QWidget#guideContent{background:#f1f4f8} '
            'QWidget{color:#1c3049;font-size:14px} '
            'QLabel#guideHeading{font-size:19px;font-weight:600} '
            'QLabel#guideRequirements,QLabel#guideScope{background:#e2ecff;padding:12px;border-radius:7px} '
            'QLabel#guidePath{font-size:17px;font-weight:600} '
            'QComboBox,QPushButton{background:white;padding:8px;border:1px solid #c5d1e2;border-radius:5px} '
            'QPushButton:disabled{color:#65748a;background:#e9edf3} QScrollArea{border:0}'
        )
        outer = QVBoxLayout(self)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        outer.addWidget(self.scroll)
        content = QWidget()
        content.setObjectName('guideContent')
        self.scroll.setWidget(content)
        layout = QVBoxLayout(content)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        layout.addWidget(self.label(self.text['requirements'], 'guideRequirements'))
        layout.addWidget(self.label(self.text['intro']))
        self.selection = QComboBox()
        self.selection.addItems(self.text['states'])
        layout.addWidget(self.selection)
        layout.addWidget(self.label(self.text['root_intro']))
        self.root_selection = QComboBox()
        self.root_selection.addItems(self.text['root_states'])
        layout.addWidget(self.root_selection)
        self.heading = self.label('', 'guideHeading')
        layout.addWidget(self.heading)
        self.body = self.label('')
        layout.addWidget(self.body)
        self.path_heading = self.label('', 'guidePath')
        layout.addWidget(self.path_heading)
        self.path_body = self.label('')
        layout.addWidget(self.path_body)

        self.links = QGridLayout()
        self.link_buttons = {}
        for name, url in (
            ('root', ROOT_GUIDE_URL), ('compatibility', COMPATIBILITY_URL),
            ('devmode', DEVMODE_URL), ('lg_devmode', LG_DEVMODE_URL),
            ('dev_manager', DEV_MANAGER_URL), ('install', INSTALL_URL),
            ('releases', RELEASES_URL), ('root_warning', ROOT_WARNING_URL),
        ):
            button = QPushButton(self.text[name])
            button.clicked.connect(lambda checked=False, target=url: self.open_link(target))
            self.link_buttons[url] = button
            setattr(self, name + '_button', button)
        layout.addLayout(self.links)
        layout.addWidget(self.label(self.text['external']))
        layout.addWidget(self.label(self.text['scope'], 'guideScope'))
        layout.addStretch()
        close = QPushButton(self.text['close'])
        close.clicked.connect(self.accept)
        outer.addWidget(close)
        self.selection.currentIndexChanged.connect(self.update_state)
        self.root_selection.currentIndexChanged.connect(self.update_root_state)
        self.update_state(0)

    @staticmethod
    def label(text, name=None):
        label = QLabel(text)
        label.setWordWrap(True)
        label.setTextFormat(Qt.PlainText)
        if name:
            label.setObjectName(name)
        return label

    def update_state(self, index):
        # Keep the original unknown / missing / installed selection contract.
        state = ('unknown', 'missing', 'installed')[index]
        heading, body = self.text[state]
        self.heading.setText(heading)
        self.body.setText(body)
        self.update_root_state(self.root_selection.currentIndex())

    def update_root_state(self, index):
        path = ('root_unknown', 'no_root', 'existing_root')[index]
        heading, body = self.text[path]
        self.path_heading.setText(heading)
        self.path_body.setText(body)
        self.allowed_links = {ROOT_GUIDE_URL, COMPATIBILITY_URL, ROOT_WARNING_URL}
        if index in (1, 2):
            self.allowed_links.update((INSTALL_URL, RELEASES_URL))
        if index == 1:
            self.allowed_links.update((DEVMODE_URL, LG_DEVMODE_URL, DEV_MANAGER_URL))
        visible_index = 0
        for url, button in self.link_buttons.items():
            # Keep the Developer Mode entry visible but unavailable for unknown/rooted TVs.
            self.links.removeWidget(button)
            visible = url in self.allowed_links or url == DEVMODE_URL
            button.setVisible(visible)
            button.setEnabled(url in self.allowed_links)
            if visible:
                self.links.addWidget(button, visible_index // 2, visible_index % 2)
                visible_index += 1
        self.devmode_button.setToolTip('' if index == 1 else self.text['devmode_blocked'])

    def open_link(self, url):
        # No user-controlled URL, shell command or TV operation is accepted here.
        if url in self.allowed_links:
            QDesktopServices.openUrl(QUrl(url))
