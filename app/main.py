from __future__ import annotations
import sys
from pathlib import Path
from threading import Thread
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlsplit, unquote
import mimetypes
import socket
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

class LocalFileHandler(BaseHTTPRequestHandler):
    directory = None

    def do_GET(self):
        self._serve_file(True)

    def do_HEAD(self):
        self._serve_file(False)

    def _serve_file(self, send_body):
        try:
            rel = unquote(urlsplit(self.path).path).lstrip("/") or "ui/index.html"
            base = Path(self.directory).resolve()
            target = (base / rel).resolve()
            if target != base and base not in target.parents:
                self.send_error(403)
                return
            if target.is_dir():
                target = target / "index.html"
            if not target.is_file():
                self.send_error(404)
                return
            payload = target.read_bytes()
            content_type = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
            if content_type.startswith("text/") or content_type in ("application/javascript", "application/json"):
                content_type += "; charset=utf-8"
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if send_body:
                self.wfile.write(payload)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception:
            self.send_error(500)

    def log_message(self, format, *args):
        pass

def resource_root() -> Path:
    return Path(sys._MEIPASS) if getattr(sys, "frozen", False) else Path(__file__).resolve().parent

class Companion(QMainWindow):
    def __init__(self, server: ThreadingHTTPServer):
        super().__init__()
        self.server = server
        self.settings_store = QSettings("NTECompanion", "Desktop")
        self.setWindowTitle("异环全能助手")
        # 明确使用标准 Windows 窗口装饰：标题栏、最小化、最大化、关闭和可拖动边框。
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.WindowMinimizeButtonHint
            | Qt.WindowType.WindowMaximizeButtonHint
            | Qt.WindowType.WindowCloseButtonHint
        )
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
        flags = self.windowFlags()
        if enabled:
            flags |= Qt.WindowType.WindowStaysOnTopHint
        else:
            flags &= ~Qt.WindowType.WindowStaysOnTopHint
        # 修改置顶属性时保留标准窗口边框及系统控制按钮。
        self.setWindowFlags(flags)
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

    # 使用自定义静态文件处理器，避免打包环境中的处理器异常断开连接。
    LocalFileHandler.directory = str(root)
    server = ThreadingHTTPServer(("127.0.0.1", 0), LocalFileHandler)
    server.daemon_threads = True
    server_thread = Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    # 只检查本机 TCP 监听，不经系统代理发起 HTTP 自检请求。
    last_error = None
    for _ in range(30):
        try:
            with socket.create_connection(("127.0.0.1", server.server_port), timeout=1):
                last_error = None
                break
        except OSError as exc:
            last_error = exc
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
