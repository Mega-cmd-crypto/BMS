"""login_window.py – Login dialog (COMVEX Generate)"""

import logging
from pathlib import Path
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QCheckBox, QFrame, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, QSettings
from PyQt6.QtGui import QColor, QPixmap

from src.auth_manager import AuthManager

logger = logging.getLogger(__name__)

C_BG      = "#F8FAFC"
C_CARD    = "#FFFFFF"
C_BORDER  = "#E2E8F0"
C_SIDE    = "#0B1929"
C_TEXT    = "#0F172A"
C_MUTED   = "#64748B"
C_HINT    = "#94A3B8"
C_BLUE    = "#2563EB"
C_BLUE_DK = "#1D4ED8"
C_ERROR   = "#EF4444"
C_INPUT   = "#F8FAFC"

LOGO_PATH = Path(__file__).parent.parent / "assets" / "icons" / "comvex_logo.png"


class LoginWindow(QDialog):
    def __init__(self, auth: AuthManager, parent=None):
        super().__init__(parent)
        self.auth = auth
        self.logged_in_user = ""
        self.settings = QSettings("COMVEX", "COMVEXGenerate")
        self._setup_ui()
        self._load_remembered()

    def _setup_ui(self):
        self.setWindowTitle("COMVEX Generate — Login")
        self.setMinimumSize(980, 640)
        self.resize(1100, 700)
        self.setStyleSheet(
            f"QDialog {{ background: {C_BG}; }} * {{ font-family: 'Inter', 'Segoe UI', Arial; }}"
        )
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._brand_panel(), 1)
        root.addWidget(self._form_panel(), 1)

    def _brand_panel(self) -> QWidget:
        p = QWidget()
        p.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 {C_SIDE}, stop:0.6 #0F2744, stop:1 #0B1929);
                border-right: 1px solid #1E3A5F;
            }}
        """)
        lay = QVBoxLayout(p)
        lay.setContentsMargins(52, 52, 52, 52)
        lay.setSpacing(0)
        lay.addStretch(2)

        # COMVEX Logo
        logo_lbl = QLabel()
        logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if LOGO_PATH.exists():
            pix = QPixmap(str(LOGO_PATH))
            # Square app icon — display at 140x140 in login panel
            pix = pix.scaled(140, 140, Qt.AspectRatioMode.KeepAspectRatio,
                             Qt.TransformationMode.SmoothTransformation)
            logo_lbl.setPixmap(pix)
        else:
            logo_lbl.setText("COMVEX")
            logo_lbl.setStyleSheet(
                "color:white; font-size:28pt; font-weight:900; background:transparent;"
            )
        lay.addWidget(logo_lbl, 0, Qt.AlignmentFlag.AlignCenter)
        lay.addSpacing(20)

        sub_title = QLabel("Generate")
        sub_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub_title.setStyleSheet(
            "color:#64A8E0; font-size:16pt; font-weight:300; "
            "background:transparent; border:none; letter-spacing:6px;"
        )
        lay.addWidget(sub_title)
        lay.addSpacing(6)

        tagline = QLabel("SHOPPING BEYOND BOUNDARIES")
        tagline.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tagline.setStyleSheet(
            "color:#2A4D6E; font-size:8pt; font-weight:600; "
            "background:transparent; border:none; letter-spacing:3px;"
        )
        lay.addWidget(tagline)
        lay.addStretch(2)

        for feat in [
            "🏭  Multi-factory barcode generation",
            "🔍  Smart product search by Barcode & SQ",
            "📊  Excel database storage",
            "🔒  Secure user authentication",
        ]:
            fl = QLabel(feat)
            fl.setStyleSheet(
                "color:#5A7A99; font-size:9pt; background:transparent; border:none;"
            )
            lay.addWidget(fl)
            lay.addSpacing(5)

        lay.addStretch(1)
        ver = QLabel("COMVEX Generate  v3.0")
        ver.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ver.setStyleSheet("color:#2A4D6E; font-size:8pt; background:transparent; border:none;")
        lay.addWidget(ver)
        return p

    def _form_panel(self) -> QWidget:
        outer = QWidget()
        outer.setStyleSheet(f"background:{C_BG};")
        ol = QVBoxLayout(outer)
        ol.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setFixedWidth(420)
        card.setStyleSheet(
            f"QFrame {{ background:{C_CARD}; border:1px solid {C_BORDER}; border-radius:18px; }}"
        )
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(48); shadow.setColor(QColor(0, 0, 0, 40)); shadow.setOffset(0, 10)
        card.setGraphicsEffect(shadow)

        fl = QVBoxLayout(card)
        fl.setContentsMargins(40, 40, 40, 40)
        fl.setSpacing(0)

        welcome = QLabel("Welcome back 👋")
        welcome.setStyleSheet(f"color:{C_TEXT}; font-size:18pt; font-weight:600; font-family:'Inter','Segoe UI',sans-serif; background:transparent;")
        fl.addWidget(welcome)
        fl.addSpacing(5)

        sign_in = QLabel("Sign in to COMVEX Generate")
        sign_in.setStyleSheet(f"color:{C_MUTED}; font-size:10pt; background:transparent;")
        fl.addWidget(sign_in)
        fl.addSpacing(30)

        fl.addWidget(self._flabel("Username"))
        fl.addSpacing(7)
        self.inp_user = QLineEdit()
        self.inp_user.setPlaceholderText("Enter username")
        self.inp_user.setFixedHeight(44)
        self._style_inp(self.inp_user)
        fl.addWidget(self.inp_user)
        fl.addSpacing(18)

        fl.addWidget(self._flabel("Password"))
        fl.addSpacing(7)
        pw_row = QHBoxLayout(); pw_row.setContentsMargins(0,0,0,0); pw_row.setSpacing(0)
        self.inp_pw = QLineEdit()
        self.inp_pw.setPlaceholderText("Enter password")
        self.inp_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.inp_pw.setFixedHeight(44)
        self._style_inp(self.inp_pw)
        self.inp_pw.setStyleSheet(
            self.inp_pw.styleSheet() +
            "border-top-right-radius:0; border-bottom-right-radius:0; border-right:none;"
        )
        pw_row.addWidget(self.inp_pw, 1)
        self.btn_eye = QPushButton("👁")
        self.btn_eye.setFixedSize(44, 44)
        self.btn_eye.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_eye.setStyleSheet(f"""
            QPushButton {{
                background:{C_INPUT}; color:{C_MUTED};
                border:1.5px solid {C_BORDER}; border-left:none;
                border-top-right-radius:9px; border-bottom-right-radius:9px;
                font-size:14pt; padding:0;
            }}
            QPushButton:hover {{ background:#EFF6FF; color:{C_BLUE}; }}
        """)
        self.btn_eye.clicked.connect(self._toggle_pw)
        pw_row.addWidget(self.btn_eye)
        fl.addLayout(pw_row)
        fl.addSpacing(14)

        self.chk_rem = QCheckBox("Remember me")
        self.chk_rem.setStyleSheet(f"color:{C_MUTED}; background:transparent; font-size:9pt;")
        fl.addWidget(self.chk_rem)
        fl.addSpacing(18)

        self.lbl_err = QLabel("")
        self.lbl_err.setStyleSheet(f"""
            QLabel {{
                color:{C_ERROR}; background:#FEF2F2;
                border:1px solid #FECACA; border-radius:8px;
                padding:10px 14px; font-size:9pt;
            }}
        """)
        self.lbl_err.setWordWrap(True)
        self.lbl_err.hide()
        fl.addWidget(self.lbl_err)
        fl.addSpacing(6)

        self.btn_login = QPushButton("Sign In →")
        self.btn_login.setFixedHeight(46)
        self.btn_login.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_login.setStyleSheet(f"""
            QPushButton {{
                background:{C_BLUE}; color:white; border:none;
                border-radius:10px; font-size:11pt; font-weight:500;
                font-family:'Inter','Segoe UI',sans-serif;
            }}
            QPushButton:hover {{ background:{C_BLUE_DK}; }}
            QPushButton:pressed {{ background:#1E40AF; }}
            QPushButton:disabled {{ background:#BFDBFE; color:white; }}
        """)
        self.btn_login.clicked.connect(self._do_login)
        fl.addWidget(self.btn_login)
        fl.addSpacing(18)

        hint = QLabel("Default credentials:  admin / P@ssw0rd")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setStyleSheet(f"color:{C_HINT}; font-size:8pt; background:transparent;")
        fl.addWidget(hint)

        ol.addWidget(card)
        self.inp_pw.returnPressed.connect(self._do_login)
        self.inp_user.returnPressed.connect(lambda: self.inp_pw.setFocus())
        return outer

    def _flabel(self, text: str) -> QLabel:
        l = QLabel(text)
        l.setStyleSheet(f"color:{C_TEXT}; font-size:9pt; font-weight:600; background:transparent;")
        return l

    def _style_inp(self, w: QLineEdit):
        w.setStyleSheet(f"""
            QLineEdit {{
                background:{C_INPUT}; border:1.5px solid {C_BORDER};
                border-radius:9px; padding:0 14px;
                color:{C_TEXT}; font-size:10pt;
                font-family:'Inter','Segoe UI',sans-serif; font-weight:400;
            }}
            QLineEdit:focus {{ border-color:{C_BLUE}; background:#EFF6FF; }}
        """)

    def _toggle_pw(self):
        if self.inp_pw.echoMode() == QLineEdit.EchoMode.Password:
            self.inp_pw.setEchoMode(QLineEdit.EchoMode.Normal)
            self.btn_eye.setText("🙈")
        else:
            self.inp_pw.setEchoMode(QLineEdit.EchoMode.Password)
            self.btn_eye.setText("👁")

    def _do_login(self):
        u  = self.inp_user.text().strip()
        pw = self.inp_pw.text()
        if not u or not pw:
            self.lbl_err.setText("⚠  Please enter both username and password.")
            self.lbl_err.show(); return
        self.btn_login.setEnabled(False)
        self.btn_login.setText("Signing in…")
        ok, msg = self.auth.login(u, pw)
        self.btn_login.setEnabled(True)
        self.btn_login.setText("Sign In →")
        if ok:
            if self.chk_rem.isChecked():
                self.settings.setValue("remembered_user", u)
            else:
                self.settings.remove("remembered_user")
            self.logged_in_user = u
            self.lbl_err.hide()
            self.accept()
        else:
            self.lbl_err.setText(f"⚠  {msg}")
            self.lbl_err.show()
            self.inp_pw.clear(); self.inp_pw.setFocus()

    def _load_remembered(self):
        r = self.settings.value("remembered_user", "")
        if r:
            self.inp_user.setText(r)
            self.chk_rem.setChecked(True)
            self.inp_pw.setFocus()
        else:
            self.inp_user.setFocus()
