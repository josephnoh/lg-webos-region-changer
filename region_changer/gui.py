import json
import sys
from pathlib import Path
from PySide6.QtCore import QObject, QThread, Signal, QTimer, Qt, QStandardPaths
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QFormLayout,
    QLabel,QPushButton,QLineEdit,QComboBox,QTextEdit,QGroupBox,QMessageBox,QFileDialog,QCheckBox,QProgressBar,QScrollArea)
from .core import Engine,Country,SafetyError
from .transport import SSH,probe,generate_key
from .discovery import discover
from .demo import Demo
from .privacy import report
from .guidance import HomebrewGuide

STRINGS = {
'ko': {
'sub':'서비스 국가 관리 · 실험적 미리보기 0.1.1', 'search':'TV 자동 검색','inspect':'연결 및 조회',
'host':'TV IP 주소','port':'SSH 포트','key':'기존 SSH 개인키','choose':'파일 선택','password':'기존 Root 비밀번호 (선택)',
'legacy':'구형 RSA 호환 · macOS OpenSSH와 기존 개인키 필요', 'connection':'01  TV 연결',
'info':'02  기기 및 서비스 상태','region':'03  서비스 국가','backup':'조회 및 백업','change':'선택한 국가로 변경',
'restore':'백업에서 복구 (실험적)','export':'익명 진단 내보내기','register':'앱 전용 SSH 키 생성 및 등록',
'guide':'Homebrew 안내','target':'대상 국가','safe':'기본 상태: 조회 전용 · 검증된 조합에서만 변경 허용',
'empty':'연결 후 모델 · webOS · 펌웨어 · Root · 현재 국가 · SDX 서버가 표시됩니다.',
'busy':'작업 중…','ready':'준비됨','error':'작업을 완료하지 못했습니다','done':'완료',
'confirm':'설정 변경 승인','question':'기존 설정을 자동 백업한 뒤 서비스 국가를 변경합니다. TV가 재부팅되거나 서비스 약관 재동의를 요청할 수 있습니다. 계속하시겠습니까?',
'pin':'SSH 서버 신원 확인','pintext':'아래 지문을 신뢰할 수 있는 기존 SSH 연결의 지문과 비교하세요. 일치할 때만 승인하세요.',
'pinwarn':'서버 지문이 바뀌었습니다. 기존 승인과 일치하지 않아 연결을 중단했습니다.',
'demo':'시뮬레이터 · 실제 TV에 연결하지 않습니다',
'noreal':'실제 TV에서 변경·복구는 미검증입니다. 최초 테스트는 연결 및 조회부터 진행하세요.',
'keyconfirm':'기존에 승인된 Root 접근으로 공개키를 등록합니다. 개인키는 이 Mac에만 저장합니다. 등록할 SSH 서버의 키 경로를 확인했습니까?',
'path':'TV의 공개키 등록 위치','backupdone':'백업이 저장되었습니다.',
'wait':'진행 중인 작업이 끝난 뒤 앱을 닫아 주세요.',
'sshhelp':'SSH 연결 또는 TV 정보 조회를 완료하지 못했습니다. TV 주소·네트워크·SSH 서버 상태를 확인하세요. 이 오류만으로 Homebrew Channel 설치 여부를 알 수는 없습니다.',
'close':'닫기',
'legacykey':'구형 RSA 모드에는 기존 비암호화 Root SSH 개인키 파일이 필요합니다. 이 모드는 비밀번호 로그인이나 암호화된 키 입력을 지원하지 않습니다.',
},
'en': {
'sub':'Service country management · Experimental preview 0.1.1','search':'Discover TVs','inspect':'Connect & inspect',
'host':'TV IP address','port':'SSH port','key':'Existing SSH private key','choose':'Choose file','password':'Existing root password (optional)',
'legacy':'Legacy RSA · macOS OpenSSH and existing private key required','connection':'01  Connect your TV','info':'02  Device & service status',
'region':'03  Service country','backup':'Inspect & back up','change':'Change selected country','restore':'Restore backup (experimental)',
'export':'Export anonymous diagnostics','register':'Generate & register app SSH key','guide':'Homebrew help',
' target':'Target country','target':'Target country','safe':'Read-only by default · Changes restricted to the validated combination',
'empty':'Connect to view model, webOS, firmware, root, country and SDX server.',
'busy':'Working…','ready':'Ready','error':'Operation could not complete','done':'Completed',
'confirm':'Approve settings change','question':'Back up current settings, then change the service country? Your TV may reboot and request acceptance of new service terms.',
'pin':'Verify SSH server identity','pintext':'Compare this fingerprint with a trusted existing SSH connection. Approve only if they match.',
'pinwarn':'Server fingerprint changed. Connection blocked.', 'demo':'SIMULATOR · No real TV connection',
'noreal':'Physical-TV change and restore remain unverified. Start with Connect & inspect.',
'keyconfirm':'Register a public key through your authorized root connection? The private key stays on this computer. Confirm the SSH server key location first.',
'path':'TV authorized key location','backupdone':'Backup saved.',
'wait':'Please wait for the active operation before closing.',
'sshhelp':'SSH connection or TV inspection could not complete. Check the TV address, network and SSH server status. This error does not establish whether Homebrew Channel is installed.',
'close':'Close',
'legacykey':'Legacy RSA requires an existing unencrypted root SSH private-key file. Password-only or encrypted-key interactive login is not supported in this mode.',
}}

