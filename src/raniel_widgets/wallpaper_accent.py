"""Read Windows desktop wallpaper in a worker COM apartment."""
import ctypes as c
import logging
from pathlib import Path
from comtypes import GUID, IUnknown, COMMETHOD, HRESULT, CoInitialize, CoUninitialize, CoCreateInstance
from PySide6.QtCore import QObject, Signal, Slot, QThreadPool
from PySide6.QtGui import QImageReader, QColor

P = c.POINTER
V = c.c_void_p
U = c.c_uint


class Rect(c.Structure):
    _fields_ = [(name, c.c_long) for name in ("left","top","right","bottom")]


class Desktop(IUnknown):
    _iid_ = GUID("{B92B56A9-8B55-4E14-9A89-0199BBB6F93B}")
    _methods_ = [
        COMMETHOD([], HRESULT, "SetWallpaper", (["in"], c.c_wchar_p,"monitor"),(["in"],c.c_wchar_p,"file")),
        COMMETHOD([], HRESULT, "GetWallpaper", (["in"],V,"monitor"),(["out"],P(V),"file")),
        COMMETHOD([], HRESULT, "GetMonitorDevicePathAt", (["in"],U,"index"),(["out"],P(V),"monitor")),
        COMMETHOD([], HRESULT, "GetMonitorDevicePathCount", (["out"],P(U),"count")),
        COMMETHOD([], HRESULT, "GetMonitorRECT", (["in"],V,"monitor"),(["out"],P(Rect),"rect"))
    ]


def wallpaper(origin):
    CoInitialize()
    try:
        desktop = CoCreateInstance(GUID("{C2CF3110-460E-4FC1-B9D0-8A1C0C9CC4BD}"), interface=Desktop)
        try:
            for index in range(desktop.GetMonitorDevicePathCount()):
                device = desktop.GetMonitorDevicePathAt(index)
                try:
                    rect = desktop.GetMonitorRECT(device)
                    if (rect.left, rect.top) == origin:
                        name = desktop.GetWallpaper(device)
                        try:
                            return c.wstring_at(name) if name else ""
                        finally:
                            c.windll.ole32.CoTaskMemFree(V(name))
                finally:
                    c.windll.ole32.CoTaskMemFree(V(device))
        finally:
            del desktop
    finally:
        CoUninitialize()
    return ""


def extract(path):
    reader = QImageReader(path)
    from PySide6.QtCore import QSize
    reader.setScaledSize(QSize(48,48))
    image = reader.read()
    if image.isNull():
        raise ValueError(reader.errorString())
    bins = {}
    for y in range(image.height()):
        for x in range(image.width()):
            color = image.pixelColor(x,y)
            key = (color.hue()//20, color.saturation()//64, color.value()//64)
            bins.setdefault(key, []).append(color.getRgb()[:3])
    best = max(bins, key=lambda k: len(bins[k])*(1+k[1])*(1+k[2]))
    return QColor(*(sum(channel)//len(channel) for channel in zip(*bins[best])))


def fallback():
    color, opaque = U(), U()
    if c.windll.dwmapi.DwmGetColorizationColor(c.byref(color),c.byref(opaque)) == 0:
        return QColor.fromRgb(color.value & 0xffffff)
    return QColor("transparent")


class Accent(QObject):
    ready = Signal(object, QColor)
    changed = Signal(QColor)

    def __init__(self):
        super().__init__()
        self.cache = {}
        self.busy = False
        self.ready.connect(self.finish)

    @Slot(object, QColor)
    def finish(self, origin, color):
        self.busy = False
        if origin == self.origin:
            self.changed.emit(color)
        else:
            self.request(self.origin)

    def request(self, origin):
        self.origin = origin
        if self.busy:
            return
        self.busy = True

        def work():
            color = fallback()
            try:
                path = wallpaper(origin)
                if path:
                    key = (path, Path(path).stat().st_mtime_ns)
                    if self.cache.get(origin, (None,))[0] != key:
                        self.cache[origin] = key, extract(path)
                    color = self.cache[origin][1]
            except Exception:
                logging.exception("Wallpaper unavailable")
            self.ready.emit(origin, color)
        QThreadPool.globalInstance().start(work)

