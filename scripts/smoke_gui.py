"""Exercise both languages, backup, change, restore and anonymous export with simulator only."""
import json
import sys
import tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication,QMessageBox,QFileDialog
from region_changer.gui import Window

app=QApplication([]); app.setApplicationName('RegionChangerSmoke')
w=Window(demo=True); w.data=Path(tempfile.mkdtemp(prefix='region-gui-test-')); w.show()
def wait():
    for _ in range(600):
        QTest.qWait(20)
        if w.thread is None: return
    raise AssertionError('GUI job timed out')
QTest.qWait(100); wait(); assert w.device.supported; assert w.state['code2']=='US7'
QMessageBox.question=lambda *a,**k:QMessageBox.Yes
w.backup(); wait(); original=w.last_backup; assert original.exists()
w.change(); wait(); assert w.state['code2']=='KR'
QFileDialog.getOpenFileName=lambda *a,**k:(str(original),'')
w.restore(); wait(); assert w.state['code2']=='US7'
w.logs.clear(); w.logs.append('Simulator checks passed. No real TV connected.')
w.language.setCurrentIndex(1); assert w.sub.text().startswith('Service')
Path('build').mkdir(exist_ok=True); w.grab().save('build/gui-preview-en.png')
w.language.setCurrentIndex(0); w.grab().save('build/gui-preview.png')
out=w.data/'diagnostics.json'; QFileDialog.getSaveFileName=lambda *a,**k:(str(out),'')
w.export(); assert 'binding' not in out.read_text(); assert json.loads(out.read_text())['region']['code2']=='US7'
w.close(); print('GUI simulator: Korean/English, backup, KR change, restore and anonymous export passed')
