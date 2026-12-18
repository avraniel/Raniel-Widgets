import os
os.environ["QSG_RENDER_LOOP"]="basic"
from pathlib import Path
from PySide6.QtCore import Qt,QUrl,qVersion
from PySide6.QtQuick import QQuickView,QQuickWindow
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest

QQuickWindow.setDefaultAlphaBuffer(True)
app=QApplication([])
print(qVersion(),app.font().family())
for name in ["Board","ConfigAppearance"]:
    view=QQuickView()
    view.setFlags(Qt.Tool|Qt.FramelessWindowHint|Qt.WindowDoesNotAcceptFocus)
    view.setColor(Qt.transparent)
    view.setSource(QUrl.fromLocalFile(str(Path("src/raniel_widgets/widgets/split_flap_board/ui",name+".qml").resolve())))
    root=view.rootObject()
    assert root
    if name=="Board":
        view.setResizeMode(QQuickView.SizeRootObjectToView)
        view.resize(300,164)
    view.show()
    QTest.qWait(400)
    img=view.grabWindow()
    print(name,view.rendererInterface().graphicsApi(),img.size(),img.pixelColor(0,0).alpha(),view.devicePixelRatio())
    if name=="Board":
        for i in range(6):
            root.setProperty("tileFont",i)
            print(i,root.property("tileFontFamily"))
    view.close()
