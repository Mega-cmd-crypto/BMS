"""
Management Tabs — Factory, Category, Color, Size (v3 light theme)
Card-based CRUD with clean light UI.
"""

import logging
from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QFileDialog, QLineEdit, QScrollArea
)
from PyQt6.QtCore import Qt

from src.database_manager import DatabaseManager
from src.widgets import (
    DataTable, Divider, confirm_delete, show_success, show_error,
    show_warning, SingleFieldDialog
)

logger = logging.getLogger(__name__)

# ── Inline styles for buttons (avoids QScrollArea QSS cascade bug) ──
_BTN_SUCCESS = (
    "QPushButton { background: #10B981; border: none; color: #FFFFFF; font-weight: 700; "
    "border-radius: 8px; padding: 8px 18px; min-height: 36px; font-size: 10pt; }"
    "QPushButton:hover { background: #059669; }"
    "QPushButton:pressed { background: #047857; }"
    "QPushButton:disabled { background: #A7F3D0; color: #FFFFFF; }"
)
_BTN_WARNING = (
    "QPushButton { background: #F59E0B; border: none; color: #FFFFFF; font-weight: 700; "
    "border-radius: 8px; padding: 8px 18px; min-height: 36px; font-size: 10pt; }"
    "QPushButton:hover { background: #D97706; }"
    "QPushButton:pressed { background: #B45309; }"
    "QPushButton:disabled { background: #FDE68A; color: #FFFFFF; }"
)
_BTN_DANGER = (
    "QPushButton { background: #EF4444; border: none; color: #FFFFFF; font-weight: 700; "
    "border-radius: 8px; padding: 8px 18px; min-height: 36px; font-size: 10pt; }"
    "QPushButton:hover { background: #DC2626; }"
    "QPushButton:pressed { background: #B91C1C; }"
    "QPushButton:disabled { background: #FECACA; color: #FFFFFF; }"
)
_BTN_SECONDARY = (
    "QPushButton { background: #FFFFFF; border: 1.5px solid #E2E8F0; color: #475569; "
    "font-weight: 500; border-radius: 8px; padding: 8px 18px; min-height: 36px; font-size: 10pt; }"
    "QPushButton:hover { background: #F1F5F9; border-color: #CBD5E1; }"
    "QPushButton:pressed { background: #E2E8F0; }"
)


