"""Uruchomienie programu:  python -m clash_patcher [sciezka/do/CLASH.EXE]"""
import sys

from PySide6.QtWidgets import QApplication

from clash_patcher import APP_NAME
from clash_patcher.ui.main_window import MainWindow
from clash_patcher.version import __version__


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("--version", "-V"):
        print(f"{APP_NAME} {__version__}")
        return
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(__version__)
    win = MainWindow(sys.argv[1] if len(sys.argv) > 1 else None)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
