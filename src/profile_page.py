"""profile_page.py – Profile / Security dialog (COMVEX Generate)
Allows changing username AND password.
Authentication data is persisted to auth.json (separate from Database.xlsx).
"""

import logging
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFrame, QWidget, QTabWidget
)
from PyQt6.QtCore import Qt

from src.auth_manager import AuthManager
from src.widgets import show_success, show_error, show_warning, Divider

logger = logging.getLogger(__name__)

C_BG     = "#F8FAFC"
C_CARD   = "#FFFFFF"
C_BORDER = "#E2E8F0"
C_TEXT   = "#0F172A"
C_MUTED  = "#64748B"
C_BLUE   = "#2563EB"
C_INPUT  = "#F8FAFC"

_INP_STYLE = f"""
    QLineEdit {{
        background:{C_INPUT}; border:1.5px solid {C_BORDER};
        border-radius:8px; padding:0 12px; color:{C_TEXT}; font-size:10pt;
        min-height:40px;
    }}
    QLineEdit:focus {{ border-color:{C_BLUE}; background:#EFF6FF; }}
"""
_BTN_SAVE = f"""
    QPushButton {{
        background:{C_BLUE}; color:white; border:none;
        border-radius:8px; font-weight:700; padding:0 22px;
        min-height:40px;
    }}
    QPushButton:hover {{ background:#1D4ED8; }}
    QPushButton:pressed {{ background:#1E40AF; }}
"""
_BTN_CANCEL = """
    QPushButton {
        background: #F1F5F9; color: #475569;
        border: 1.5px solid #E2E8F0; border-radius: 8px;
        font-weight: 500; padding: 0 20px; min-height:40px;
    }
    QPushButton:hover { background: #E2E8F0; }
"""


def _lbl(text: str, muted=True) -> QLabel:
    l = QLabel(text)
    color = C_MUTED if muted else C_TEXT
    l.setStyleSheet(f"color:{color}; font-size:9pt; font-weight:600; background:transparent;")
    return l


def _inp(placeholder: str, password=False) -> QLineEdit:
    i = QLineEdit()
    i.setPlaceholderText(placeholder)
    if password:
        i.setEchoMode(QLineEdit.EchoMode.Password)
    i.setStyleSheet(_INP_STYLE)
    return i