class Worker(QObject):
    result = Signal(object)
    error = Signal(str)
    finished = Signal()
    def __init__(self,fn): super().__init__(); self.fn=fn
    def run(self):
        try: self.result.emit(self.fn())
        except Exception as e:
            # Never display raw transport errors that may include endpoints or credentials.
            self.error.emit(str(e) if isinstance(e,SafetyError) else type(e).__name__)
        finally: self.finished.emit()

class Window(QMainWindow):
    def __init__(self, demo=False):
        super().__init__()
        self.demo=demo; self.lang='ko'; self.engine=None; self.device=None; self.state=None
        self.pins={}; self.thread=None; self.last_backup=None; self.buttons=[]; self.labels={}
        self.data=Path(QStandardPaths.writableLocation(QStandardPaths.AppDataLocation))
        if demo: self.data=self.data/'simulator'
        self.setWindowTitle('LG webOS Region Changer'); self.resize(920,820)
        root=QWidget(); root.setObjectName('content'); self.setCentralWidget(root); layout=QVBoxLayout(root); layout.setContentsMargins(28,22,28,22); layout.setSpacing(12)
        title=QHBoxLayout(); heading=QLabel('LG webOS Region Changer'); heading.setObjectName('title'); title.addWidget(heading); title.addStretch()
        self.language=QComboBox(); self.language.addItems(['한국어','English']); self.language.currentIndexChanged.connect(self.translate); title.addWidget(self.language); layout.addLayout(title)
        self.sub=QLabel(); layout.addWidget(self.sub)
        self.banner=QLabel(); self.banner.setObjectName('banner'); self.banner.setWordWrap(True); layout.addWidget(self.banner)
        self.conn=QGroupBox(); form=QFormLayout(self.conn); form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        self.host=QLineEdit(); self.host.setPlaceholderText('TV IPv4'); self.port=QLineEdit('22'); self.port.setMaximumWidth(90)
        row=QHBoxLayout(); row.addWidget(self.host); row.addWidget(self.port); self.add_button(row,'search',self.search)
        form.addRow(self.label('host'),row)
        self.key=QLineEdit(); kr=QHBoxLayout(); kr.addWidget(self.key); self.add_button(kr,'choose',self.choose_key); form.addRow(self.label('key'),kr)
        self.password=QLineEdit(); self.password.setEchoMode(QLineEdit.Password); form.addRow(self.label('password'),self.password)
        self.legacy=QCheckBox(); form.addRow(self.legacy)
        self.keypath=QComboBox(); self.keypath.addItems(['/var/luna/preferences/webosbrew_authorized_keys','/home/root/.ssh/authorized_keys']); form.addRow(self.label('path'),self.keypath)
        cr=QHBoxLayout(); self.add_button(cr,'inspect',self.connect_tv); self.add_button(cr,'register',self.register); self.add_button(cr,'guide',self.guide); form.addRow(cr); layout.addWidget(self.conn)
        self.info=QGroupBox(); il=QVBoxLayout(self.info); self.details=QLabel(); self.details.setWordWrap(True); self.details.setTextInteractionFlags(Qt.TextSelectableByMouse); il.addWidget(self.details); layout.addWidget(self.info)
        self.region=QGroupBox(); rl=QVBoxLayout(self.region); self.target=QComboBox(); self.target.addItem('한국 / South Korea · KR / KOR',Country('KR','KR','KOR','Korea')); rl.addWidget(self.target)
        actions=QHBoxLayout(); self.add_button(actions,'backup',self.backup); self.change_button=self.add_button(actions,'change',self.change); self.add_button(actions,'restore',self.restore); rl.addLayout(actions); layout.addWidget(self.region)
        bottom=QHBoxLayout(); self.add_button(bottom,'export',self.export); self.status=QLabel(); bottom.addWidget(self.status); layout.addLayout(bottom)
        self.progress=QProgressBar(); self.progress.setTextVisible(False); self.progress.setMaximumHeight(5); layout.addWidget(self.progress)
        self.logs=QTextEdit(); self.logs.setReadOnly(True); self.logs.setMaximumHeight(105); layout.addWidget(self.logs)
        self.setStyleSheet('QMainWindow{background:#f1f4f8} QWidget{font-size:13px;color:#1c3049} QLabel#title{font-size:25px;font-weight:700} QLabel#banner{padding:12px;background:#e2ecff;border-radius:8px;color:#204f94} QGroupBox{background:white;border:1px solid #d4ddeb;border-radius:9px;margin-top:10px;padding:14px} QGroupBox::title{subcontrol-origin:margin;left:14px;font-weight:bold} QPushButton{padding:8px 12px;border:1px solid #c5d1e2;border-radius:6px;background:#f8faff} QPushButton:hover{background:#e1eaff} QPushButton:disabled{color:#929baa} QLineEdit,QComboBox{padding:6px;border:1px solid #ccd6e3;border-radius:4px;background:white} QTextEdit{background:#15263b;color:#dae6f5;border:0;border-radius:7px} QProgressBar{border:0;background:#d8e1ed} QProgressBar::chunk{background:#3979df}')
        self.setStyleSheet(self.styleSheet()+' QWidget#content{background:#f1f4f8} QScrollArea{border:0;background:#f1f4f8}')
        scroll=QScrollArea(); self.takeCentralWidget(); scroll.setWidget(root); scroll.setWidgetResizable(True); self.setCentralWidget(scroll)
        self.translate()
        if demo: QTimer.singleShot(0,self.connect_tv)

    def tr(self,key): return STRINGS[self.lang][key]
    def label(self,key):
        l=QLabel(); self.labels[key]=l; return l
    def add_button(self,layout,key,fn):
        b=QPushButton(); b.clicked.connect(fn); layout.addWidget(b); self.buttons.append((key,b)); return b
    def translate(self,*args):
        self.lang='ko' if self.language.currentIndex()==0 else 'en'
        for k,b in self.buttons: b.setText(self.tr(k))
        for k,l in self.labels.items(): l.setText(self.tr(k))
        self.sub.setText(self.tr('sub')); self.banner.setText(self.tr('demo') if self.demo else self.tr('safe'))
        self.conn.setTitle(self.tr('connection')); self.info.setTitle(self.tr('info')); self.region.setTitle(self.tr('region'))
        self.legacy.setText(self.tr('legacy')); self.status.setText(self.tr('ready')); self.show_state()
    def show_state(self):
        if not self.device: self.details.setText(self.tr('empty'))
        else:
            d,s=self.device,self.state
            self.details.setText(f'{d.model}  •  webOS {d.webos or "?"}  •  Firmware {d.firmware or "?"}\nRoot: {d.root}  •  Supported: {d.supported}\nConfigd: {s["group"]}  •  Service: {s["code2"]} / {s["code3"]}  •  SDX: {s["host"]}\n'+self.tr('noreal'))
        self.change_button.setEnabled(bool(self.device and self.device.supported and self.device.root))
    def work(self,fn,done=lambda r:None):
        if self.thread: return
        for _,b in self.buttons: b.setEnabled(False)
        self.language.setEnabled(False); self.status.setText(self.tr('busy')); self.progress.setRange(0,0)
        self.thread=QThread(); self.worker=Worker(fn); self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run); self.worker.result.connect(done); self.worker.error.connect(self.error)
        self.worker.finished.connect(self.thread.quit); self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.end_work); self.thread.finished.connect(self.thread.deleteLater); self.thread.start()
    def end_work(self):
        self.thread=None
        for _,b in self.buttons: b.setEnabled(True)
        self.language.setEnabled(True); self.progress.setRange(0,1); self.progress.setValue(1); self.status.setText(self.tr('ready')); self.show_state()
    def error(self,msg):
        self.logs.append(self.tr('error')+': '+msg)
        if msg in ('ConnectionRefusedError','ConnectionError','TimeoutError','AuthenticationException','NoValidConnectionsError','SSHException','EOFError','OSError','PasswordRequiredException','BadAuthenticationType'):
            box=QMessageBox(self); box.setWindowTitle(self.tr('error')); box.setText(self.tr('sshhelp'))
            box.setIcon(QMessageBox.Warning)
            help_button=box.addButton(self.tr('guide'),QMessageBox.ActionRole)
            close_button=box.addButton(self.tr('close'),QMessageBox.RejectRole); box.setDefaultButton(close_button)
            box.exec()
            if box.clickedButton()==help_button: self.guide()
        else:
            QMessageBox.warning(self,self.tr('error'),msg)
    def choose_key(self):
        p,_=QFileDialog.getOpenFileName(self,self.tr('key'))
        if p: self.key.setText(p)
    def search(self):
        def done(hosts):
            if hosts: self.host.setText(hosts[0])
            self.logs.append(('TV: '+', '.join(hosts)) if hosts else ('TV not found. Enter IP manually.'))
        self.work(discover,done)
    def connect_tv(self):
        if self.demo:
            self.engine=Engine(Demo(),self.data,pause=lambda _:None); self.work(self.engine.inspect,self.inspected); return
        host=self.host.text().strip()
        try: port=int(self.port.text())
        except ValueError: self.error('Invalid port'); return
        options=(host,port,self.key.text().strip() or None,self.password.text() or None,self.legacy.isChecked())
        if options[4] and not options[2]:
            self.error(self.tr('legacykey')); return
        self.work(lambda:probe(host,port,legacy=options[4]),lambda fp:QTimer.singleShot(0,lambda:self.approve_connection(options,fp)))
    def approve_connection(self,options,fp):
        if self.thread:
            QTimer.singleShot(50,lambda:self.approve_connection(options,fp)); return
        endpoint=options[:2]
        if endpoint in self.pins and self.pins[endpoint]!=fp:
            self.error(self.tr('pinwarn')); return
        if endpoint not in self.pins:
            if QMessageBox.question(self,self.tr('pin'),self.tr('pintext')+'\n\n'+fp, QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes: return
            self.pins[endpoint]=fp
        old=self.engine
        self.engine=None; self.device=None; self.state=None
        if old: old.t.close()
        t=SSH(options[0],options[1],fp,key=options[2],password=options[3],legacy=options[4]); self.engine=Engine(t,self.data)
        self.password.clear()
        self.work(self.engine.inspect,self.inspected)
    def inspected(self,result):
        self.device,self.state=result; self.show_state(); self.logs.append('Read-only inspection completed.')
    def require(self):
        if not self.engine or not self.device: self.error('Connect & inspect first'); return False
        if not self.demo:
            t=self.engine.t
            if self.host.text().strip()!=t.host or self.port.text().strip()!=str(t.port) or self.legacy.isChecked()!=t.legacy:
                self.error('Connection fields changed. Connect & inspect again before continuing.'); return False
        return True
    def backup(self):
        if self.require(): self.work(self.engine.backup,self.backed_up)
    def backed_up(self,result):
        self.last_backup=result[0]; self.logs.append(self.tr('backupdone')+' '+str(result[0]))
    def confirm(self): return QMessageBox.question(self,self.tr('confirm'),self.tr('question'),QMessageBox.Yes|QMessageBox.No,QMessageBox.No)==QMessageBox.Yes
    def change(self):
        if self.require() and self.confirm():
            target=self.target.currentData()
            self.work(lambda:(self.engine.change(target,approved=True),self.engine.inspect()),self.changed)
    def changed(self,result):
        path,inspection=result
        self.last_backup=path; self.device,self.state=inspection; self.show_state(); self.logs.append(self.tr('done')+' · '+str(path))
    def restore(self):
        if not self.require(): return
        p,_=QFileDialog.getOpenFileName(self,self.tr('restore'),str(self.data),'JSON (*.json)')
        if not p: return
        try:
            data=json.loads(Path(p).read_text()); o=data['original']; target=Country(o['group'],o['code2'],o['code3']).validate()
        except Exception: self.error('Invalid backup'); return
        if self.confirm(): self.work(lambda:(self.engine.change(target,approved=True,restore=p),self.engine.inspect()),self.changed)
    def register(self):
        if not self.require(): return
        if self.demo: self.logs.append('Simulator: registration unavailable'); return
        if QMessageBox.question(self,self.tr('register'),self.tr('keyconfirm'),QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes: return
        t=self.engine.t; path=self.data/'keys'/'id_rsa'; remote=self.keypath.currentText()
        def task():
            self.engine.check(self.engine.inspect()[0])
            public=generate_key(path); t.register_key(public,remote)
            # Verify fresh key login before replacing the authorized bootstrap session.
            test=SSH(t.host,t.port,t.expected,key=path,legacy=t.legacy)
            try:
                if test.run('id -u').strip()!='0': raise SafetyError('New key verification failed')
            finally: test.close()
            t.key=path; t.password=None
            return str(path)
        self.work(task,lambda p:(self.key.setText(p),self.logs.append('SSH key registered and verified.')))
    def guide(self):
        HomebrewGuide(self.lang,self).exec()
    def export(self):
        p,_=QFileDialog.getSaveFileName(self,self.tr('export'),'diagnostics.json','JSON (*.json)')
        if p: Path(p).write_text(json.dumps(report(self.device,self.state,'read_only'),indent=2))
    def closeEvent(self,event):
        if self.thread: QMessageBox.information(self,self.tr('busy'),self.tr('wait')); event.ignore(); return
        if self.engine: self.engine.t.close()
        super().closeEvent(event)

def main():
    app=QApplication(sys.argv); app.setApplicationName('LG webOS Region Changer'); app.setOrganizationName('RegionChanger')
    window=Window('--demo' in sys.argv); window.show()
    if '--smoke' in sys.argv:
        def finish():
            if window.thread: QTimer.singleShot(100,finish); return
            path=Path('build/gui-preview.png'); path.parent.mkdir(exist_ok=True); window.grab().save(str(path)); app.quit()
        QTimer.singleShot(1200,finish)
    return app.exec()
