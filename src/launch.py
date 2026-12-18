import os
import sys
import logging
from pathlib import Path

os.environ.setdefault("QSG_RENDER_LOOP","basic")
from PySide6.QtCore import QThreadPool, QTimer, QLockFile, qInstallMessageHandler
from PySide6.QtWidgets import QApplication
from PySide6.QtQuick import QQuickWindow
from raniel_widgets import settings
from raniel_widgets.desktop_host import BoardWindow


def main():
    smoke = "--smoke" in sys.argv
    if smoke:
        settings.FILE = Path(os.environ["TEMP"])/"RanielWidgetsSmoke/settings.json"
    folder = settings.FILE.parent
    folder.mkdir(exist_ok=True,parents=True)
    logging.basicConfig(filename=folder/"runtime.log",level=logging.INFO)
    sys.excepthook = lambda *exc: logging.error("Unhandled exception",exc_info=exc)
    qInstallMessageHandler(lambda level, context, message: logging.warning("%s",message))
    QQuickWindow.setDefaultAlphaBuffer(True)
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    lock = QLockFile(str(folder/"app.lock"))
    lock.setStaleLockTime(0)
    if not lock.tryLock(0):
        return 2
    window = BoardWindow()
    window.start()
    if smoke:
        def check():
            image = window.grabWindow()
            ok = window.editor.isVisible() and not image.isNull() and image.pixelColor(0,0).alpha()==0
            logging.info("Smoke check %s %s",ok,window.rendererInterface().graphicsApi())
            app.exit(0 if ok else 3)
    if smoke:
        QTimer.singleShot(400,window.configure)
        QTimer.singleShot(1200,check)
    code = app.exec()
    QThreadPool.globalInstance().waitForDone()
    return code


if __name__=="__main__":
    sys.exit(main())