class ProfilePage(QDialog):
    def __init__(self, auth: AuthManager, username: str, parent=None):
        super().__init__(parent)
        self.auth = auth
        self.username = username
        self.new_username = username   # updated if user changes it
        self.setWindowTitle("Profile & Security — COMVEX Generate")
        self.setMinimumWidth(500)
        self.setStyleSheet(
            f"QDialog {{ background: {C_BG}; }} * {{ font-family: 'Segoe UI', Arial; }}"
        )
        self._build_ui()

    def _build_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32, 28, 32, 28)
        lay.setSpacing(20)

        # Header
        title = QLabel("⚙️  Profile & Security")
        title.setStyleSheet(
            f"color:{C_TEXT}; font-size:16pt; font-weight:800; background:transparent;"
        )
        lay.addWidget(title)

        self.sub_lbl = QLabel(f"Logged in as:  {self.username}")
        self.sub_lbl.setStyleSheet(
            f"color:{C_MUTED}; font-size:10pt; background:transparent;"
        )
        lay.addWidget(self.sub_lbl)
        lay.addWidget(Divider())

        # Tabs
        tabs = QTabWidget()
        tabs.setStyleSheet(f"""
            QTabWidget::pane {{
                border: 1.5px solid {C_BORDER}; border-radius: 10px;
                background: {C_CARD}; padding: 4px;
            }}
            QTabBar::tab {{
                background: {C_BG}; color: {C_MUTED};
                border: 1.5px solid {C_BORDER};
                border-bottom: none;
                border-top-left-radius: 8px; border-top-right-radius: 8px;
                padding: 8px 20px; font-size: 9pt; font-weight: 600; margin-right: 4px;
            }}
            QTabBar::tab:selected {{ background: {C_CARD}; color: {C_BLUE}; border-bottom: 2px solid {C_BLUE}; }}
            QTabBar::tab:hover {{ background: #EFF6FF; color: {C_BLUE}; }}
        """)
        tabs.addTab(self._build_username_tab(), "👤  Change Username")
        tabs.addTab(self._build_password_tab(), "🔒  Change Password")
        lay.addWidget(tabs)

    # ── Username tab ─────────────────────────────────────────────
    def _build_username_tab(self) -> QWidget:
        w = QWidget()
        w.setStyleSheet("background: transparent;")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(12)

        info = QLabel(
            "ℹ️  Enter your new username. You will need to use it on next login."
        )
        info.setWordWrap(True)
        info.setStyleSheet(
            "color:#1D4ED8; background:#EFF6FF; border:1px solid #BFDBFE; "
            "border-radius:8px; padding:10px 14px; font-size:9pt;"
        )
        lay.addWidget(info)

        lay.addWidget(_lbl("Current Username"))
        self.inp_cur_user = _inp("Your current username")
        lay.addWidget(self.inp_cur_user)

        lay.addWidget(_lbl("New Username"))
        self.inp_new_user = _inp("Choose a new username")
        lay.addWidget(self.inp_new_user)

        btn = QPushButton("Update Username")
        btn.setStyleSheet(_BTN_SAVE)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(self._save_username)
        lay.addWidget(btn)
        lay.addStretch()
        return w

    # ── Password tab ─────────────────────────────────────────────
    def _build_password_tab(self) -> QWidget:
        w = QWidget()
        w.setStyleSheet("background: transparent;")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(12)

        req = QLabel(
            "🔐  Password requirements: min 8 characters, 1 uppercase, "
            "1 lowercase, 1 number, 1 special character."
        )
        req.setWordWrap(True)
        req.setStyleSheet(
            "color:#1D4ED8; background:#EFF6FF; border:1px solid #BFDBFE; "
            "border-radius:8px; padding:10px 14px; font-size:9pt;"
        )
        lay.addWidget(req)

        lay.addWidget(_lbl("Current Password"))
        self.inp_old = _inp("Enter current password", password=True)
        lay.addWidget(self.inp_old)

        lay.addWidget(_lbl("New Password"))
        self.inp_new = _inp("Enter new password", password=True)
        lay.addWidget(self.inp_new)

        lay.addWidget(_lbl("Confirm New Password"))
        self.inp_confirm = _inp("Re-enter new password", password=True)
        lay.addWidget(self.inp_confirm)

        btn = QPushButton("Update Password")
        btn.setStyleSheet(_BTN_SAVE)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(self._save_password)
        lay.addWidget(btn)
        lay.addStretch()
        return w

    # ── Save handlers ────────────────────────────────────────────
    def _save_username(self):
        cur  = self.inp_cur_user.text().strip()
        new  = self.inp_new_user.text().strip()

        if not cur or not new:
            return show_warning(self, "Please fill in both fields.")
        if cur.lower() != self.username.lower():
            return show_error(self, f"The current username '{cur}' does not match your session.")
        if new.lower() == self.username.lower():
            return show_warning(self, "New username is the same as current username.")

        ok, msg = self.auth.change_username(self.username, new)
        if ok:
            self.new_username = new.lower()
            self.username     = self.new_username
            self.sub_lbl.setText(f"Logged in as:  {self.username}")
            self.inp_cur_user.clear()
            self.inp_new_user.clear()
            show_success(self, f"✅ Username changed to '{self.new_username}'.\n\nAuth data saved to auth.json.")
        else:
            show_error(self, msg)

    def _save_password(self):
        old     = self.inp_old.text()
        new     = self.inp_new.text()
        confirm = self.inp_confirm.text()

        if not old or not new or not confirm:
            return show_warning(self, "Please fill in all fields.")
        if new != confirm:
            return show_error(self, "New passwords do not match.")

        ok, msg = self.auth.change_password(self.username, old, new)
        if ok:
            self.inp_old.clear()
            self.inp_new.clear()
            self.inp_confirm.clear()
            show_success(self, "✅ Password changed successfully.\n\nAuth data saved to auth.json.")
        else:
            show_error(self, msg)
