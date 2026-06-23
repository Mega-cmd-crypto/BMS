"""
Barcode Management System – main entry point
Data is stored next to the executable (or script) so it is always
persistent whether the app is run from source or as a compiled .exe.
"""

import sys
import os
import logging
from pathlib import Path

# ── Determine the base directory (works for both .py and .exe) ──────────────
if getattr(sys, "frozen", False):
    # Running as compiled exe (PyInstaller)
    BASE_DIR = Path(sys.executable).parent
else:
    # Running from source
    BASE_DIR = Path(__file__).parent

# ── Paths ────────────────────────────────────────────────────────────────────
DATA_DIR    = BASE_DIR / "data"
LOG_DIR     = BASE_DIR / "logs"
BACKUP_DIR  = BASE_DIR / "backups"
DB_PATH     = BASE_DIR / "Database.xlsx"   # always beside the exe / main.py

DATA_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)
BACKUP_DIR.mkdir(exist_ok=True)

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "bms.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)

# ── Qt ───────────────────────────────────────────────────────────────────────
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from src.styles import MAIN_STYLESHEET
from src.database_manager import DatabaseManager
from src.login_window import LoginWindow
from src.main_window import MainWindow
from src.auth_manager import AuthManager


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("COMVEX Generate")
    app.setApplicationVersion("3.0")
    app.setStyleSheet(MAIN_STYLESHEET)

    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # ── Database ──────────────────────────────────────────────────
    db = DatabaseManager(str(DB_PATH))
    db.initialize_database()
    logger.info("Database ready at: %s", DB_PATH)

    # ── Auth ──────────────────────────────────────────────────────
    auth_path = str(BASE_DIR / "data" / "auth.json")
    auth = AuthManager(auth_path)
    auth.initialize()

    # ── Login ─────────────────────────────────────────────────────
    login = LoginWindow(auth)
    if login.exec() != LoginWindow.DialogCode.Accepted:
        sys.exit(0)

    username = login.logged_in_user

    # ── Main window ───────────────────────────────────────────────
    win = MainWindow(db, auth, username, str(BACKUP_DIR))
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
