"""Exercise conditional guidance while blocking browser, network and process access."""
import ast
from contextlib import ExitStack
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from region_changer import guidance


def reject_external(*args, **kwargs):
    raise AssertionError('Guidance must not connect to a TV or launch a process')


def save_preview(dialog, name):
    dialog.scroll.verticalScrollBar().setValue(0)
    QTest.qWait(30)
    path = Path('screenshots') / name
    assert dialog.grab().save(str(path)), f'Could not save {path}'


# Keep the guide independent of the TV engine and network/process modules.
tree = ast.parse(Path(guidance.__file__).read_text())
imports = [node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
assert set(imports) <= {'PySide6.QtCore', 'PySide6.QtGui', 'PySide6.QtWidgets'}
assert not any(isinstance(node, ast.Import) for node in ast.walk(tree))

app = QApplication([])
app.setApplicationName('HomebrewGuideSmoke')
Path('screenshots').mkdir(exist_ok=True)
opened = []
choices = 0
with ExitStack() as stack:
    stack.enter_context(patch('region_changer.guidance.QDesktopServices.openUrl',
                             side_effect=lambda url: opened.append(url.toString()) or True))
    for target in ('socket.socket.connect', 'socket.socket.connect_ex',
                   'socket.create_connection', 'socket.getaddrinfo',
                   'subprocess.Popen', 'subprocess.run', 'os.system'):
        stack.enter_context(patch(target, side_effect=reject_external))
    for language in ('ko', 'en'):
        dialog = guidance.HomebrewGuide(language)
        dialog.show()
        QTest.qWait(30)
        assert dialog.selection.currentIndex() == 0
        assert dialog.root_selection.currentIndex() == 0
        assert not opened, 'Opening guidance must not open a browser'
        assert not dialog.devmode_button.isEnabled()

        for app_index in range(3):
            dialog.selection.setCurrentIndex(app_index)
            for root_index in range(3):
                dialog.root_selection.setCurrentIndex(root_index)
                QTest.qWait(10)
                choices += 1
                assert dialog.body.text() and dialog.path_body.text()
                assert not opened, 'Selecting an app/root state must have no browser side effect'
                assert dialog.devmode_button.isEnabled() == (root_index == 1)
                assert (guidance.DEVMODE_URL in dialog.allowed_links) == (root_index == 1)
                assert (guidance.DEV_MANAGER_URL in dialog.allowed_links) == (root_index == 1)
                if root_index != 1:
                    # Even direct calls cannot bypass the current Root choice.
                    dialog.open_link(guidance.DEVMODE_URL)
                    dialog.open_link(guidance.LG_DEVMODE_URL)
                    dialog.open_link(guidance.DEV_MANAGER_URL)
                    dialog.devmode_button.click()
                    assert not opened
                for invalid in ('https://invalid.example/', 'file:///tmp/guide.html',
                                guidance.INSTALL_URL + '?tv=private'):
                    dialog.open_link(invalid)
                assert not opened, 'Only fixed, currently applicable documentation URLs are allowed'

        # Verify the conditional text carries the behavior-changing instructions.
        dialog.selection.setCurrentIndex(1)
        dialog.root_selection.setCurrentIndex(0)
        assert ('설치·재설치하지' if language == 'ko' else 'Do not install or reinstall') in dialog.path_body.text()
        save_preview(dialog, 'homebrew-missing-' + language + '.png')

        dialog.root_selection.setCurrentIndex(1)
        assert 'prisoner / 9922' in dialog.path_body.text()
        assert 'root / 22' in dialog.path_body.text()
        assert 'Key Server' in dialog.path_body.text()
        assert '.ipk' in dialog.path_body.text()
        assert ('만료' if language == 'ko' else 'expiration') in dialog.path_body.text()
        save_preview(dialog, 'homebrew-devmode-' + language + '.png')
        dialog.devmode_button.click()
        dialog.lg_devmode_button.click()
        dialog.dev_manager_button.click()
        assert opened == [guidance.DEVMODE_URL, guidance.LG_DEVMODE_URL, guidance.DEV_MANAGER_URL]
        opened.clear()

        dialog.selection.setCurrentIndex(2)
        dialog.root_selection.setCurrentIndex(2)
        assert ('설치 없이' if language == 'ko' else 'without installing') in dialog.path_body.text()
        assert 'Root status' in dialog.path_body.text()
        assert ('조회 전용' if language == 'ko' else 'read-only') in dialog.path_body.text()
        save_preview(dialog, 'homebrew-existing-root-' + language + '.png')
        for url, button in dialog.link_buttons.items():
            if url in dialog.allowed_links:
                button.click()
        assert opened == [url for url in dialog.link_buttons if url in dialog.allowed_links]
        opened.clear()
        dialog.close()
        assert not opened, 'Closing guidance must have no browser side effect'

print(f'Homebrew guide: {choices} localized app/root choices; conditional Developer Mode and existing-root paths passed; '
      'no implicit browser/network/process access; fixed documentation links only')
