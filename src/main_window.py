"""main_window.py – Main window shell (COMVEX Generate)"""

import logging
from pathlib import Path
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QStackedWidget, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QFont

from src.database_manager import DatabaseManager
from src.auth_manager import AuthManager
from src.home_tab import HomeTab
from src.management_tabs import FactoryTab, CategoryTab, ColorTab, SizeTab
from src.profile_page import ProfilePage

logger = logging.getLogger(__name__)

C_SIDE        = "#0B1929"
C_SIDE2       = "#112240"
C_BORDER_SIDE = "#1E3A5F"
C_MUTED       = "#94A3B8"
C_DIM         = "#5A7A99"
C_BLUE        = "#2563EB"
C_ACCENT      = "#1D6FA4"
C_TEXT_S      = "#E2E8F0"
C_BG          = "#F8FAFC"

LOGO_PATH = Path(__file__).parent.parent / "assets" / "icons" / "comvex_logo.png"


class _NavBtn(QPushButton):
    def __init__(self, icon: str, label: str, parent=None):
        super().__init__(parent)
        self.setText(f"  {icon}   {label}")
        self.setObjectName("SidebarBtn")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(46)

    def set_active(self, active: bool):
        self.setProperty("active", "true" if active else "false")
        self.style().unpolish(self)
        self.style().polish(self)


