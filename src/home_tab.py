"""
Overall Tab – COMVEX Generate
- Search bar + results directly below (same card)
- Search by: Barcode / SQ / Factory Name / Factory ID / Product Details
- All Barcodes list: 10 at a time, Show More button
- Barcode and SQ in separate selectable columns
- Copy buttons for Barcode and SQ
"""

import logging
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QFrame, QGridLayout, QScrollArea,
    QGroupBox, QApplication, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QSizePolicy
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from src.database_manager import DatabaseManager
from src.widgets import Divider, show_success, show_error, show_warning, show_info

logger = logging.getLogger(__name__)

PAGE_SIZE = 10

# ── Inline styles ─────────────────────────────────────────────────────────────
_BTN_PRIMARY = (
    "QPushButton { background:#2563EB; border:none; color:#FFFFFF; font-weight:700; "
    "border-radius:8px; padding:6px 18px; min-height:36px; font-size:10pt; }"
    "QPushButton:hover { background:#1D4ED8; }"
    "QPushButton:pressed { background:#1E40AF; }"
)
_BTN_CTA = (
    "QPushButton { background:#F97316; border:none; color:#FFFFFF; font-weight:700; "
    "border-radius:10px; padding:8px 18px; min-height:46px; font-size:11pt; }"
    "QPushButton:hover { background:#EA6C10; }"
    "QPushButton:pressed { background:#C2590D; }"
)
_BTN_COPY = (
    "QPushButton { background:#EFF6FF; border:1.5px solid #BFDBFE; color:#2563EB; "
    "font-weight:600; border-radius:6px; padding:3px 10px; min-height:26px; font-size:9pt; }"
    "QPushButton:hover { background:#DBEAFE; }"
    "QPushButton:pressed { background:#BFDBFE; }"
)
_BTN_SHOW_MORE = (
    "QPushButton { background:#FFFFFF; border:1.5px solid #2563EB; color:#2563EB; "
    "font-weight:600; border-radius:8px; padding:8px 24px; min-height:36px; font-size:10pt; }"
    "QPushButton:hover { background:#EFF6FF; }"
    "QPushButton:pressed { background:#DBEAFE; }"
)
_BTN_SECONDARY = (
    "QPushButton { background:#FFFFFF; border:1.5px solid #E2E8F0; color:#475569; "
    "font-weight:500; border-radius:8px; padding:6px 16px; min-height:34px; font-size:10pt; }"
    "QPushButton:hover { background:#F1F5F9; }"
)

ALL_COLS = ["Barcode", "SQ", "Factory", "Factory Code", "Category", "Color", "Size", "Date", "Copy BC", "Copy SQ"]
DATA_COLS = ALL_COLS[:8]


def _make_table() -> QTableWidget:
    t = QTableWidget()
    t.setColumnCount(len(ALL_COLS))
    t.setHorizontalHeaderLabels(ALL_COLS)
    t.setAlternatingRowColors(True)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.verticalHeader().setVisible(False)
    t.setShowGrid(False)
    t.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    t.setStyleSheet("""
        QTableWidget {
            background: #FFFFFF; border: 1.5px solid #E2E8F0;
            border-radius: 10px; gridline-color: #F1F5F9; color: #0F172A;
            alternate-background-color: #F8FAFC;
        }
        QTableWidget::item { padding: 8px 10px; border-bottom: 1px solid #F1F5F9; color: #0F172A; }
        QTableWidget::item:selected { background: #EFF6FF; color: #2563EB; }
        QHeaderView::section {
            background: #F8FAFC; color: #64748B; font-weight: 700;
            font-size: 8pt; padding: 8px 10px; border: none;
            border-bottom: 2px solid #2563EB; border-right: 1px solid #E2E8F0;
        }
    """)
    # Column widths
    t.setColumnWidth(0, 130)  # Barcode
    t.setColumnWidth(1, 200)  # SQ
    t.setColumnWidth(2, 110)  # Factory
    t.setColumnWidth(3, 90)   # Factory Code
    t.setColumnWidth(4, 100)  # Category
    t.setColumnWidth(5, 90)   # Color
    t.setColumnWidth(6, 70)   # Size
    t.setColumnWidth(7, 130)  # Date
    t.setColumnWidth(8, 80)   # Copy BC
    t.setColumnWidth(9, 70)   # Copy SQ
    t.horizontalHeader().setStretchLastSection(False)
    return t


