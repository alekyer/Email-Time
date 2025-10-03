from __future__ import annotations

from PySide6.QtCore import Qt, QTimer, QUrl, QSize
from PySide6.QtGui import QAction, QDesktopServices, QIcon
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QScrollArea, QFrame, QPushButton,
    QApplication, QSystemTrayIcon, QMenu
)

def anchor_top_right(win: QWidget, margin: int = 12) -> None:
    screen = QApplication.primaryScreen()
    geo = screen.availableGeometry()
    w = win.width()
    h = win.height()
    x = geo.x() + geo.width() - w - margin
    y = geo.y() + margin
    win.move(x, y)

class MessageCard(QFrame):
    def __init__(self, item: dict, parent=None):
        super().__init__(parent)
        self.item = item
        self.setFrameShape(QFrame.StyledPanel)
        self.setObjectName("msgCard")

        layout = QVBoxLayout()
        from_lbl = QLabel(f"<b>{self._escape(item.get('from', '(unknown)'))}</b>")
        subject_lbl = QLabel(self._escape(item.get("subject", "(no subject)")))
        subject_lbl.setObjectName("subject")
        snippet_lbl = QLabel(self._escape(item.get("snippet", "")))
        snippet_lbl.setWordWrap(True)

        open_btn = QPushButton("Open in Gmail")
        open_btn.setCursor(Qt.PointingHandCursor)
        open_btn.clicked.connect(self.open_in_gmail)

        layout.addWidget(from_lbl)
        layout.addWidget(subject_lbl)
        layout.addWidget(snippet_lbl)
        layout.addWidget(open_btn)
        self.setLayout(layout)

    def open_in_gmail(self):
        thread_id = self.item.get("threadId")
        if thread_id:
            url = QUrl(f"https://mail.google.com/mail/u/0/#inbox/{thread_id}")
            QDesktopServices.openUrl(url)

    def _escape(self, s: str) -> str:
        return (
            s.replace("&", "&amp;")
             .replace("<", "&lt;")
             .replace(">", "&gt;")
             .replace('"', "&quot;")
             .replace("'", "&#39;")
        )

class MiniInboxWindow(QWidget):
    def __init__(self, fetch_func, parent=None):
        super().__init__(parent)
        self.fetch_func = fetch_func

        # Window chrome
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint |
            Qt.FramelessWindowHint |
            Qt.Tool  # no taskbar entry
        )
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        self.resize(380, 520)

        self.container = QFrame()
        self.container.setObjectName("container")
        self.container.setFrameShape(QFrame.StyledPanel)

        self.title = QLabel("Mini Inbox")
        self.title.setObjectName("title")

        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.clicked.connect(self.refresh)

        # header layout (simple)
        header = QFrame()
        header.setObjectName("header")
        header_layout = QVBoxLayout()
        header_row = QFrame()
        row_layout = QVBoxLayout()
        row_layout.setSpacing(2)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.addWidget(self.title)
        row_layout.addWidget(self.refresh_btn)
        header_row.setLayout(row_layout)
        header_layout.addWidget(header_row)
        header.setLayout(header_layout)

        # scroll host
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.list_host = QWidget()
        self.list_layout = QVBoxLayout()
        self.list_layout.setContentsMargins(8, 8, 8, 8)
        self.list_layout.setSpacing(8)
        self.list_host.setLayout(self.list_layout)
        self.scroll.setWidget(self.list_host)

        # status
        self.status = QLabel("")
        self.status.setObjectName("status")

        # root layout
        root = QVBoxLayout()
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)
        root.addWidget(header)
        root.addWidget(self.scroll)
        root.addWidget(self.status)
        self.container.setLayout(root)

        outer = QVBoxLayout()
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self.container)
        self.setLayout(outer)

        # Style
        self.setStyleSheet("""
            #container {
                border: 1px solid #d9d9d9;
                border-radius: 12px;
                background: #ffffff;
            }
            #title {
                font-weight: 700;
                font-size: 16px;
            }
            QPushButton {
                padding: 6px 10px;
                border: 1px solid #d0d0d0;
                border-radius: 8px;
                background: #f7f7f7;
            }
            QPushButton:hover {
                background: #efefef;
            }
            #msgCard {
                border: 1px solid #e5e5e5;
                border-radius: 10px;
                padding: 8px;
                background: #fff;
            }
            #subject {
                font-weight: 600;
                margin: 2px 0;
            }
            #status {
                color: #666;
                font-size: 12px;
            }
        """)

        # drag support (click and drag anywhere)
        self._drag_pos = None

        # auto-refresh timer
        self.timer = QTimer(self)
        self.timer.setInterval(90_000)  # 90s
        self.timer.timeout.connect(self.refresh)
        self.timer.start()

        self.refresh()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None and event.buttons() & Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super().mouseReleaseEvent(event)

    def showEvent(self, e):
        super().showEvent(e)
        anchor_top_right(self)

    def set_status(self, text: str) -> None:
        self.status.setText(text)

    def clear_list(self) -> None:
        while self.list_layout.count():
            item = self.list_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

    def refresh(self) -> None:
        self.set_status("Loading…")
        QApplication.processEvents()
        try:
            items = self.fetch_func()
            self.clear_list()
            for it in items:
                self.list_layout.addWidget(MessageCard(it, self))
            self.list_layout.addStretch(1)
            self.set_status(f"Updated")
        except Exception as ex:
            self.set_status("Auth or fetch failed. See console.")
            print("Refresh error:", ex)
