from __future__ import annotations

import sys
from functools import partial

from PySide6.QtWidgets import QApplication, QSystemTrayIcon, QMenu, QAction
from PySide6.QtGui import QIcon

from gmail_client import GmailClient
from ui import MiniInboxWindow

APP_NAME = "Mini Inbox (Python)"

def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)

    # Gmail client (make sure client_secret.json is present)
    gmail = GmailClient()

    def fetch():
        # list unread first; change query if you prefer all inbox
        return gmail.list_messages(max_results=12, query="in:inbox")

    win = MiniInboxWindow(fetch)

    # System tray
    tray = QSystemTrayIcon(QIcon())
    tray.setToolTip(APP_NAME)

    menu = QMenu()
    act_show = QAction("Show / Hide")
    act_quit = QAction("Quit")

    def toggle():
        if win.isVisible():
            win.hide()
        else:
            win.show()

    act_show.triggered.connect(toggle)
    act_quit.triggered.connect(app.quit)

    menu.addAction(act_show)
    menu.addSeparator()
    menu.addAction(act_quit)
    tray.setContextMenu(menu)
    tray.show()

    # Show on start
    win.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
