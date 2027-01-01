from __future__ import annotations
import sys
from pathlib import Path
from threading import Thread
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from urllib.request import build_opener, ProxyHandler
from urllib.error import URLError
import time
from PySide6.QtCore import Qt, QUrl, QSettings, QAbstractNativeEventFilter
from PySide6.QtGui import QAction, QKeySequence, QShortcut, QIcon
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QToolBar, QSlider, QLabel, QSystemTrayIcon,
    QMenu, QMessageBox, QStyle
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings
import ctypes
from ctypes import wintypes

class GlobalHotkeyFilter(QAbstractNativeEventFilter):
    def __init__(self, callback):
        super().__init__()
        self.callback = callback

    def nativeEventFilter(self, event_type, message):
        try:
            msg = ctypes.cast(int(message), ctypes.POINTER(wintypes.MSG)).contents
            if msg.message == 0x0312 and msg.wParam == 1:  # WM_HOTKEY
                self.callback()
                return True, 0
        except Exception:
            pass
        return False, 0

def resource_root() -> Path:
    return Path(sys._MEIPASS) if getattr(sys, "frozen", False) else Path(__file__).resolve().parent

class Companion(QMainWindow):
    def __init__(self, server: ThreadingHTTPServer):
        super().__init__()
        self.server = server
        self.settings_store = QSettings("NTECompanion", "Desktop")
        self.setWindowTitle("异环全能助手")
        self.setMinimumSize(980, 650)
        self.resize(self.settings_store.value("size", self.size()))
        self.move(self.settings_store.value("pos", self.pos()))

        self.web = QWebEngineView(self)
        settings = self.web.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, False)
        self.setCentralWidget(self.web)

        bar = QToolBar("快捷操作", self)
        bar.setMovable(False)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, bar)

        self.pin_action = QAction("窗口置顶", self)
        self.pin_action.setCheckable(True)
        self.pin_action.setChecked(self.settings_store.value("topmost", True, type=bool))
        self.pin_action.triggered.connect(self.toggle_topmost)
        bar.addAction(self.pin_action)

        bar.addSeparator()
        bar.addWidget(QLabel("透明度"))
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(65, 100)
        self.opacity_slider.setFixedWidth(100)
        self.opacity_slider.setValue(self.settings_store.value("opacity", 100, type=int))
        self.opacity_slider.valueChanged.connect(self.set_opacity)
        bar.addWidget(self.opacity_slider)

        bar.addSeparator()
        reload_action = QAction("刷新界面", self)
        reload_action.triggered.connect(self.web.reload)
        bar.addAction(reload_action)
        bar.addSeparator()

        self.shortcut_hide = QShortcut(QKeySequence("Esc"), self)
        self.shortcut_hide.activated.connect(self.hide_to_tray)
        self.global_hotkey_registered = False
        if hasattr(ctypes, "windll"):
            try:
                self.global_hotkey_registered = bool(ctypes.windll.user32.RegisterHotKey(None, 1, 0x0002 | 0x0004, 0x77))
            except Exception:
                self.global_hotkey_registered = False
        if self.global_hotkey_registered:
            self.hotkey_filter = GlobalHotkeyFilter(self.toggle_visibility)
            QApplication.instance().installNativeEventFilter(self.hotkey_filter)
        else:
            self.shortcut_toggle = QShortcut(QKeySequence("F8"), self)
            self.shortcut_toggle.activated.connect(self.toggle_visibility)
        bar.addWidget(QLabel("全局切换：Ctrl+Shift+F8" if self.global_hotkey_registered else "切换：F8（助手聚焦时）"))

        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon))
        tray_menu = QMenu()
        show_action = tray_menu.addAction("显示异环全能助手")
        show_action.triggered.connect(self.show_normal)
        tray_menu.addSeparator()
        exit_action = tray_menu.addAction("退出")
        exit_action.triggered.connect(QApplication.quit)
        self.tray.setContextMenu(tray_menu)
        self.tray.activated.connect(self.on_tray_activated)
        self.tray.setToolTip("异环全能助手")
        self.tray.show()

        self.apply_topmost(self.pin_action.isChecked())
        self.set_opacity(self.opacity_slider.value())
        self.web.load(QUrl(f"http://127.0.0.1:{server.server_port}/ui/index.html"))

    def apply_topmost(self, enabled: bool):
        geometry = self.geometry()
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, enabled)
        self.show()
        self.setGeometry(geometry)

    def toggle_topmost(self, checked: bool):
        self.settings_store.setValue("topmost", checked)
        self.apply_topmost(checked)

    def set_opacity(self, value: int):
        self.setWindowOpacity(value / 100.0)
        self.settings_store.setValue("opacity", value)

    def toggle_visibility(self):
        if self.isVisible():
            self.hide_to_tray()
        else:
            self.show_normal()

    def hide_to_tray(self):
        self.hide()

    def show_normal(self):
        self.show()
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_normal()

    def closeEvent(self, event):
        self.settings_store.setValue("size", self.size())
        self.settings_store.setValue("pos", self.pos())
        event.accept()

def main():
    QApplication.setApplicationName("异环全能助手")
    QApplication.setOrganizationName("NTECompanion")
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setQuitOnLastWindowClosed(True)

    root = resource_root()
    index_file = root / "ui" / "index.html"
    if not index_file.is_file():
        QMessageBox.critical(None, "异环全能助手", f"程序文件不完整，找不到界面文件：\\n{index_file}")
        sys.exit(2)

    # 使用系统分配的空闲端口，避免固定端口被其他程序占用。
    handler = partial(SimpleHTTPRequestHandler, directory=str(root))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    server.daemon_threads = True
    server_thread = Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    # 在交给 Qt WebEngine 之前，先确认本地 HTTP 服务确实能返回页面。
    page_url = f"http://127.0.0.1:{server.server_port}/ui/index.html"
    last_error = None
    # 不读取系统代理设置：某些 Windows 代理/VPN 会错误接管 127.0.0.1 请求。
    local_opener = build_opener(ProxyHandler({}))
    for _ in range(30):
        try:
            with local_opener.open(page_url, timeout=1) as response:
                if response.status == 200 and "异环全能助手".encode("utf-8") in response.read(4096):
                    last_error = None
                    break
                last_error = RuntimeError(f"HTTP 状态异常：{response.status}")
        except Exception as exc:
            last_error = exc
        time.sleep(0.2)
    if last_error is not None:
        server.shutdown()
        QMessageBox.critical(None, "异环全能助手", f"本地网页服务启动失败：\\n{last_error}")
        sys.exit(3)

    win = Companion(server)
    app.aboutToQuit.connect(server.shutdown)
    if win.global_hotkey_registered:
        app.aboutToQuit.connect(lambda: ctypes.windll.user32.UnregisterHotKey(None, 1))
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
