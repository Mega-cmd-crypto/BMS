"""
styles.py – Premium Light Theme for BMS v3
Colors:
  Primary:    #2563EB
  CTA:        #F97316
  Background: #F8FAFC
  Cards:      #FFFFFF
  Text:       #0F172A
  Success:    #10B981
  Error:      #EF4444
  Muted:      #64748B
  Border:     #E2E8F0
"""

MAIN_STYLESHEET = """
/* ── Global reset ── */
* {
    font-family: "Inter", "Segoe UI", "Arial", sans-serif;
    font-size: 10pt;
    color: #0F172A;
}

QMainWindow, QDialog {
    background-color: #F8FAFC;
}

QWidget {
    background-color: transparent;
}

/* Force combo popup list to always be white with dark text */
QListView {
    background: #FFFFFF;
    color: #0F172A;
    border: 1.5px solid #E2E8F0;
    border-radius: 8px;
    outline: none;
}
QListView::item {
    background: #FFFFFF;
    color: #0F172A;
    padding: 7px 12px;
    min-height: 28px;
}
QListView::item:hover,
QListView::item:selected {
    background: #EFF6FF;
    color: #2563EB;
}

/* ── Scrollbars ── */
QScrollArea { background: transparent; border: none; }
QScrollBar:vertical {
    background: #E2E8F0; width: 7px; border-radius: 4px; margin: 0;
}
QScrollBar::handle:vertical {
    background: #CBD5E1; border-radius: 4px; min-height: 28px;
}
QScrollBar::handle:vertical:hover { background: #2563EB; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal {
    background: #E2E8F0; height: 7px; border-radius: 4px;
}
QScrollBar::handle:horizontal {
    background: #CBD5E1; border-radius: 4px;
}

/* ── Sidebar ── */
QWidget#Sidebar {
    background-color: #0F172A;
    border-right: 1px solid #1E293B;
}

QPushButton#SidebarBtn {
    background: transparent;
    border: none;
    color: #94A3B8;
    text-align: left;
    padding: 11px 18px;
    font-size: 10pt;
    font-weight: 500;
    font-family: "Inter", "Segoe UI", sans-serif;
    border-radius: 8px;
    margin: 2px 10px;
}
QPushButton#SidebarBtn:hover {
    background: #1E293B;
    color: #F1F5F9;
}
QPushButton#SidebarBtn[active="true"] {
    background: #1E3A5F;
    color: #60A5FA;
    font-weight: 700;
    border-left: 3px solid #2563EB;
    padding-left: 15px;
}

/* ── Cards / Frames ── */
QFrame#Card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
}

/* ── Inputs ── */
QLineEdit, QComboBox {
    background: #F8FAFC;
    border: 1.5px solid #E2E8F0;
    border-radius: 8px;
    padding: 8px 12px;
    color: #0F172A;
    font-family: "Inter", "Segoe UI", sans-serif;
    font-weight: 400;
    selection-background-color: #2563EB;
    min-height: 34px;
}
QLineEdit:focus, QComboBox:focus {
    border: 1.5px solid #2563EB;
    background: #EFF6FF;
}
QLineEdit::placeholder { color: #94A3B8; }
QComboBox::drop-down { border: none; width: 30px; }
QComboBox::down-arrow {
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #64748B;
    width: 0; height: 0;
    margin-right: 10px;
}
QComboBox QAbstractItemView {
    background: #FFFFFF;
    border: 1.5px solid #E2E8F0;
    border-radius: 8px;
    selection-background-color: #EFF6FF;
    selection-color: #2563EB;
    color: #0F172A;
    padding: 4px;
    outline: none;
}
QComboBox QAbstractItemView::item {
    background: #FFFFFF;
    color: #0F172A;
    padding: 8px 12px;
    min-height: 30px;
}
QComboBox QAbstractItemView::item:hover {
    background: #EFF6FF;
    color: #2563EB;
}
QComboBox QAbstractItemView::item:selected {
    background: #EFF6FF;
    color: #2563EB;
}

/* ── Buttons ── */
QPushButton {
    background: #F1F5F9;
    border: 1.5px solid #E2E8F0;
    border-radius: 8px;
    padding: 8px 18px;
    color: #0F172A;
    font-family: "Inter", "Segoe UI", sans-serif;
    font-weight: 500;
    min-height: 36px;
}
QPushButton:hover { background: #E2E8F0; border-color: #CBD5E1; }
QPushButton:pressed { background: #CBD5E1; }
QPushButton:disabled { color: #94A3B8; background: #F8FAFC; border-color: #E2E8F0; }

QPushButton#BtnPrimary {
    background: #2563EB;
    border: none;
    color: #FFFFFF;
    font-weight: 700;
    border-radius: 8px;
}
QPushButton#BtnPrimary:hover { background: #1D4ED8; }
QPushButton#BtnPrimary:pressed { background: #1E40AF; }

QPushButton#BtnCTA {
    background: #F97316;
    border: none;
    color: #FFFFFF;
    font-weight: 700;
    border-radius: 8px;
}
QPushButton#BtnCTA:hover { background: #EA6C10; }
QPushButton#BtnCTA:pressed { background: #C2590D; }

QPushButton#BtnSuccess {
    background: #10B981;
    border: none;
    color: #FFFFFF;
    font-weight: 700;
    border-radius: 8px;
}
QPushButton#BtnSuccess:hover { background: #059669; }

QPushButton#BtnDanger {
    background: #EF4444;
    border: none;
    color: #FFFFFF;
    font-weight: 700;
    border-radius: 8px;
}
QPushButton#BtnDanger:hover { background: #DC2626; }

QPushButton#BtnWarning {
    background: #F59E0B;
    border: none;
    color: #FFFFFF;
    font-weight: 700;
    border-radius: 8px;
}
QPushButton#BtnWarning:hover { background: #D97706; }

QPushButton#BtnSecondary {
    background: #FFFFFF;
    border: 1.5px solid #E2E8F0;
    color: #475569;
    font-weight: 500;
}
QPushButton#BtnSecondary:hover { background: #F1F5F9; border-color: #CBD5E1; }

/* ── Tables ── */
QTableWidget {
    background: #FFFFFF;
    border: 1.5px solid #E2E8F0;
    border-radius: 10px;
    gridline-color: #F1F5F9;
    color: #0F172A;
    font-family: "IBM Plex Sans", "Inter", "Segoe UI", sans-serif;
    selection-background-color: #EFF6FF;
    alternate-background-color: #F8FAFC;
}
QTableWidget::item {
    padding: 10px 12px;
    border-bottom: 1px solid #F1F5F9;
    color: #0F172A;
}
QTableWidget::item:selected {
    background: #EFF6FF;
    color: #2563EB;
}
QHeaderView::section {
    background: #F8FAFC;
    color: #64748B;
    font-family: "IBM Plex Sans", "Inter", "Segoe UI", sans-serif;
    font-weight: 700;
    font-size: 9pt;
    padding: 10px 12px;
    border: none;
    border-bottom: 2px solid #2563EB;
    border-right: 1px solid #E2E8F0;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
QHeaderView::section:last { border-right: none; }
QTableCornerButton::section { background: #F8FAFC; border: none; }

/* ── Labels ── */
QLabel#PageTitle {
    color: #0F172A;
    font-family: "Inter", "Segoe UI", sans-serif;
    font-size: 20pt;
    font-weight: 600;
}
QLabel#PageSubtitle {
    color: #64748B;
    font-size: 10pt;
}
QLabel#SectionTitle {
    color: #64748B;
    font-size: 8pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
}
QLabel#BarcodeDisplay {
    color: #2563EB;
    font-size: 20pt;
    font-weight: 800;
    font-family: "JetBrains Mono", "Courier New", monospace;
    letter-spacing: 3px;
}
QLabel#SQDisplay {
    color: #10B981;
    font-size: 12pt;
    font-weight: 700;
    font-family: "JetBrains Mono", "Courier New", monospace;
}

/* ── GroupBox ── */
QGroupBox {
    border: 1.5px solid #E2E8F0;
    border-radius: 10px;
    margin-top: 16px;
    padding: 14px;
    font-weight: 700;
    color: #64748B;
    font-size: 9pt;
    background: #FFFFFF;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 8px;
    color: #64748B;
    background: #FFFFFF;
    left: 14px;
}

/* ── Status bar ── */
QStatusBar {
    background: #FFFFFF;
    color: #64748B;
    font-size: 8pt;
    border-top: 1px solid #E2E8F0;
}

/* ── Message boxes ── */
QMessageBox {
    background: #FFFFFF;
}
QMessageBox QLabel { color: #0F172A; }

/* ── Dialog ── */
QDialog {
    background: #F8FAFC;
}

/* ── Tooltip ── */
QToolTip {
    background: #0F172A;
    color: #F1F5F9;
    border: none;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 9pt;
}
"""
