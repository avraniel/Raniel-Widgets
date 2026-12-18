from PySide6.QtCore import QSize
from PySide6.QtTest import QTest
from test_board import window, BoardWindow, settings, capture, out, stamp


def test_size_menu(window):
    w = window
    stamp(w, "2026-12-18T16:27:38")
    actions = {a.data(): a for a in w.size_menu.actions()}
    assert list(actions) == [100,125,150,175,200,250,300]
    w.update_sizes()
    assert actions[100].isChecked()
    for percent in actions:
        if actions[percent].isEnabled():
            actions[percent].trigger()
            QTest.qWait(40)
            assert w.size() == QSize(round(3*percent),round(1.64*percent))
            w.update_sizes()
            assert [a.data() for a in actions.values() if a.isChecked()] == [percent]
    actions[200].trigger()
    QTest.qWait(60)
    assert w.board.property("uiScale") == 2
    capture(w,out/"double.png")
    assert settings.load()[1]["width"] == 600
    w.hide()
    reopened = BoardWindow()
    try:
        reopened.show()
        QTest.qWait(80)
        assert reopened.size() == QSize(600,328)
    finally:
        reopened.hide()
        reopened.deleteLater()


def test_size_compact_near_edge(window):
    w = window
    w.apply(dict(settings.DEFAULT,showDate=False,showSeconds=False,showWeekday=False))
    area = w.screen().availableGeometry()
    w.setPosition(area.right()-300,area.bottom()-164)
    w.update_sizes()
    next(a for a in w.size_menu.actions() if a.data()==200).trigger()
    QTest.qWait(80)
    assert w.size()==QSize(412,244)
    assert area.contains(w.geometry())

