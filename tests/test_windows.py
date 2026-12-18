from test_board import window, app, capture, out
from PySide6.QtCore import QPoint, Qt, QObject
from PySide6.QtTest import QTest
from PySide6.QtGui import QColor
from raniel_widgets.wallpaper_accent import wallpaper
from raniel_widgets import settings
import pytest


def test_monitors(window):
    if len(app.screens())<2:
        pytest.skip("Two monitors required")
    w=window
    w.apply(dict(settings.DEFAULT,colorTheme=3))
    for index,screen in enumerate(app.screens()):
        origin=screen.availableGeometry().topLeft()
        w.setPosition(origin+QPoint(100,100))
        from PySide6.QtCore import QEventLoop,QTimer
        loop=QEventLoop()
        QTimer.singleShot(1500,loop.quit)
        loop.exec()
        print("Accent worker busy",w.accent.busy,"cached",len(w.accent.cache))
        assert w.screen()==screen
        image=capture(w,out/f"monitor-{index}.png")
        assert abs(image.width()-300*w.devicePixelRatio())<1
        point=screen.geometry().topLeft()
        path=wallpaper((point.x(),point.y()))
        print("Monitor",index,"DPR",w.devicePixelRatio(),"Wallpaper available",bool(path),
              "Accent",w.board.property("wallpaperAccent").name())
        assert not w.accent.busy
        assert w.board.property("wallpaperAccent").alpha()>0
        if path:
            assert w.board.property("wallpaperAccent")==w.accent.cache[(point.x(),point.y())][1]
    w.persist()
    assert settings.load()[1]["monitor"]==w.screen().name()


def test_dialog(window):
    w=window
    w.configure()
    QTest.qWait(80)
    controls=w.page.findChildren(QObject)
    button=next(t for t in controls if str(t.property("text")).startswith("Choose color"))
    dialog=next(t for t in controls if t.property("title")=="Choose seconds color")
    w.page.setProperty("cfg_showSeconds",False)
    assert not button.property("enabled")
    w.page.setProperty("cfg_showSeconds",True)
    assert button.property("enabled")
    w.page.setProperty("cfg_secondsColor",QColor("#80ff00ff"))
    from PySide6.QtCore import QMetaObject, QTimer
    QTimer.singleShot(400,lambda: QMetaObject.invokeMethod(dialog,"reject"))
    button.clicked.emit()
    QTest.qWait(180)
    assert dialog.property("selectedColor")==QColor("#80ff00ff")
    QTest.qWait(300)
    w.editor.close()
    assert w.board.property("secondsColor")==QColor(settings.DEFAULT["secondsColor"])


def test_resume(window):
    w=window
    timer=next(t for t in w.board.children() if t.property("interval")==100)
    w.hide()
    QTest.qWait(50)
    assert not timer.property("running")
    from PySide6.QtCore import QDateTime
    w.board.setProperty("now",QDateTime.fromString("2020-01-01T10:00:00",Qt.ISODate))
    w.show()
    QTest.qWait(250)
    assert timer.property("running")
    assert abs(w.board.property("now").secsTo(QDateTime.currentDateTime()))<2

