"""widgets.py – Reusable UI components (v3 light theme)"""

from PyQt6.QtWidgets import (
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QMessageBox, QAbstractItemView, QDialog, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QDialogButtonBox, QPushButton
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class DataTable(QTableWidget):
    def __init__(self, headers: list[str], parent=None):
        super().__init__(parent)
        self.setColumnCount(len(headers))
        self.setHorizontalHeaderLabels(headers)
        self.setAlternatingRowColors(True)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSortingEnabled(True)
        self.verticalHeader().setVisible(False)
        self.horizontalHeader().setStretchLastSection(True)
        self.setShowGrid(False)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)

    def populate(self, rows: list[list]):
        self.setSortingEnabled(False)
        self.setRowCount(0)
        for row_data in rows:
            r = self.rowCount()
            self.insertRow(r)
            self.setRowHeight(r, 44)
            for c, val in enumerate(row_data):
                item = QTableWidgetItem(str(val) if val is not None else "")
                item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                self.setItem(r, c, item)
        self.setSortingEnabled(True)
        self.resizeColumnsToContents()
        self.horizontalHeader().setStretchLastSection(True)


class Divider(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.HLine)
        self.setStyleSheet("background-color: #E2E8F0; max-height: 1px; border: none;")


class SingleFieldDialog(QDialog):
    """Simple dialog with a single text input — light theme."""
    def __init__(self, title: str, label: str, initial_value: str = "", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(400)
        self.setStyleSheet("""
            QDialog { background: #FFFFFF; }
            QLabel  { color: #0F172A; background: transparent; }
            QLineEdit {
                background: #F8FAFC; border: 1.5px solid #E2E8F0;
                border-radius: 8px; padding: 8px 12px;
                color: #0F172A; font-size: 10pt; min-height: 36px;
            }
            QLineEdit:focus { border-color: #2563EB; background: #EFF6FF; }
            QPushButton {
                background: #2563EB; color: white; border: none;
                border-radius: 8px; padding: 9px 22px;
                font-weight: 700; font-size: 10pt; min-height: 36px;
            }
            QPushButton:hover { background: #1D4ED8; }
            QPushButton[text="Cancel"] {
                background: #F1F5F9; color: #475569;
                border: 1.5px solid #E2E8F0;
            }
            QPushButton[text="Cancel"]:hover { background: #E2E8F0; }
        """)
        lay = QVBoxLayout(self)
        lay.setSpacing(14)
        lay.setContentsMargins(28, 24, 28, 24)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("color: #0F172A; font-size: 13pt; font-weight: 700;")
        lay.addWidget(title_lbl)

        lbl = QLabel(label)
        lbl.setStyleSheet("color: #64748B; font-size: 9pt; font-weight: 600; background: transparent;")
        lay.addWidget(lbl)

        self.inp = QLineEdit(initial_value)
        self.inp.setPlaceholderText(f"Enter {label.lower()}…")
        lay.addWidget(self.inp)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_ok = QPushButton("Save")
        btn_ok.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_cancel.clicked.connect(self.reject)
        btn_ok.clicked.connect(self.accept)
        btn_row.addWidget(btn_cancel)
        btn_row.addWidget(btn_ok)
        lay.addLayout(btn_row)
        self.inp.returnPressed.connect(self.accept)

    @property
    def value(self) -> str:
        return self.inp.text().strip()

    def get_value(self) -> str:
        return self.inp.text().strip()


def show_success(parent, msg: str):
    mb = QMessageBox(parent)
    mb.setWindowTitle("Success")
    mb.setText(msg)
    mb.setIcon(QMessageBox.Icon.Information)
    mb.setStyleSheet("QMessageBox { background: #FFFFFF; } QLabel { color: #0F172A; }")
    mb.exec()


def show_error(parent, msg: str):
    mb = QMessageBox(parent)
    mb.setWindowTitle("Error")
    mb.setText(msg)
    mb.setIcon(QMessageBox.Icon.Critical)
    mb.setStyleSheet("QMessageBox { background: #FFFFFF; } QLabel { color: #0F172A; }")
    mb.exec()


def show_warning(parent, msg: str):
    mb = QMessageBox(parent)
    mb.setWindowTitle("Warning")
    mb.setText(msg)
    mb.setIcon(QMessageBox.Icon.Warning)
    mb.setStyleSheet("QMessageBox { background: #FFFFFF; } QLabel { color: #0F172A; }")
    mb.exec()


def show_info(parent, msg: str):
    mb = QMessageBox(parent)
    mb.setWindowTitle("Info")
    mb.setText(msg)
    mb.setIcon(QMessageBox.Icon.Information)
    mb.setStyleSheet("QMessageBox { background: #FFFFFF; } QLabel { color: #0F172A; }")
    mb.exec()


def confirm(parent, msg: str) -> bool:
    mb = QMessageBox(parent)
    mb.setWindowTitle("Confirm")
    mb.setText(msg)
    mb.setIcon(QMessageBox.Icon.Question)
    mb.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
    mb.setDefaultButton(QMessageBox.StandardButton.No)
    mb.setStyleSheet("QMessageBox { background: #FFFFFF; } QLabel { color: #0F172A; }")
    return mb.exec() == QMessageBox.StandardButton.Yes


def confirm_delete(parent, item_name: str) -> bool:
    return confirm(parent, f"Delete this {item_name}?\nThis action cannot be undone.")