def _append_row(table: QTableWidget, row_data: list):
    r = table.rowCount()
    table.insertRow(r)
    table.setRowHeight(r, 44)
    for c, val in enumerate(row_data):
        item = QTableWidgetItem(str(val) if val is not None else "")
        item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        item.setFlags(item.flags() | Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled)
        table.setItem(r, c, item)
    # Copy buttons
    bc_val = str(row_data[0]) if row_data[0] is not None else ""
    sq_val = str(row_data[1]) if row_data[1] is not None else ""

    for col, val, label in [(8, bc_val, "BC"), (9, sq_val, "SQ")]:
        btn = QPushButton(f"📋 {label}")
        btn.setStyleSheet(_BTN_COPY)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(lambda _, v=val: _do_copy(v))
        w = QWidget(); w.setStyleSheet("background:transparent;")
        hl = QHBoxLayout(w); hl.setContentsMargins(4,4,4,4); hl.addWidget(btn)
        table.setCellWidget(r, col, w)


def _fill_table(table: QTableWidget, rows: list):
    table.setRowCount(0)
    for row_data in rows:
        _append_row(table, row_data)


def _do_copy(text: str):
    if text:
        QApplication.clipboard().setText(text)


def _field_lbl(text: str) -> QLabel:
    l = QLabel(text)
    l.setStyleSheet("color:#64748B; font-size:9pt; font-weight:600; background:transparent;")
    return l


