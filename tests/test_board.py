import os
os.environ["QSG_RENDER_LOOP"]="basic"
import hashlib
import itertools
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import pytest
from PySide6.QtCore import QDateTime, QLocale, QRect, QObject, Qt, QUrl
from PySide6.QtGui import QColor
from PySide6.QtQuick import QQuickWindow, QQuickItem
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from raniel_widgets import settings
from raniel_widgets.desktop_host import BoardWindow, UI, constrain

QQuickWindow.setDefaultAlphaBuffer(True)
app=QApplication([])
app.setQuitOnLastWindowClosed(False)
out=Path("captures")
out.mkdir(exist_ok=True)


def test_source():
    hashes=json.loads(Path("docs/hashes.json").read_text())
    for name,digest in hashes.items():
        assert hashlib.sha256((Path("reference")/name).read_bytes()).hexdigest()==digest
        if "/fonts/" in name or name.endswith(("FlapTile.qml","ShapeBackdrop.qml")):
            assert hashlib.sha256((UI.parent/name.split("contents/")[1]).read_bytes()).hexdigest()==digest
    xml=ET.parse("reference/split-flap-board/contents/config/main.xml")
    values={e.get("name"):e.find("{*}default").text for e in xml.findall(".//{*}entry")}
    assert values=={k:str(v).lower() for k,v in settings.DEFAULT.items()}


def test_storage(tmp_path):
    p=tmp_path/"settings.json"
    values=dict(settings.DEFAULT,secondsColor="#80112233",showSeconds=False)
    settings.save(values,settings.HOST,p)
    assert settings.load(p)==(values,settings.HOST)
    for key,bad in [("tileFont",6),("colorTheme",True),("secondsColor","red"),("showDate",1),("lineTransparency",-1)]:
        with pytest.raises(ValueError):
            settings.save({**values,key:bad},settings.HOST,p)
    assert settings.load(p)[0]==values
    p.write_text("invalid")
    assert settings.load(p)[0]==settings.DEFAULT and list(tmp_path.glob("*.corrupt"))


def test_recover():
    screens=[QRect(0,0,1280,720),QRect(-1920,0,1920,1080)]
    rect=QRect(-1600,0,320,180)
    assert constrain(rect,screens)==rect
    assert screens[0].contains(constrain(rect,screens[:1]))


@pytest.fixture
def window(tmp_path,monkeypatch,request):
    monkeypatch.setattr(settings,"FILE",tmp_path/"test.json")
    QLocale.setDefault(QLocale("en_US"))
    w=BoardWindow()
    w.show()
    QTest.qWait(120)
    timer=next(t for t in w.board.children() if t.property("interval")==100)
    if request.node.name != "test_resume":
        timer.setProperty("running",False)
    w.board.setProperty("animateTiles",False)
    yield w
    w.editor.hide()
    w.hide()
    w.deleteLater()
    app.processEvents()


def tiles(w):
    return [t for t in w.board.findChildren(QQuickItem) if t.property("fold") is not None]


def stamp(w,time):
    w.board.setProperty("now",QDateTime.fromString(time,Qt.ISODate))


def capture(w,path):
    QTest.qWait(80)
    image=w.grabWindow()
    assert not image.isNull() and image.pixelColor(0,0).alpha()==0
    assert image.save(str(path))
    return image


def test_preview(window):
    w=window
    w.configure()
    QTest.qWait(150)
    assert w.editor.grabWindow().save(str(out/"appearance.png"))
    values=dict(use24Hour=True,showWeekday=False,showDate=False,showSeconds=False,animateTiles=False,
        colorTheme=6,backgroundTransparency=37,lineTransparency=59,tileTransparency=88,
        tileFont=3,weekdayFont=4,secondsColor="#80ff0000")
    for key,value in values.items():
        w.page.setProperty("cfg_"+key,QColor(value) if key=="secondsColor" else value)
        actual=w.board.property("weekdayFontChoice" if key=="weekdayFont" else key)
        assert actual==(QColor(value) if key=="secondsColor" else value)
    assert w.draft==values
    w.action("apply")
    assert settings.load()[0]==values
    w.action("reset")
    assert w.draft==settings.DEFAULT
    w.action("cancel")
    assert w.board.property("colorTheme")==6
    w.configure()
    w.action("reset")
    w.action("ok")
    assert settings.load()[0]==settings.DEFAULT


