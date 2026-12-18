import math
import sys
import subprocess
import winreg
from pathlib import Path
from PySide6.QtCore import Qt, QUrl, QTimer, QSize, QRect, QPoint
from PySide6.QtGui import QColor, QIcon, QCursor
from PySide6.QtQuick import QQuickView
from PySide6.QtWidgets import QApplication, QSystemTrayIcon, QMenu, QFileDialog, QMessageBox
from . import settings
from .wallpaper_accent import Accent

UI = Path(__file__).parent / "widgets/split_flap_board/ui"


def constrain(rect, screens):
    area = max(screens, key=lambda a: (a.intersected(rect).width()*a.intersected(rect).height()
                                       if a.intersects(rect) else 0))
    rect = QRect(rect)
    rect.setSize(rect.size().boundedTo(area.size()))
    rect.moveLeft(max(area.left(), min(rect.left(), area.right()-rect.width()+1)))
    rect.moveTop(max(area.top(), min(rect.top(), area.bottom()-rect.height()+1)))
    return rect


def startup(enabled):
    command = [sys.executable]
    if not getattr(sys, "frozen", False):
        command = [str(Path(sys.executable).with_name("pythonw.exe")), str(UI.parents[3]/"launch.py")]
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run") as key:
        if enabled:
            winreg.SetValueEx(key,"RanielWidgets",0,winreg.REG_SZ,subprocess.list2cmdline(command))
        else:
            try:
                winreg.DeleteValue(key,"RanielWidgets")
            except FileNotFoundError:
                pass