class HomeTab(QWidget):
    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self._all_rows: list[list] = []
        self._shown: int = 0
        self._setup_ui()
        self._refresh_combos()

    # ─────────────────────────────────────────────────────────────
    def _setup_ui(self):
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background:transparent;")

        page = QWidget()
        page.setStyleSheet("background:transparent;")
        main = QVBoxLayout(page)
        main.setContentsMargins(28, 24, 28, 28)
        main.setSpacing(20)

        # Page header
        title = QLabel("📊  Overall")
        title.setObjectName("PageTitle")
        sub = QLabel("Search products and generate barcodes — all in one place")
        sub.setObjectName("PageSubtitle")
        main.addWidget(title)
        main.addWidget(sub)
        main.addWidget(Divider())

        # Top two-col row
        top = QHBoxLayout(); top.setSpacing(20)
        top.addWidget(self._build_search_card(), 1)
        top.addWidget(self._build_gen_card(), 1)
        main.addLayout(top)

        # All Barcodes
        main.addWidget(self._build_all_barcodes_card())
        main.addStretch()

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll.setWidget(page)
        outer.addWidget(scroll)

    # ── Search card (with results embedded below search bar) ─────
    def _build_search_card(self) -> QFrame:
        card = QFrame(); card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(22, 18, 22, 22)
        lay.setSpacing(14)

        hdr = QLabel("🔍  Search Products")
        hdr.setStyleSheet("color:#0F172A; font-size:11pt; font-weight:700; background:transparent;")
        lay.addWidget(hdr)
        lay.addWidget(Divider())

        # Search-type combo
        row = QHBoxLayout(); row.setSpacing(10)
        row.addWidget(_field_lbl("Search by:"))
        self.combo_type = QComboBox()
        self.combo_type.addItems([
            "Barcode Number", "SQ", "Factory Name", "Factory ID", "Product Details"
        ])
        self.combo_type.currentIndexChanged.connect(self._on_type_changed)
        row.addWidget(self.combo_type, 1)
        lay.addLayout(row)

        # ── Frame: Barcode ──
        self.frm_bc = QWidget(); self.frm_bc.setStyleSheet("background:transparent;")
        r = QHBoxLayout(self.frm_bc); r.setContentsMargins(0,0,0,0); r.setSpacing(8)
        self.inp_bc = QLineEdit(); self.inp_bc.setPlaceholderText("Enter barcode number…")
        btn = QPushButton("Search"); btn.setStyleSheet(_BTN_PRIMARY); btn.setFixedWidth(100)
        btn.setCursor(Qt.CursorShape.PointingHandCursor); btn.clicked.connect(self._search_barcode)
        self.inp_bc.returnPressed.connect(self._search_barcode)
        r.addWidget(self.inp_bc, 1); r.addWidget(btn)
        lay.addWidget(self.frm_bc)

        # ── Frame: SQ ──
        self.frm_sq = QWidget(); self.frm_sq.setStyleSheet("background:transparent;")
        r2 = QHBoxLayout(self.frm_sq); r2.setContentsMargins(0,0,0,0); r2.setSpacing(8)
        self.inp_sq = QLineEdit(); self.inp_sq.setPlaceholderText("e.g. 205-Factory-Jacket-Black-L")
        btn2 = QPushButton("Search"); btn2.setStyleSheet(_BTN_PRIMARY); btn2.setFixedWidth(100)
        btn2.setCursor(Qt.CursorShape.PointingHandCursor); btn2.clicked.connect(self._search_sq)
        self.inp_sq.returnPressed.connect(self._search_sq)
        r2.addWidget(self.inp_sq, 1); r2.addWidget(btn2)
        lay.addWidget(self.frm_sq); self.frm_sq.hide()

        # ── Frame: Factory Name ──
        self.frm_fn = QWidget(); self.frm_fn.setStyleSheet("background:transparent;")
        r3 = QHBoxLayout(self.frm_fn); r3.setContentsMargins(0,0,0,0); r3.setSpacing(8)
        self.inp_fn = QLineEdit(); self.inp_fn.setPlaceholderText("Factory name…")
        btn3 = QPushButton("Search"); btn3.setStyleSheet(_BTN_PRIMARY); btn3.setFixedWidth(100)
        btn3.setCursor(Qt.CursorShape.PointingHandCursor); btn3.clicked.connect(self._search_factory_name)
        self.inp_fn.returnPressed.connect(self._search_factory_name)
        r3.addWidget(self.inp_fn, 1); r3.addWidget(btn3)
        lay.addWidget(self.frm_fn); self.frm_fn.hide()

        # ── Frame: Factory ID ──
        self.frm_fc = QWidget(); self.frm_fc.setStyleSheet("background:transparent;")
        r4 = QHBoxLayout(self.frm_fc); r4.setContentsMargins(0,0,0,0); r4.setSpacing(8)
        self.inp_fc = QLineEdit(); self.inp_fc.setPlaceholderText("Factory Row ID number…")
        btn4 = QPushButton("Search"); btn4.setStyleSheet(_BTN_PRIMARY); btn4.setFixedWidth(100)
        btn4.setCursor(Qt.CursorShape.PointingHandCursor); btn4.clicked.connect(self._search_factory_id)
        self.inp_fc.returnPressed.connect(self._search_factory_id)
        r4.addWidget(self.inp_fc, 1); r4.addWidget(btn4)
        lay.addWidget(self.frm_fc); self.frm_fc.hide()

        # ── Frame: Product Details ──
        self.frm_det = QWidget(); self.frm_det.setStyleSheet("background:transparent;")
        dl = QGridLayout(self.frm_det); dl.setContentsMargins(0,0,0,0); dl.setSpacing(8)
        for i, (lbl_txt, attr) in enumerate([
            ("Factory:", "cmb_sf"), ("Category:", "cmb_sc"),
            ("Color:", "cmb_scol"), ("Size:", "cmb_ssz")
        ]):
            dl.addWidget(_field_lbl(lbl_txt), i, 0)
            cmb = QComboBox(); setattr(self, attr, cmb)
            dl.addWidget(cmb, i, 1)
        btn_det = QPushButton("🔎  Find Barcode")
        btn_det.setStyleSheet(_BTN_PRIMARY)
        btn_det.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_det.clicked.connect(self._search_details)
        dl.addWidget(btn_det, 4, 0, 1, 2)
        lay.addWidget(self.frm_det); self.frm_det.hide()

        # ── Results (directly below search input) ──
        lay.addWidget(Divider())
        res_hdr_row = QHBoxLayout()
        res_hdr = QLabel("📋  Search Results")
        res_hdr.setStyleSheet("color:#0F172A; font-size:10pt; font-weight:700; background:transparent;")
        self.lbl_res_count = QLabel("")
        self.lbl_res_count.setStyleSheet("color:#64748B; font-size:9pt; background:transparent;")
        res_hdr_row.addWidget(res_hdr)
        res_hdr_row.addStretch()
        res_hdr_row.addWidget(self.lbl_res_count)
        lay.addLayout(res_hdr_row)

        self.results_table = _make_table()
        self.results_table.setMinimumHeight(180)
        self.results_table.setMaximumHeight(280)
        lay.addWidget(self.results_table)

        return card

    # ── Generator card ───────────────────────────────────────────
    def _build_gen_card(self) -> QFrame:
        card = QFrame(); card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(22, 18, 22, 22)
        lay.setSpacing(14)

        hdr = QLabel("⚙️  Generate Barcode")
        hdr.setStyleSheet("color:#0F172A; font-size:11pt; font-weight:700; background:transparent;")
        lay.addWidget(hdr)
        lay.addWidget(Divider())

        grp = QGroupBox("Product Details")
        grid = QGridLayout(grp); grid.setSpacing(10); grid.setColumnMinimumWidth(0, 110)

        grid.addWidget(_field_lbl("Factory Code:"), 0, 0)
        self.inp_fcode = QLineEdit(); self.inp_fcode.setPlaceholderText("e.g. 205")
        grid.addWidget(self.inp_fcode, 0, 1)

        for i, (lbl_txt, attr) in enumerate([
            ("Factory:", "cmb_gf"), ("Category:", "cmb_gc"),
            ("Color:", "cmb_gcol"), ("Size:", "cmb_gsz")
        ], start=1):
            grid.addWidget(_field_lbl(lbl_txt), i, 0)
            cmb = QComboBox(); setattr(self, attr, cmb)
            grid.addWidget(cmb, i, 1)

        lay.addWidget(grp)

        btn_gen = QPushButton("🔖  Generate Barcode")
        btn_gen.setStyleSheet(_BTN_CTA)
        btn_gen.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_gen.clicked.connect(self._generate)
        lay.addWidget(btn_gen)

        lay.addWidget(Divider())

        # Result display
        result_frame = QFrame()
        result_frame.setStyleSheet(
            "QFrame { background:#F8FAFC; border:1.5px solid #E2E8F0; border-radius:12px; }"
        )
        rf = QVBoxLayout(result_frame)
        rf.setContentsMargins(18, 16, 18, 16)
        rf.setSpacing(10)

        # Barcode result row
        bc_row = QHBoxLayout()
        bc_col = QVBoxLayout()
        bc_hdr = QLabel("BARCODE")
        bc_hdr.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bc_hdr.setStyleSheet("color:#64748B; font-size:8pt; font-weight:700; background:transparent; letter-spacing:1px;")
        bc_col.addWidget(bc_hdr)
        self.lbl_bc_result = QLabel("—")
        self.lbl_bc_result.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_bc_result.setStyleSheet(
            "color:#2563EB; font-size:16pt; font-weight:800; "
            "font-family:'Courier New'; letter-spacing:3px; background:transparent;"
        )
        self.lbl_bc_result.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        bc_col.addWidget(self.lbl_bc_result)
        bc_row.addLayout(bc_col, 1)
        btn_cbc = QPushButton("📋 Copy")
        btn_cbc.setStyleSheet(_BTN_COPY); btn_cbc.setFixedWidth(80)
        btn_cbc.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_cbc.clicked.connect(lambda: self._copy_result(self.lbl_bc_result.text(), "Barcode"))
        bc_row.addWidget(btn_cbc, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        rf.addLayout(bc_row)

        divh = QFrame(); divh.setFrameShape(QFrame.Shape.HLine)
        divh.setStyleSheet("background:#E2E8F0; border:none; max-height:1px;")
        rf.addWidget(divh)

        # SQ result row
        sq_row = QHBoxLayout()
        sq_col = QVBoxLayout()
        sq_hdr = QLabel("SQ")
        sq_hdr.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sq_hdr.setStyleSheet("color:#64748B; font-size:8pt; font-weight:700; background:transparent; letter-spacing:1px;")
        sq_col.addWidget(sq_hdr)
        self.lbl_sq_result = QLabel("—")
        self.lbl_sq_result.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_sq_result.setWordWrap(True)
        self.lbl_sq_result.setStyleSheet(
            "color:#10B981; font-size:11pt; font-weight:700; "
            "font-family:'Courier New'; background:transparent;"
        )
        self.lbl_sq_result.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        sq_col.addWidget(self.lbl_sq_result)
        sq_row.addLayout(sq_col, 1)
        btn_csq = QPushButton("📋 Copy")
        btn_csq.setStyleSheet(_BTN_COPY); btn_csq.setFixedWidth(80)
        btn_csq.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_csq.clicked.connect(lambda: self._copy_result(self.lbl_sq_result.text(), "SQ"))
        sq_row.addWidget(btn_csq, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        rf.addLayout(sq_row)

        lay.addWidget(result_frame)
        lay.addStretch()
        return card

    # ── All Barcodes card ─────────────────────────────────────────
    def _build_all_barcodes_card(self) -> QFrame:
        card = QFrame(); card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(22, 18, 22, 22)
        lay.setSpacing(14)

        hdr = QLabel("🗄️  All Barcodes")
        hdr.setStyleSheet("color:#0F172A; font-size:11pt; font-weight:700; background:transparent;")
        lay.addWidget(hdr)
        lay.addWidget(Divider())

        toolbar = QHBoxLayout(); toolbar.setSpacing(8)
        self.inp_bc_filter = QLineEdit()
        self.inp_bc_filter.setPlaceholderText("🔍  Filter barcodes…")
        self.inp_bc_filter.textChanged.connect(self._filter_all)
        btn_ref = QPushButton("↺  Refresh")
        btn_ref.setStyleSheet(_BTN_SECONDARY)
        btn_ref.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_ref.clicked.connect(self._load_all)
        toolbar.addWidget(self.inp_bc_filter, 1)
        toolbar.addWidget(btn_ref)
        lay.addLayout(toolbar)

        self.all_table = _make_table()
        self.all_table.setMinimumHeight(300)
        lay.addWidget(self.all_table)

        footer = QHBoxLayout()
        self.lbl_bc_count = QLabel("")
        self.lbl_bc_count.setStyleSheet("color:#64748B; font-size:9pt; background:transparent;")
        self.btn_more = QPushButton("Show More")
        self.btn_more.setStyleSheet(_BTN_SHOW_MORE)
        self.btn_more.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_more.clicked.connect(self._show_more)
        self.btn_more.hide()
        footer.addWidget(self.lbl_bc_count)
        footer.addStretch()
        footer.addWidget(self.btn_more)
        lay.addLayout(footer)

        return card

    # ─────────────────────────────────────────────────────────────
    def _refresh_combos(self):
        factories  = [f["name"] for f in self.db.get_all_factories()]
        categories = [c["name"] for c in self.db.get_all_categories()]
        colors     = [c["name"] for c in self.db.get_all_colors()]
        sizes      = [s["name"] for s in self.db.get_all_sizes()]
        for cmb, items in [
            (self.cmb_gf, factories), (self.cmb_gc, categories),
            (self.cmb_gcol, colors),  (self.cmb_gsz, sizes),
            (self.cmb_sf, factories), (self.cmb_sc, categories),
            (self.cmb_scol, colors),  (self.cmb_ssz, sizes),
        ]:
            cmb.clear(); cmb.addItems(items)

    def refresh(self):
        self._refresh_combos()
        self._load_all()

    # ── Search type switcher ─────────────────────────────────────
    def _on_type_changed(self, idx: int):
        for i, f in enumerate([self.frm_bc, self.frm_sq, self.frm_fn, self.frm_fc, self.frm_det]):
            f.setVisible(i == idx)
        self.results_table.setRowCount(0)
        self.lbl_res_count.setText("")

    # ── Product → display row ────────────────────────────────────
    @staticmethod
    def _build_sq(p: dict) -> str:
        fc  = str(p.get("factory_code", "") or "").strip()
        fac = str(p.get("factory",       "") or "").strip()
        cat = str(p.get("category",      "") or "").strip()
        col = str(p.get("color",         "") or "").strip()
        sz  = str(p.get("size",          "") or "").strip()
        return f"{fc}-{fac}-{cat}-{col}-{sz}"

    def _to_row(self, p: dict) -> list:
        return [
            p.get("barcode", ""),
            self._build_sq(p),
            p.get("factory", ""),
            p.get("factory_code", ""),
            p.get("category", ""),
            p.get("color", ""),
            p.get("size", ""),
            str(p.get("date", "")),
        ]

    def _show_results(self, products: list):
        rows = [self._to_row(p) for p in products]
        _fill_table(self.results_table, rows)
        n = len(rows)
        self.lbl_res_count.setText(
            "No results found" if n == 0 else f"{n} result{'s' if n != 1 else ''} found"
        )

    # ── Search handlers ──────────────────────────────────────────
    def _search_barcode(self):
        bc = self.inp_bc.text().strip()
        if not bc: return show_warning(self, "Enter a barcode number.")
        p = self.db.search_by_barcode(bc)
        if p: self._show_results([p])
        else:
            self.results_table.setRowCount(0)
            self.lbl_res_count.setText("No results found")
            show_warning(self, f"No product found for barcode: {bc}")

    def _search_sq(self):
        sq = self.inp_sq.text().strip()
        if not sq: return show_warning(self, "Enter an SQ value.")
        products = self.db.search_by_sq(sq)
        if products: self._show_results(products)
        else:
            self.results_table.setRowCount(0)
            self.lbl_res_count.setText("No results found")
            show_warning(self, f"No product found matching SQ: {sq}")

    def _search_factory_name(self):
        n = self.inp_fn.text().strip()
        if not n: return show_warning(self, "Enter a factory name.")
        products = self.db.search_by_factory_name(n)
        if products: self._show_results(products)
        else:
            self.results_table.setRowCount(0)
            self.lbl_res_count.setText("No results found")
            show_warning(self, f"No products found for factory: {n}")

    def _search_factory_id(self):
        rid = self.inp_fc.text().strip()
        if not rid: return show_warning(self, "Enter a factory ID.")
        products = self.db.search_by_factory_row_id(rid)
        if products: self._show_results(products)
        else:
            self.results_table.setRowCount(0)
            self.lbl_res_count.setText("No results found")
            show_warning(self, f"No products found for factory ID: {rid}")

    def _search_details(self):
        f   = self.cmb_sf.currentText()
        c   = self.cmb_sc.currentText()
        col = self.cmb_scol.currentText()
        sz  = self.cmb_ssz.currentText()
        if not all([f, c, col, sz]): return show_warning(self, "Select all fields.")
        bc = self.db.search_by_details(f, c, col, sz)
        if bc:
            p = self.db.search_by_barcode(bc)
            if p: self._show_results([p]); return
        self.results_table.setRowCount(0)
        self.lbl_res_count.setText("No results found")
        show_warning(self, "No matching product found.")

    # ── Generate ─────────────────────────────────────────────────
    def _generate(self):
        fcode = self.inp_fcode.text().strip()
        f     = self.cmb_gf.currentText()
        c     = self.cmb_gc.currentText()
        col   = self.cmb_gcol.currentText()
        sz    = self.cmb_gsz.currentText()

        if not fcode: return show_warning(self, "Please enter the Factory Code.")
        if not all([f, c, col, sz]): return show_warning(self, "Select Factory, Category, Color and Size.")

        bc, msg = self.db.generate_barcode_number(f, fcode, c, col, sz)
        if bc is None: return show_error(self, msg)

        ok, smsg = self.db.save_product(bc, f, fcode, c, col, sz)
        p = {"barcode": bc, "factory": f, "factory_code": fcode,
             "category": c, "color": col, "size": sz, "date": ""}
        sq = self._build_sq(p)

        self.lbl_bc_result.setText(bc)
        self.lbl_sq_result.setText(sq)

        saved = self.db.search_by_barcode(bc)
        if saved: self._show_results([saved])

        self._load_all()

        if "already exists" in smsg:
            show_info(self, f"Barcode {bc} already registered.\n\nSQ: {sq}")
        else:
            show_success(self, f"✅ Barcode generated!\n\nBarcode: {bc}\nSQ: {sq}")

    # ── All barcodes list ─────────────────────────────────────────
    def _load_all(self):
        products = self.db.get_all_products()
        self._all_rows = [self._to_row(p) for p in products]
        self._shown = 0
        self.all_table.setRowCount(0)
        self._show_more()

    def _show_more(self):
        batch = self._all_rows[self._shown: self._shown + PAGE_SIZE]
        for row_data in batch:
            _append_row(self.all_table, row_data)
        self._shown += len(batch)
        total = len(self._all_rows)
        self.lbl_bc_count.setText(
            f"Showing {self._shown} of {total} barcode{'s' if total != 1 else ''}"
        )
        rem = total - self._shown
        if rem > 0:
            self.btn_more.setText(f"Show More  ({rem} remaining)")
            self.btn_more.show()
        else:
            self.btn_more.hide()

    def _filter_all(self, text: str):
        text = text.lower()
        for row in range(self.all_table.rowCount()):
            match = any(
                text in (self.all_table.item(row, col).text().lower()
                         if self.all_table.item(row, col) else "")
                for col in range(8)
            )
            self.all_table.setRowHidden(row, not match)

    def _copy_result(self, text: str, label: str):
        if text and text != "—":
            QApplication.clipboard().setText(text)
            show_info(self, f"✅ {label} copied!\n\n{text}")
        else:
            show_warning(self, f"No {label} to copy yet.")