def test_themes(window):
    w=window
    stamp(w,"2026-12-18T16:27:38")
    w.board.setProperty("wallpaperAccent",QColor("#4889c7"))
    dest=Path(os.environ.get("PREVIEWS","captures/themes"))
    dest.mkdir(exist_ok=True,parents=True)
    seen=set()
    for i,name in enumerate(["teal","amber","midnight","wallpaper","amoled","glass","oneplus"]):
        w.board.setProperty("colorTheme",i)
        image=capture(w,dest/f"{i}-{name}.png")
        print(name,image.size(),image.pixelColor(5,80).alpha(),w.board.property("tileFontFamily"))
        seen.add(hashlib.sha256(image.bits()).digest())
    assert len(seen)==7
    assert w.board.property("usePoppins")


def test_variants(window):
    w=window
    b=w.board
    stamp(w,"2026-12-18T16:27:38")
    for weekday,date,seconds in itertools.product([False,True],repeat=3):
        for k,v in zip(["showWeekday","showDate","showSeconds"],[weekday,date,seconds]):
            b.setProperty(k,v)
        size=(300 if date or seconds else 206,164 if weekday else 122)
        assert (b.property("idealWidth"),b.property("idealHeight"))==size
        w.setMinimumSize(w.minimumSize()*0)
        w.resize(*size)
        capture(w,out/f"layout-{int(weekday)}{int(date)}{int(seconds)}.png")
        assert b.property("uiScale")==1
    system=app.font().family()
    fonts=["Chakra Petch","Orbitron","Barlow","Poppins"]
    for i,expected in enumerate([system,*fonts,system]):
        b.setProperty("tileFont",i)
        b.setProperty("weekdayFontChoice",i)
        assert b.property("tileFontFamily")==expected
        assert b.property("weekdayFontFamily")==[system,system,*fonts][i]
        capture(w,out/f"font-{i}.png")
    for key in ["line","tile","background"]:
        for v in range(0,101,25):
            b.setProperty(key+"Transparency",v)
            assert b.property(key+"Opacity")==pytest.approx(1-v/100)
            capture(w,out/f"{key}-{v}.png")
        b.setProperty(key+"Transparency",0)


@pytest.mark.parametrize("locale",["en_US","fr_FR"])
def test_times(window,locale):
    w=window
    QLocale.setDefault(QLocale(locale))
    hour,minute,date,second=tiles(w)
    for full in [False,True]:
        w.board.setProperty("use24Hour",full)
        for t in ["2026-12-31T11:59:59","2026-12-31T12:00:00","2026-12-31T12:59:59","2026-12-31T13:00:00","2026-12-31T23:59:59","2027-01-01T00:00:00","2027-03-28T01:59:59","2027-03-28T03:00:00","2027-10-31T02:59:59","2027-10-31T02:00:00"]:
            stamp(w,t)
            h=int(t[11:13])
            assert hour.property("value")==f"{(h if full else h%12 or 12):02}"
            assert hour.property("marker")==("" if full else ("PM" if h>=12 else "AM"))
            assert minute.property("value")==t[14:16]
            assert second.property("value")==t[-2:]+"s"
            assert date.property("value")==QLocale().toString(QDateTime.fromString(t,Qt.ISODate).date(),"dd MMM").upper()
    capture(w,out/f"{locale}.png")


def test_flip(window):
    w=window
    stamp(w,"2026-12-18T16:27:38")
    w.board.setProperty("animateTiles",True)
    stamp(w,"2026-12-18T16:27:39")
    second=tiles(w)[-1]
    QTest.qWait(75)
    assert 0<second.property("fold")<1
    assert all(t.property("fold")==1 for t in tiles(w)[:-1])
    stamp(w,"2026-12-18T16:27:40")
    assert second.property("previousValue")=="39s"
    QTest.qWait(400)
    assert second.property("fold")==1
    stamp(w,"2026-12-18T16:27:41")
    w.board.setProperty("animateTiles",False)
    fold=second.property("fold")
    QTest.qWait(100)
    assert second.property("fold")==fold