class BoardWindow(QQuickView):
    def __init__(self):
        super().__init__()
        self.appearance, self.host = settings.load()
        self.setTitle("Raniel Widgets")
        self.setFlags(Qt.Tool | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus)
        self.setColor(Qt.transparent)
        self.setResizeMode(QQuickView.SizeRootObjectToView)
        self.setSource(QUrl.fromLocalFile(str(UI/"Board.qml")))
        self.board = self.rootObject()
        if not self.board:
            raise RuntimeError(self.errors())
        self.apply(self.appearance)
        self.load_font()
        h = self.host
        self.setGeometry(h["x"],h["y"],h["width"],h["height"])
        self.recover()
        self.editor = QQuickView()
        self.editor.setTitle("Split-Flap Board — Appearance")
        self.editor.setColor(QApplication.palette().window().color())
        self.editor.setResizeMode(QQuickView.SizeRootObjectToView)
        self.editor.setSource(QUrl.fromLocalFile(str(UI/"ConfigAppearance.qml")))
        self.editor.setMinimumSize(QSize(490,300))
        self.page = self.editor.rootObject()
        if not self.page:
            raise RuntimeError(self.editor.errors())
        self.page.action.connect(self.action)
        self.editor.visibleChanged.connect(self.editor_visible)
        self.visibleChanged.connect(self.sync_visibility)
        self.loading = False
        for key in settings.DEFAULT:
            getattr(self.page,"cfg_"+key+"Changed").connect(self.preview)
        self.menu = QMenu()
        self.menu.addAction("Configure Split-Flap Board…", self.configure)
        self.size_menu = self.menu.addMenu("Size")
        for percent in (100, 125, 150, 175, 200, 250, 300):
            action = self.size_menu.addAction(f"{percent}%")
            action.setCheckable(True)
            action.setData(percent)
        self.size_menu.aboutToShow.connect(self.update_sizes)
        self.size_menu.triggered.connect(self.select_size)
        self.lock = self.menu.addAction("Lock position")
        self.lock.setCheckable(True)
        self.lock.setChecked(h["locked"])
        self.lock.triggered.connect(self.toggle_lock)
        self.menu.addAction("Restore position and size", self.restore)
        self.menu.addSeparator()
        self.font_action = self.menu.addAction("Select Anurati font…", self.choose_font)
        self.menu.addAction("Use system fallback for Anurati", lambda: self.change_font(""))
        self.autostart = self.menu.addAction("Start with Windows")
        self.autostart.setCheckable(True)
        self.autostart.setChecked(h["startup"])
        self.autostart.triggered.connect(self.set_startup)
        self.menu.addSeparator()
        self.menu.addAction("Quit", QApplication.quit)
        self.tray = QSystemTrayIcon(self)
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self.activate)
        self.board.anuratiReadyChanged.connect(self.font_status)
        self.font_status()
        self.save_timer = QTimer(self,interval=350,singleShot=True)
        self.save_timer.timeout.connect(self.persist)
        for signal in [self.xChanged,self.yChanged,self.widthChanged,self.heightChanged]:
            signal.connect(self.queue_save)
        self.accent = Accent()
        self.accent.changed.connect(lambda color: self.board.setProperty("wallpaperAccent",color))
        self.wall_timer = QTimer(self,interval=30000)
        self.wall_timer.timeout.connect(self.refresh)
        self.wall_timer.start()
        self.screenChanged.connect(self.refresh)
        app = QApplication.instance()
        app.screenRemoved.connect(self.recover)
        app.screenAdded.connect(self.watch)
        for screen in app.screens():
            self.watch(screen)
        app.aboutToQuit.connect(self.persist)
        self.drag = None

    def sync_visibility(self, visible):
        board = self.rootObject()
        if board is not None:
            board.setVisible(visible)

    def start(self):
        self.show()
        self.refresh()
        QTimer.singleShot(200,self.show_tray)

    def show_tray(self):
        from PySide6.QtGui import QPixmap
        self.tray.setIcon(QIcon(QPixmap.fromImage(self.grabWindow())))
        self.tray.show()

    def watch(self,screen):
        screen.availableGeometryChanged.connect(self.recover)
        screen.logicalDotsPerInchChanged.connect(self.recover)

    def recover(self,*_):
        areas = [s.availableGeometry() for s in QApplication.screens()]
        if areas:
            self.setGeometry(constrain(self.geometry(),areas))

    def preset_size(self, percent):
        width = self.board.property("idealWidth")
        height = self.board.property("idealHeight")
        return QSize(round(width * percent / 100), round(height * percent / 100))

    def update_sizes(self):
        area = self.screen().availableGeometry()
        for action in self.size_menu.actions():
            size = self.preset_size(action.data())
            action.setChecked(self.size() == size)
            action.setEnabled(area.size().expandedTo(size) == area.size())

    def select_size(self, action):
        rect = QRect(self.position(), self.preset_size(action.data()))
        self.setGeometry(constrain(rect, [self.screen().availableGeometry()]))
        self.persist()

    def restore(self):
        screen = QApplication.primaryScreen()
        origin = screen.availableGeometry().topLeft()+QPoint(60,60)
        self.setGeometry(QRect(origin,QSize(self.board.property("idealWidth"),self.board.property("idealHeight"))))
        self.showNormal()
        self.raise_()
        self.recover()

    def refresh(self,*_):
        if self.screen() and self.board.property("colorTheme")==3:
            point = self.screen().geometry().topLeft()
            self.accent.request((point.x(),point.y()))

    def activate(self,reason):
        if reason == QSystemTrayIcon.Trigger:
            self.showNormal()
            self.raise_()
        elif reason == QSystemTrayIcon.DoubleClick:
            self.configure()

    def toggle_lock(self,value):
        self.host["locked"] = value
        self.persist()

    def set_startup(self,value):
        try:
            startup(value)
            self.host["startup"] = value
            self.persist()
        except OSError as exc:
            self.autostart.setChecked(not value)
            QMessageBox.warning(None,"Startup",str(exc))

    def load_font(self):
        path = self.host["font"]
        self.board.setProperty("anuratiPath", QUrl.fromLocalFile(path) if path and Path(path).is_file() else QUrl())

    def change_font(self,path):
        self.host["font"] = path
        self.load_font()
        self.font_status()
        self.persist()

    def choose_font(self):
        path,_ = QFileDialog.getOpenFileName(None,"Select authorized Anurati font","","Fonts (*.otf *.ttf)")
        if path:
            from PySide6.QtGui import QRawFont
            if "anurati" not in QRawFont(path,20).familyName().lower():
                QMessageBox.warning(None,"Font","This file does not identify itself as Anurati.")
                return
            self.change_font(path)

    def font_status(self):
        status = "Anurati loaded" if self.board.property("anuratiReady") else "Anurati missing (system fallback)"
        self.tray.setToolTip("Raniel Widgets — "+status)
        self.font_action.setText(status+" — Select file…")

    def queue_save(self,*_):
        self.save_timer.start()

    def persist(self):
        r = self.geometry()
        self.host.update(x=r.x(),y=r.y(),width=r.width(),height=r.height(),
                         monitor=self.screen().name() if self.screen() else "")
        try:
            settings.save(self.appearance,self.host)
            return True
        except (ValueError,OSError) as exc:
            QMessageBox.warning(None,"Cannot save settings",str(exc))
            return False

    def apply(self,values):
        previous = self.board.property("colorTheme")
        for key,value in values.items():
            if key=="secondsColor":
                value = QColor(value)
            self.board.setProperty("weekdayFontChoice" if key=="weekdayFont" else key,value)
        self.setMinimumSize(QSize(*(math.ceil(self.board.property(k)*.7) for k in ("idealWidth","idealHeight"))))
        if previous != values["colorTheme"] and hasattr(self,"accent"):
            self.refresh()

    def populate(self,values):
        self.loading = True
        for key,value in values.items():
            self.page.setProperty("cfg_"+key,QColor(value) if key=="secondsColor" else value)
        self.loading = False
        self.preview()

    def editor_visible(self,visible):
        if not visible and self.rootObject() is not None:
            self.apply(self.appearance)

    def configure(self):
        if not self.editor.isVisible():
            self.populate(self.appearance)
            self.editor.show()
        self.editor.raise_()
        self.editor.requestActivate()

    def preview(self,*_):
        if self.loading:
            return
        values = {}
        for key,default in settings.DEFAULT.items():
            value = self.page.property("cfg_"+key)
            if key=="secondsColor":
                value = value.name(QColor.HexArgb if value.alpha()!=255 else QColor.HexRgb)
            values[key] = type(default)(value)
        self.draft = settings.validate(values,settings.DEFAULT)
        self.apply(self.draft)

    def action(self,command):
        if command=="reset":
            self.populate(settings.DEFAULT)
        elif command=="cancel":
            self.apply(self.appearance)
            self.editor.hide()
        else:
            previous,self.appearance = self.appearance,self.draft.copy()
            if not self.persist():
                self.appearance = previous
            elif command=="ok":
                self.editor.hide()

    def mousePressEvent(self,event):
        if event.button()==Qt.RightButton:
            self.menu.popup(QCursor.pos())
        elif event.button()==Qt.LeftButton and not self.host["locked"]:
            self.drag = (event.globalPosition().toPoint(), self.geometry(), self.corner(event))

    def corner(self,event):
        return event.position().x()>self.width()-18 and event.position().y()>self.height()-18

    def mouseMoveEvent(self,event):
        if self.drag:
            start,rect,resize = self.drag
            delta = event.globalPosition().toPoint()-start
            if resize:
                self.resize((rect.size()+QSize(delta.x(),delta.y())).expandedTo(self.minimumSize()))
            else:
                self.setPosition(rect.topLeft()+delta)
        else:
            self.setCursor(Qt.ArrowCursor if self.host["locked"] else
                           Qt.SizeFDiagCursor if self.corner(event) else Qt.SizeAllCursor)

    def mouseReleaseEvent(self,event):
        if self.drag:
            self.drag = None
            self.recover()

