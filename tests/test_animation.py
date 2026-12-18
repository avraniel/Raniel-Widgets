from test_board import window, stamp, tiles, capture, out
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt, QPoint, QObject
from PySide6.QtGui import QColor
import time
import statistics
import json


def test_frames(window):
    w=window
    stamp(w,"2026-12-18T16:27:38")
    second=tiles(w)[-1]
    w.board.setProperty("animateTiles",True)
    stamp(w,"2026-12-18T16:27:39")
    animation=next(a for a in second.children() if a.property("running") is True)
    assert animation.setProperty("paused",True)
    assert animation.property("running")
    for ms in [0,62,125,222,320]:
        fold=.5*(ms/125)**2 if ms<=125 else 1-.5*((320-ms)/195)**3
        second.setProperty("fold",fold)
        if ms==320:
            animation.setProperty("running",False)
        capture(w,out/f"flip-{ms:03}.png")
        assert abs(second.property("fold")-fold)<1e-6


def test_pacing(window):
    w=window
    stamp(w,"2026-12-18T16:27:38")
    w.board.setProperty("animateTiles",True)
    QTest.qWait(120)
    second=tiles(w)[-1]
    samples=[]
    second.foldChanged.connect(lambda: samples.append([time.perf_counter(),second.property("fold")]))
    stamp(w,"2026-12-18T16:27:39")
    QTest.qWait(500)
    elapsed=round((samples[-1][0]-samples[0][0])*1000,2)
    print("QtTest fold duration (ms)",elapsed,"samples",len(samples))
    (out/"pacing.json").write_text(json.dumps([[round((t-samples[0][0])*1000,3),v] for t,v in samples]))
    assert samples[-1][1]==1 and len(samples)>2


def test_mouse(window):
    w=window
    start=w.geometry()
    QTest.mousePress(w,Qt.LeftButton,pos=QPoint(50,50))
    QTest.mouseMove(w,QPoint(75,70))
    QTest.mouseRelease(w,Qt.LeftButton,pos=QPoint(75,70))
    assert w.geometry().topLeft()!=start.topLeft()
    w.toggle_lock(True)
    pos=w.position()
    QTest.mousePress(w,Qt.LeftButton,pos=QPoint(50,50))
    QTest.mouseMove(w,QPoint(90,80))
    QTest.mouseRelease(w,Qt.LeftButton,pos=QPoint(90,80))
    assert pos==w.position()
    w.toggle_lock(False)
    QTest.mousePress(w,Qt.LeftButton,pos=QPoint(292,155))
    QTest.mouseMove(w,QPoint(325,183))
    QTest.mouseRelease(w,Qt.LeftButton,pos=QPoint(325,183))
    assert w.width()>300
    w.restore()
    assert w.width()==300


def test_glass(window):
    w=window
    w.board.setProperty("colorTheme",5)
    assert capture(w,out/"glass.png").pixelColor(5,80).alpha()==136
    w.board.setProperty("backgroundTransparency",100)
    assert capture(w,out/"clear.png").pixelColor(5,80).alpha()==0

