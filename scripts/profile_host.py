"""Run an isolated, short Windows smoke/profile session."""
import os,sys,time,tempfile,ctypes
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
os.environ["QSG_RENDER_LOOP"]="basic"
from PySide6.QtQuick import QQuickWindow
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer
from raniel_widgets.desktop_host import BoardWindow
from raniel_widgets import settings

QQuickWindow.setDefaultAlphaBuffer(True)
app=QApplication([])
temp=tempfile.TemporaryDirectory()
settings.FILE=Path(temp.name)/"settings.json"
w=BoardWindow()
w.start()
hwnd=ctypes.c_void_p(w.winId())
style=ctypes.windll.user32.GetWindowLongW(hwnd,-20)
print("WS_EX_TOOLWINDOW",bool(style&128),"TOPMOST",bool(style&8),"NOACTIVATE",bool(style&0x8000000))
print("Active",w.isActive(),"DPR",w.devicePixelRatio(),"Screens",len(app.screens()))

def finish():
    counters=(ctypes.c_size_t*12)()
    counters[0]=ctypes.sizeof(counters)
    ok=ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(counters),ctypes.sizeof(counters))
    print("Elapsed seconds",round(time.perf_counter()-wall,3),"CPU seconds",round(time.process_time()-cpu,3),
          "Working set MiB",round(counters[2]/1048576,1) if ok else "unknown")
    app.quit()

def begin():
    global wall,cpu
    wall,cpu=time.perf_counter(),time.process_time()
    QTimer.singleShot(10000,finish)

QTimer.singleShot(1000,begin)
app.exec()
temp.cleanup()