class MainWindow(QMainWindow):
    def __init__(self, db: DatabaseManager, auth: AuthManager,
                 username: str, backup_dir: str, parent=None):
        super().__init__(parent)
        self.db = db
        self.auth = auth
        self.username = username
        self.backup_dir = backup_dir
        self._nav_btns: list[_NavBtn] = []
        self._setup_window()
        self._build_ui()

    def _setup_window(self):
        self.setWindowTitle("COMVEX Generate")
        self.setMinimumSize(1200, 740)
        # Open maximized
        self.showMaximized()

    def _build_ui(self):
        central = QWidget()
        central.setObjectName("centralWidget")
        central.setStyleSheet(f"QWidget#centralWidget {{ background: {C_BG}; }}")
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Sidebar ──────────────────────────────────────────────
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet(
            f"QWidget#Sidebar {{ "
            f"background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            f"stop:0 {C_SIDE},stop:1 {C_SIDE2}); "
            f"border-right:1px solid {C_BORDER_SIDE}; }}"
        )
        sb_lay = QVBoxLayout(sidebar)
        sb_lay.setContentsMargins(0, 0, 0, 0)
        sb_lay.setSpacing(0)

        # ── Logo area ────────────────────────────────────────────
        logo_wrap = QWidget()
        logo_wrap.setFixedHeight(100)
        logo_wrap.setStyleSheet(
            f"background: {C_SIDE}; border-bottom:1px solid {C_BORDER_SIDE};"
        )
        ll = QVBoxLayout(logo_wrap)
        ll.setContentsMargins(16, 10, 16, 10)
        ll.setSpacing(0)

        logo_lbl = QLabel()
        logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if LOGO_PATH.exists():
            pix = QPixmap(str(LOGO_PATH))
            # Square app icon — scale to 72x72 in sidebar
            pix = pix.scaled(72, 72, Qt.AspectRatioMode.KeepAspectRatio,
                             Qt.TransformationMode.SmoothTransformation)
            logo_lbl.setPixmap(pix)
        else:
            logo_lbl.setText("COMVEX")
            logo_lbl.setStyleSheet(
                "color:white; font-size:16pt; font-weight:900; background:transparent;"
            )
        ll.addWidget(logo_lbl)
        sb_lay.addWidget(logo_wrap)

        # Nav label
        nav_lbl = QLabel("MENU")
        nav_lbl.setStyleSheet(
            f"color:{C_DIM}; font-size:8pt; font-weight:500; "
            f"font-family:'Inter','Segoe UI',sans-serif; "
            f"background:transparent; padding:18px 20px 6px 20px; letter-spacing:1px;"
        )
        sb_lay.addWidget(nav_lbl)

        # Nav buttons
        pages = [
            ("📊", "Overall"),
            ("🏭", "Factories"),
            ("📦", "Categories"),
            ("🎨", "Colors"),
            ("📐", "Sizes"),
        ]
        for i, (icon, label) in enumerate(pages):
            btn = _NavBtn(icon, label)
            btn.clicked.connect(lambda checked, idx=i: self._navigate(idx))
            self._nav_btns.append(btn)
            sb_lay.addWidget(btn)

        sb_lay.addStretch()

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"background:{C_BORDER_SIDE}; max-height:1px;")
        sb_lay.addWidget(sep)

        user_info = QLabel(f"👤  {self.username}")
        user_info.setStyleSheet(
            f"color:{C_MUTED}; font-size:9pt; padding:12px 20px 4px 20px; background:transparent;"
        )
        sb_lay.addWidget(user_info)

        btn_profile = _NavBtn("⚙", "Profile & Security")
        btn_profile.clicked.connect(self._open_profile)
        sb_lay.addWidget(btn_profile)

        btn_logout = QPushButton("  ⏻   Logout")
        btn_logout.setObjectName("SidebarBtn")
        btn_logout.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_logout.setMinimumHeight(46)
        btn_logout.setStyleSheet(
            "QPushButton#SidebarBtn { color: #F87171; background: transparent; border: none; "
            "text-align: left; padding: 11px 18px; font-size: 10pt; border-radius: 8px; margin: 2px 10px; }"
            "QPushButton#SidebarBtn:hover { background: #2D1515; color: #FCA5A5; }"
        )
        btn_logout.clicked.connect(self._logout)
        sb_lay.addWidget(btn_logout)

        bottom_pad = QWidget()
        bottom_pad.setFixedHeight(14)
        sb_lay.addWidget(bottom_pad)

        root.addWidget(sidebar)

        # ── Page stack ───────────────────────────────────────────
        self.stack = QStackedWidget()
        self.stack.setStyleSheet(f"background:{C_BG};")

        self.tab_home     = HomeTab(self.db)
        self.tab_factory  = FactoryTab(self.db)
        self.tab_category = CategoryTab(self.db)
        self.tab_color    = ColorTab(self.db)
        self.tab_size     = SizeTab(self.db)

        for tab in [self.tab_home, self.tab_factory, self.tab_category,
                    self.tab_color, self.tab_size]:
            self.stack.addWidget(tab)

        root.addWidget(self.stack, 1)

        self.statusBar().setStyleSheet(
            "QStatusBar { background:#FFFFFF; color:#64748B; "
            "font-size:8pt; border-top:1px solid #E2E8F0; }"
        )
        self.statusBar().showMessage(
            f"✅  COMVEX Generate  |  Logged in as: {self.username}   |   Database ready"
        )
        self._navigate(0)

    def _navigate(self, idx: int):
        self.stack.setCurrentIndex(idx)
        for i, btn in enumerate(self._nav_btns):
            btn.set_active(i == idx)
        if idx == 0:
            self.tab_home.refresh()

    def _open_profile(self):
        dlg = ProfilePage(self.auth, self.username, self)
        if dlg.exec():
            # Username may have changed
            new_user = dlg.new_username
            if new_user and new_user != self.username:
                self.username = new_user
                self.statusBar().showMessage(
                    f"✅  COMVEX Generate  |  Logged in as: {self.username}   |   Database ready"
                )

    def _logout(self):
        reply = QMessageBox.question(
            self, "Logout", "Are you sure you want to logout?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.close()
            from src.login_window import LoginWindow
            login = LoginWindow(self.auth)
            if login.exec() == LoginWindow.DialogCode.Accepted:
                win = MainWindow(self.db, self.auth, login.logged_in_user, self.backup_dir)
                win.show()