class BaseCrudTab(QWidget):
    TAB_TITLE    = "Manage Items"
    TAB_SUBTITLE = ""
    TAB_ICON     = "📋"
    TABLE_HEADERS: list[str] = ["ID", "Name"]

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self._selected_row_id: Optional[int] = None
        self._setup_ui()
        self.refresh_table()

    # ── Subclass interface ────────────────────────────────────────
    def get_all_items(self) -> list[dict]: raise NotImplementedError
    def add_item(self) -> None: raise NotImplementedError
    def edit_item(self) -> None: raise NotImplementedError
    def delete_item_by_id(self, row_id: int) -> tuple[bool, str]: raise NotImplementedError
    def row_to_display(self, item: dict) -> list: return [item.get("row_id",""), item.get("name","")]
    def get_item_label(self) -> str: return "item"

    # ── UI ───────────────────────────────────────────────────────
    def _setup_ui(self) -> None:
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        # NOTE: Do NOT set stylesheet on QScrollArea — it breaks child button styles
        scroll.setStyleSheet("background: transparent;")

        page = QWidget()
        page.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(20)

        # Page header
        hdr_row = QHBoxLayout()
        hdr = QLabel(f"{self.TAB_ICON}  {self.TAB_TITLE}")
        hdr.setObjectName("PageTitle")
        hdr_row.addWidget(hdr)
        hdr_row.addStretch()
        layout.addLayout(hdr_row)

        if self.TAB_SUBTITLE:
            sub = QLabel(self.TAB_SUBTITLE)
            sub.setObjectName("PageSubtitle")
            layout.addWidget(sub)
        layout.addWidget(Divider())

        # Main card — plain frame, no local stylesheet
        card = QFrame()
        card.setObjectName("Card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(22, 18, 22, 22)
        card_layout.setSpacing(14)

        # Toolbar
        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        self.btn_add    = QPushButton("+ Add")
        self.btn_add.setStyleSheet(_BTN_SUCCESS)
        self.btn_add.setCursor(Qt.CursorShape.PointingHandCursor)

        self.btn_edit   = QPushButton("✎  Edit")
        self.btn_edit.setStyleSheet(_BTN_WARNING)
        self.btn_edit.setCursor(Qt.CursorShape.PointingHandCursor)

        self.btn_delete = QPushButton("🗑  Delete")
        self.btn_delete.setStyleSheet(_BTN_DANGER)
        self.btn_delete.setCursor(Qt.CursorShape.PointingHandCursor)

        self.btn_export  = QPushButton("↑  Export")
        self.btn_export.setStyleSheet(_BTN_SECONDARY)
        self.btn_export.setCursor(Qt.CursorShape.PointingHandCursor)

        self.btn_refresh = QPushButton("↺  Refresh")
        self.btn_refresh.setStyleSheet(_BTN_SECONDARY)
        self.btn_refresh.setCursor(Qt.CursorShape.PointingHandCursor)

        self.btn_add.clicked.connect(self.add_item)
        self.btn_edit.clicked.connect(self.edit_item)
        self.btn_delete.clicked.connect(self._on_delete)
        self.btn_export.clicked.connect(self._on_export)
        self.btn_refresh.clicked.connect(self.refresh_table)

        self.btn_edit.setEnabled(False)
        self.btn_delete.setEnabled(False)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍  Filter…")
        self.search_input.setFixedWidth(210)
        self.search_input.textChanged.connect(self._filter_table)

        toolbar.addWidget(self.btn_add)
        toolbar.addWidget(self.btn_edit)
        toolbar.addWidget(self.btn_delete)
        toolbar.addStretch()
        toolbar.addWidget(self.search_input)
        toolbar.addWidget(self.btn_export)
        toolbar.addWidget(self.btn_refresh)
        card_layout.addLayout(toolbar)
        card_layout.addWidget(Divider())

        self.table = DataTable(self.TABLE_HEADERS)
        self.table.setMinimumHeight(380)
        self.table.itemSelectionChanged.connect(self._on_row_selected)
        card_layout.addWidget(self.table, 1)

        self.lbl_count = QLabel("")
        self.lbl_count.setStyleSheet(
            "color: #64748B; font-size: 9pt; background: transparent;"
        )
        card_layout.addWidget(self.lbl_count)

        layout.addWidget(card)
        layout.addStretch()

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll.setWidget(page)
        outer.addWidget(scroll)

    def _on_row_selected(self) -> None:
        row = self.table.currentRow()
        if row >= 0:
            try:
                self._selected_row_id = int(self.table.item(row, 0).text())
            except (ValueError, AttributeError):
                self._selected_row_id = None
            self.btn_edit.setEnabled(True)
            self.btn_delete.setEnabled(True)
        else:
            self._selected_row_id = None
            self.btn_edit.setEnabled(False)
            self.btn_delete.setEnabled(False)

    def refresh_table(self) -> None:
        self._all_data = self.get_all_items()
        data = [self.row_to_display(i) for i in self._all_data]
        self.table.populate(data)
        count = len(self._all_data)
        label = self.get_item_label()
        self.lbl_count.setText(f"{count} {label}{'s' if count != 1 else ''} total")
        self._selected_row_id = None
        self.btn_edit.setEnabled(False)
        self.btn_delete.setEnabled(False)

    def _filter_table(self, text: str) -> None:
        text = text.lower()
        for row in range(self.table.rowCount()):
            match = any(
                text in (self.table.item(row, col).text().lower()
                         if self.table.item(row, col) else "")
                for col in range(self.table.columnCount())
            )
            self.table.setRowHidden(row, not match)

    def _on_delete(self) -> None:
        if self._selected_row_id is None:
            return show_warning(self, "Select a row to delete.")
        if confirm_delete(self, self.get_item_label()):
            ok, msg = self.delete_item_by_id(self._selected_row_id)
            if ok:
                show_success(self, msg)
                self.refresh_table()
            else:
                show_error(self, msg)

    def _on_export(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "Export to Excel",
            f"{self.get_item_label()}s_export.xlsx", "Excel Files (*.xlsx)"
        )
        if not path:
            return
        sheet_map = {
            "factory":"Factories", "category":"Categories",
            "color":"Colors", "size":"Sizes"
        }
        sheet = sheet_map.get(self.get_item_label(), "Sheet")
        ok, msg = self.db.export_sheet_to_excel(sheet, path)
        show_success(self, msg) if ok else show_error(self, msg)


# ── Factory ───────────────────────────────────────────────────
class FactoryTab(BaseCrudTab):
    TAB_TITLE    = "Factory Management"
    TAB_SUBTITLE = "Manage production factories — enter factory code manually when generating barcodes"
    TAB_ICON     = "🏭"
    TABLE_HEADERS = ["Row ID", "Factory Name"]

    def get_all_items(self): return self.db.get_all_factories()
    def row_to_display(self, i): return [i["row_id"], i["name"]]
    def get_item_label(self): return "factory"

    def add_item(self):
        d = SingleFieldDialog("Add Factory", "Factory Name", parent=self)
        if d.exec():
            ok, msg = self.db.add_factory(d.get_value())
            show_success(self, msg) if ok else show_error(self, msg)
            if ok: self.refresh_table()

    def edit_item(self):
        if self._selected_row_id is None: return show_warning(self, "Select a factory to edit.")
        f = self.db.get_factory_by_id(self._selected_row_id)
        if not f: return show_error(self, "Factory not found.")
        d = SingleFieldDialog("Edit Factory", "Factory Name", initial_value=f["name"], parent=self)
        if d.exec():
            ok, msg = self.db.update_factory(self._selected_row_id, d.get_value())
            show_success(self, msg) if ok else show_error(self, msg)
            if ok: self.refresh_table()

    def delete_item_by_id(self, row_id): return self.db.delete_factory(row_id)


# ── Category ──────────────────────────────────────────────────
class CategoryTab(BaseCrudTab):
    TAB_TITLE    = "Category Management"
    TAB_SUBTITLE = "Manage product categories (T-Shirt, Pants, Jacket…)"
    TAB_ICON     = "📂"
    TABLE_HEADERS = ["Row ID", "Category Name"]

    def get_all_items(self): return self.db.get_all_categories()
    def get_item_label(self): return "category"

    def add_item(self):
        d = SingleFieldDialog("Add Category", "Category Name", parent=self)
        if d.exec():
            ok, msg = self.db.add_category(d.get_value())
            show_success(self, msg) if ok else show_error(self, msg)
            if ok: self.refresh_table()

    def edit_item(self):
        if self._selected_row_id is None: return show_warning(self, "Select a category.")
        cur = next((c for c in self.db.get_all_categories()
                    if c["row_id"] == self._selected_row_id), None)
        d = SingleFieldDialog("Edit Category", "Category Name",
                              initial_value=cur["name"] if cur else "", parent=self)
        if d.exec():
            ok, msg = self.db.update_category(self._selected_row_id, d.get_value())
            show_success(self, msg) if ok else show_error(self, msg)
            if ok: self.refresh_table()

    def delete_item_by_id(self, row_id): return self.db.delete_category(row_id)


# ── Color ────────────────────────────────────────────────────
class ColorTab(BaseCrudTab):
    TAB_TITLE    = "Color Management"
    TAB_SUBTITLE = "Manage product colors (Red, Blue, Black…)"
    TAB_ICON     = "🎨"
    TABLE_HEADERS = ["Row ID", "Color Name"]

    def get_all_items(self): return self.db.get_all_colors()
    def get_item_label(self): return "color"

    def add_item(self):
        d = SingleFieldDialog("Add Color", "Color Name", parent=self)
        if d.exec():
            ok, msg = self.db.add_color(d.get_value())
            show_success(self, msg) if ok else show_error(self, msg)
            if ok: self.refresh_table()

    def edit_item(self):
        if self._selected_row_id is None: return show_warning(self, "Select a color.")
        cur = next((c for c in self.db.get_all_colors()
                    if c["row_id"] == self._selected_row_id), None)
        d = SingleFieldDialog("Edit Color", "Color Name",
                              initial_value=cur["name"] if cur else "", parent=self)
        if d.exec():
            ok, msg = self.db.update_color(self._selected_row_id, d.get_value())
            show_success(self, msg) if ok else show_error(self, msg)
            if ok: self.refresh_table()

    def delete_item_by_id(self, row_id): return self.db.delete_color(row_id)


# ── Size ─────────────────────────────────────────────────────
class SizeTab(BaseCrudTab):
    TAB_TITLE    = "Size Management"
    TAB_SUBTITLE = "Manage product sizes (XS, S, M, L, XL, XXL…)"
    TAB_ICON     = "📐"
    TABLE_HEADERS = ["Row ID", "Size Name"]

    def get_all_items(self): return self.db.get_all_sizes()
    def get_item_label(self): return "size"

    def add_item(self):
        d = SingleFieldDialog("Add Size", "Size Name", parent=self)
        if d.exec():
            ok, msg = self.db.add_size(d.get_value())
            show_success(self, msg) if ok else show_error(self, msg)
            if ok: self.refresh_table()

    def edit_item(self):
        if self._selected_row_id is None: return show_warning(self, "Select a size.")
        cur = next((s for s in self.db.get_all_sizes()
                    if s["row_id"] == self._selected_row_id), None)
        d = SingleFieldDialog("Edit Size", "Size Name",
                              initial_value=cur["name"] if cur else "", parent=self)
        if d.exec():
            ok, msg = self.db.update_size(self._selected_row_id, d.get_value())
            show_success(self, msg) if ok else show_error(self, msg)
            if ok: self.refresh_table()

    def delete_item_by_id(self, row_id): return self.db.delete_size(row_id)
