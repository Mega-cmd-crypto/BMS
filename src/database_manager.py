"""
Database Manager Module
Handles all Excel database operations using openpyxl.

NOTE on Factory Code:
    Factories are now stored with only a Row ID and Factory Name.
    The "Factory Code" used in the barcode formula is entered manually
    by the user at the moment of barcode generation (see
    generate_barcode_number). It is NOT stored against the factory record.
"""

import logging
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

logger = logging.getLogger(__name__)

SHEET_FACTORIES = "Factories"
SHEET_CATEGORIES = "Categories"
SHEET_COLORS = "Colors"
SHEET_SIZES = "Sizes"
SHEET_PRODUCTS = "Products"

HEADER_STYLE_FILL = "1E5F7A"
HEADER_FONT_COLOR = "FFFFFF"


class DatabaseManager:
    """Manages all Excel database operations."""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.wb: Optional[Workbook] = None

    # ------------------------------------------------------------------
    # Initialization
    # ------------------------------------------------------------------

    def initialize_database(self) -> None:
        """Create database file with all sheets if it doesn't exist."""
        if not Path(self.db_path).exists():
            self._create_new_database()
            logger.info("New database created at %s", self.db_path)
        else:
            self._load_workbook()
            self._ensure_all_sheets()
            self._migrate_factories_sheet()
            logger.info("Database loaded from %s", self.db_path)

    def _create_new_database(self) -> None:
        self.wb = Workbook()
        if "Sheet" in self.wb.sheetnames:
            del self.wb["Sheet"]

        self._create_factories_sheet()
        self._create_categories_sheet()
        self._create_colors_sheet()
        self._create_sizes_sheet()
        self._create_products_sheet()
        self._save()

    def _ensure_all_sheets(self) -> None:
        sheets = {
            SHEET_FACTORIES: self._create_factories_sheet,
            SHEET_CATEGORIES: self._create_categories_sheet,
            SHEET_COLORS: self._create_colors_sheet,
            SHEET_SIZES: self._create_sizes_sheet,
            SHEET_PRODUCTS: self._create_products_sheet,
        }
        changed = False
        for name, creator in sheets.items():
            if name not in self.wb.sheetnames:
                creator()
                changed = True
        if changed:
            self._save()

    def _migrate_factories_sheet(self) -> None:
        """
        Migrate older databases that had a 'Factory Code' column in the
        Factories sheet. The column is removed; existing factory names
        and row IDs are preserved.
        """
        ws = self.wb[SHEET_FACTORIES]
        headers = [c.value for c in ws[1]]
        if "Factory Code" in headers:
            logger.info("Migrating Factories sheet: removing 'Factory Code' column")
            # Read existing data (Row ID, Factory Name) ignoring code column
            rows = []
            for row in ws.iter_rows(min_row=2, values_only=True):
                if row and row[0] is not None:
                    rows.append((row[0], row[1]))
            # Rebuild sheet
            del self.wb[SHEET_FACTORIES]
            self.wb.move_sheet(self.wb.create_sheet(SHEET_FACTORIES, 0), offset=0)
            self._style_factories_header()
            for row_id, name in rows:
                ws2 = self.wb[SHEET_FACTORIES]
                ws2.append([row_id, name])
            self._save()

    def _load_workbook(self) -> None:
        self.wb = load_workbook(self.db_path)

    def _save(self) -> None:
        self.wb.save(self.db_path)
        logger.debug("Database saved")

    # ------------------------------------------------------------------
    # Sheet creation helpers
    # ------------------------------------------------------------------

    def _apply_header_style(self, cell) -> None:
        cell.font = Font(bold=True, color=HEADER_FONT_COLOR, size=11)
        cell.fill = PatternFill("solid", fgColor=HEADER_STYLE_FILL)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        thin = Side(style="thin", color="334155")
        cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)

    def _set_column_widths(self, ws, widths: dict) -> None:
        for col, width in widths.items():
            ws.column_dimensions[col].width = width

    def _style_factories_header(self) -> None:
        ws = self.wb[SHEET_FACTORIES]
        headers = ["Row ID", "Factory Name"]
        for i, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=i, value=h)
            self._apply_header_style(cell)
        self._set_column_widths(ws, {"A": 10, "B": 32})

    def _create_factories_sheet(self) -> None:
        self.wb.create_sheet(SHEET_FACTORIES)
        self._style_factories_header()

    def _create_categories_sheet(self) -> None:
        ws = self.wb.create_sheet(SHEET_CATEGORIES)
        headers = ["Row ID", "Category Name"]
        for i, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=i, value=h)
            self._apply_header_style(cell)
        self._set_column_widths(ws, {"A": 10, "B": 30})

    def _create_colors_sheet(self) -> None:
        ws = self.wb.create_sheet(SHEET_COLORS)
        headers = ["Row ID", "Color Name"]
        for i, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=i, value=h)
            self._apply_header_style(cell)
        self._set_column_widths(ws, {"A": 10, "B": 30})

    def _create_sizes_sheet(self) -> None:
        ws = self.wb.create_sheet(SHEET_SIZES)
        headers = ["Row ID", "Size Name"]
        for i, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=i, value=h)
            self._apply_header_style(cell)
        self._set_column_widths(ws, {"A": 10, "B": 20})

    def _create_products_sheet(self) -> None:
        ws = self.wb.create_sheet(SHEET_PRODUCTS)
        headers = ["Barcode", "Factory", "Factory Code", "Category", "Color", "Size", "Creation Date"]
        for i, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=i, value=h)
            self._apply_header_style(cell)
        self._set_column_widths(ws, {"A": 20, "B": 25, "C": 14, "D": 20, "E": 15, "F": 10, "G": 20})

    # ------------------------------------------------------------------
    # Generic helpers
    # ------------------------------------------------------------------

    def _get_next_row_id(self, sheet_name: str) -> int:
        ws = self.wb[sheet_name]
        max_row = ws.max_row
        if max_row <= 1:
            return 1
        ids = []
        for row in ws.iter_rows(min_row=2, max_col=1, values_only=True):
            if row[0] is not None:
                ids.append(int(row[0]))
        return max(ids) + 1 if ids else 1

    def _reload(self) -> None:
        self._load_workbook()

    # ------------------------------------------------------------------
    # FACTORIES CRUD  (Row ID + Factory Name only)
    # ------------------------------------------------------------------

    def get_all_factories(self) -> list[dict]:
        self._reload()
        ws = self.wb[SHEET_FACTORIES]
        factories = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is not None:
                factories.append({"row_id": row[0], "name": row[1]})
        return factories

    def add_factory(self, name: str) -> tuple[bool, str]:
        self._reload()
        name = name.strip()
        if not name:
            return False, "Factory name cannot be empty."
        for f in self.get_all_factories():
            if str(f["name"]).strip().lower() == name.lower():
                return False, "Factory name already exists."
        ws = self.wb[SHEET_FACTORIES]
        row_id = self._get_next_row_id(SHEET_FACTORIES)
        ws.append([row_id, name])
        self._save()
        return True, f"Factory '{name}' added successfully."

    def update_factory(self, row_id: int, name: str) -> tuple[bool, str]:
        self._reload()
        name = name.strip()
        if not name:
            return False, "Factory name cannot be empty."
        for f in self.get_all_factories():
            if f["row_id"] != row_id and str(f["name"]).strip().lower() == name.lower():
                return False, "Factory name already exists."
        ws = self.wb[SHEET_FACTORIES]
        for row in ws.iter_rows(min_row=2):
            if row[0].value == row_id:
                row[1].value = name
                self._save()
                return True, "Factory updated successfully."
        return False, "Factory not found."

    def delete_factory(self, row_id: int) -> tuple[bool, str]:
        self._reload()
        ws = self.wb[SHEET_FACTORIES]
        for i, row in enumerate(ws.iter_rows(min_row=2), start=2):
            if row[0].value == row_id:
                ws.delete_rows(i)
                self._save()
                return True, "Factory deleted successfully."
        return False, "Factory not found."

    def get_factory_by_id(self, row_id: int) -> Optional[dict]:
        for f in self.get_all_factories():
            if f["row_id"] == row_id:
                return f
        return None

    def get_factory_by_name(self, name: str) -> Optional[dict]:
        for f in self.get_all_factories():
            if str(f["name"]).strip().lower() == name.strip().lower():
                return f
        return None

    # ------------------------------------------------------------------
    # CATEGORIES CRUD
    # ------------------------------------------------------------------

    def get_all_categories(self) -> list[dict]:
        self._reload()
        ws = self.wb[SHEET_CATEGORIES]
        cats = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is not None:
                cats.append({"row_id": row[0], "name": row[1]})
        return cats

    def add_category(self, name: str) -> tuple[bool, str]:
        self._reload()
        for c in self.get_all_categories():
            if c["name"].strip().lower() == name.strip().lower():
                return False, "Category already exists."
        ws = self.wb[SHEET_CATEGORIES]
        row_id = self._get_next_row_id(SHEET_CATEGORIES)
        ws.append([row_id, name.strip()])
        self._save()
        return True, f"Category '{name}' added successfully."

    def update_category(self, row_id: int, name: str) -> tuple[bool, str]:
        self._reload()
        for c in self.get_all_categories():
            if c["row_id"] != row_id and c["name"].strip().lower() == name.strip().lower():
                return False, "Category already exists."
        ws = self.wb[SHEET_CATEGORIES]
        for row in ws.iter_rows(min_row=2):
            if row[0].value == row_id:
                row[1].value = name.strip()
                self._save()
                return True, "Category updated successfully."
        return False, "Category not found."

    def delete_category(self, row_id: int) -> tuple[bool, str]:
        self._reload()
        ws = self.wb[SHEET_CATEGORIES]
        for i, row in enumerate(ws.iter_rows(min_row=2), start=2):
            if row[0].value == row_id:
                ws.delete_rows(i)
                self._save()
                return True, "Category deleted successfully."
        return False, "Category not found."

    def get_category_row_by_name(self, name: str) -> Optional[int]:
        self._reload()
        ws = self.wb[SHEET_CATEGORIES]
        for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=1):
            if row[1] and row[1].strip().lower() == name.strip().lower():
                return i
        return None

    # ------------------------------------------------------------------
    # COLORS CRUD
    # ------------------------------------------------------------------

    def get_all_colors(self) -> list[dict]:
        self._reload()
        ws = self.wb[SHEET_COLORS]
        colors = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is not None:
                colors.append({"row_id": row[0], "name": row[1]})
        return colors

    def add_color(self, name: str) -> tuple[bool, str]:
        self._reload()
        for c in self.get_all_colors():
            if c["name"].strip().lower() == name.strip().lower():
                return False, "Color already exists."
        ws = self.wb[SHEET_COLORS]
        row_id = self._get_next_row_id(SHEET_COLORS)
        ws.append([row_id, name.strip()])
        self._save()
        return True, f"Color '{name}' added successfully."

    def update_color(self, row_id: int, name: str) -> tuple[bool, str]:
        self._reload()
        for c in self.get_all_colors():
            if c["row_id"] != row_id and c["name"].strip().lower() == name.strip().lower():
                return False, "Color already exists."
        ws = self.wb[SHEET_COLORS]
        for row in ws.iter_rows(min_row=2):
            if row[0].value == row_id:
                row[1].value = name.strip()
                self._save()
                return True, "Color updated successfully."
        return False, "Color not found."

    def delete_color(self, row_id: int) -> tuple[bool, str]:
        self._reload()
        ws = self.wb[SHEET_COLORS]
        for i, row in enumerate(ws.iter_rows(min_row=2), start=2):
            if row[0].value == row_id:
                ws.delete_rows(i)
                self._save()
                return True, "Color deleted successfully."
        return False, "Color not found."

    def get_color_row_by_name(self, name: str) -> Optional[int]:
        self._reload()
        ws = self.wb[SHEET_COLORS]
        for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=1):
            if row[1] and row[1].strip().lower() == name.strip().lower():
                return i
        return None

    # ------------------------------------------------------------------
    # SIZES CRUD
    # ------------------------------------------------------------------

    def get_all_sizes(self) -> list[dict]:
        self._reload()
        ws = self.wb[SHEET_SIZES]
        sizes = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is not None:
                sizes.append({"row_id": row[0], "name": row[1]})
        return sizes

    def add_size(self, name: str) -> tuple[bool, str]:
        self._reload()
        for s in self.get_all_sizes():
            if s["name"].strip().lower() == name.strip().lower():
                return False, "Size already exists."
        ws = self.wb[SHEET_SIZES]
        row_id = self._get_next_row_id(SHEET_SIZES)
        ws.append([row_id, name.strip()])
        self._save()
        return True, f"Size '{name}' added successfully."

    def update_size(self, row_id: int, name: str) -> tuple[bool, str]:
        self._reload()
        for s in self.get_all_sizes():
            if s["row_id"] != row_id and s["name"].strip().lower() == name.strip().lower():
                return False, "Size already exists."
        ws = self.wb[SHEET_SIZES]
        for row in ws.iter_rows(min_row=2):
            if row[0].value == row_id:
                row[1].value = name.strip()
                self._save()
                return True, "Size updated successfully."
        return False, "Size not found."

    def delete_size(self, row_id: int) -> tuple[bool, str]:
        self._reload()
        ws = self.wb[SHEET_SIZES]
        for i, row in enumerate(ws.iter_rows(min_row=2), start=2):
            if row[0].value == row_id:
                ws.delete_rows(i)
                self._save()
                return True, "Size deleted successfully."
        return False, "Size not found."

    def get_size_row_by_name(self, name: str) -> Optional[int]:
        self._reload()
        ws = self.wb[SHEET_SIZES]
        for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=1):
            if row[1] and row[1].strip().lower() == name.strip().lower():
                return i
        return None

    # ------------------------------------------------------------------
    # PRODUCTS
    # ------------------------------------------------------------------

    def get_all_products(self) -> list[dict]:
        self._reload()
        ws = self.wb[SHEET_PRODUCTS]
        products = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is not None:
                products.append({
                    "barcode": str(row[0]),
                    "factory": row[1],
                    "factory_code": row[2],
                    "category": row[3],
                    "color": row[4],
                    "size": row[5],
                    "date": row[6],
                })
        return products

    def save_product(self, barcode: str, factory: str, factory_code: str,
                      category: str, color: str, size: str) -> tuple[bool, str]:
        self._reload()
        ws = self.wb[SHEET_PRODUCTS]
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is not None and str(row[0]) == str(barcode):
                return False, "Barcode already exists in database."
        date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ws.append([barcode, factory, factory_code, category, color, size, date_str])
        self._save()
        return True, "Product saved successfully."

    def search_by_barcode(self, barcode: str) -> Optional[dict]:
        for p in self.get_all_products():
            if p["barcode"] == barcode.strip():
                return p
        return None

    def search_by_factory_name(self, name: str) -> list[dict]:
        return [p for p in self.get_all_products()
                if p["factory"] and p["factory"].strip().lower() == name.strip().lower()]

    def search_by_factory_row_id(self, row_id: str) -> list[dict]:
        """Search products by the factory's Row ID (Factory ID)."""
        try:
            rid = int(str(row_id).strip())
        except ValueError:
            return []
        factory = self.get_factory_by_id(rid)
        if factory is None:
            return []
        return self.search_by_factory_name(factory["name"])

    def search_by_details(self, factory: str, category: str, color: str, size: str) -> Optional[str]:
        """Return barcode for exact product match."""
        for p in self.get_all_products():
            if (p["factory"].strip().lower() == factory.strip().lower()
                    and p["category"].strip().lower() == category.strip().lower()
                    and p["color"].strip().lower() == color.strip().lower()
                    and p["size"].strip().lower() == size.strip().lower()):
                return p["barcode"]
        return None

    # ------------------------------------------------------------------
    # BARCODE GENERATION
    # ------------------------------------------------------------------

    def generate_barcode_number(self, factory_name: str, factory_code: str,
                                 category_name: str, color_name: str,
                                 size_name: str) -> tuple[Optional[str], str]:
        """
        Generate barcode number.

        Formula:
            Barcode = FactoryCode (manual input) + FactoryRowID
                      + CategoryRow + ColorRow + SizeRow

        Args:
            factory_name: Selected factory name (used to look up its Row ID)
            factory_code: Manually entered factory code (e.g. "205")
            category_name: Selected category name
            color_name: Selected color name
            size_name: Selected size name

        Returns:
            (barcode_string, message) or (None, error_message)
        """
        factory_code = str(factory_code).strip()
        if not factory_code:
            return None, "Factory code is required."
        if not factory_code.isalnum():
            return None, "Factory code must contain only letters and numbers."

        factory = self.get_factory_by_name(factory_name)
        if not factory:
            return None, "Factory not found."

        cat_row = self.get_category_row_by_name(category_name)
        if cat_row is None:
            return None, "Category not found."

        col_row = self.get_color_row_by_name(color_name)
        if col_row is None:
            return None, "Color not found."

        sz_row = self.get_size_row_by_name(size_name)
        if sz_row is None:
            return None, "Size not found."

        factory_row = str(factory["row_id"])
        barcode = f"{factory_code}{factory_row}{cat_row}{col_row}{sz_row}"
        return barcode, "OK"

    # ------------------------------------------------------------------
    # BACKUP & RESTORE
    # ------------------------------------------------------------------

    def create_backup(self, backup_dir: str) -> tuple[bool, str]:
        """Create a timestamped backup of the database."""
        try:
            Path(backup_dir).mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = Path(backup_dir) / f"Database_backup_{timestamp}.xlsx"
            shutil.copy2(self.db_path, backup_path)
            return True, f"Backup created: {backup_path}"
        except Exception as e:
            return False, f"Backup failed: {e}"

    def restore_backup(self, backup_path: str) -> tuple[bool, str]:
        """Restore database from backup file."""
        try:
            load_workbook(backup_path)
            shutil.copy2(backup_path, self.db_path)
            self._reload()
            return True, "Database restored successfully."
        except Exception as e:
            return False, f"Restore failed: {e}"

    def export_sheet_to_excel(self, sheet_name: str, export_path: str) -> tuple[bool, str]:
        """Export a specific sheet to a new Excel file."""
        try:
            self._reload()
            new_wb = Workbook()
            new_ws = new_wb.active
            new_ws.title = sheet_name
            src_ws = self.wb[sheet_name]
            for row in src_ws.iter_rows(values_only=True):
                new_ws.append(list(row))
            new_wb.save(export_path)
            return True, f"Exported to {export_path}"
        except Exception as e:
            return False, f"Export failed: {e}"

    def search_by_sq(self, sq: str) -> list[dict]:
        """Search products by SQ string (factory_code-factory-category-color-size)."""
        sq = sq.strip().lower()
        results = []
        for p in self.get_all_products():
            fc   = str(p.get("factory_code", "") or "").strip()
            fac  = str(p.get("factory", "")       or "").strip()
            cat  = str(p.get("category", "")      or "").strip()
            col  = str(p.get("color", "")         or "").strip()
            sz   = str(p.get("size", "")          or "").strip()
            built_sq = f"{fc}-{fac}-{cat}-{col}-{sz}".lower()
            if sq in built_sq or built_sq == sq:
                results.append(p)
        return results
