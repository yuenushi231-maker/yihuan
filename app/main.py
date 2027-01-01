from __future__ import annotations
import os, sys
from pathlib import Path
from PySide6.QtCore import QUrl, Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QApplication, QMainWindow, QToolBar, QMessageBox
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings

def resource_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent

class Companion(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("异环全能助手")
        self.resize(1440, 900)
        self.setMinimumSize(980, 650)
        self.web = QWebEngineView(self)
        settings = self.web.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        self.setCentralWidget(self.web)
        bar = QToolBar("快捷操作", self)
        bar.setMovable(False)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, bar)
        self.pin_action = QAction("窗口置顶", self)
        self.pin_action.setCheckable(True)
        self.pin_action.setChecked(True)
        self.pin_action.triggered.connect(self.toggle_topmost)
        bar.addAction(self.pin_action)
        reload_action = QAction("刷新界面", self)
        reload_action.triggered.connect(self.web.reload)
        bar.addAction(reload_action)
        self.web.load(QUrl.fromLocalFile(str(resource_root() / "ui" / "index.html")))
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        self.show()

    def toggle_topmost(self, checked: bool):
        geometry = self.geometry()
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, checked)
        self.show()
        self.setGeometry(geometry)

def main():
    QApplication.setApplicationName("异环全能助手")
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = Companion()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
