# 📦 Barcode Management System

A modern, enterprise-grade desktop application for e-commerce barcode management — built with Python 3 and PyQt6, featuring a dark Notion/Linear-inspired UI, secure login, and an Excel-based database.

---

## ✨ Features

- **🔐 Secure Login** — Password hashing (PBKDF2-HMAC-SHA256), show/hide password, remember me
- **👤 Profile Page** — View account details, change username, change password with strength meter
- **🏠 Home Tab** — Barcode generator + 4 search modes (Barcode, Factory Name, Factory ID, Product Details)
- **🏭 Factory Management** — Add/Edit/Delete factories (Row ID + Name only)
- **📂 Category / 🎨 Color / 📏 Size Management** — Full CRUD with duplicate prevention
- **🔖 Barcode Generation** — Manual factory-code entry + automatic formula-based barcode
- **🖼️ Inline Barcode Preview** — Barcode image automatically shown next to product details on search
- **💾 Export & Print** — Export barcode as PNG, print directly
- **📊 Excel Database** — All data stored in `Database.xlsx`, no external DB required
- **🌙 Modern Dark UI** — Sidebar navigation, toast notifications, enterprise styling
- **💾 Backup & Restore** — One-click database backup/restore
- **📝 Logging** — All activity logged to `logs/bms.log`

---

## 🆕 What's New in v1.1

1. **Factories simplified** — the Factories tab now manages only **Row ID + Factory Name**. The old "Factory Code" column has been removed from the Factories sheet.
2. **Manual Factory Code at generation time** — on the Home tab's "Generate Barcode" panel, you now type in the **Factory Code** yourself each time you generate a barcode. This code is combined with the factory's Row ID + category/color/size rows to build the barcode, and is also saved per-product in the Products sheet.
3. **Inline barcode image in search results** — when you search by Barcode or Product Details, the barcode image now renders automatically right next to the product details card — no extra clicks needed.
4. **"Factory ID" search** — searching by Factory ID now uses the Factory's Row ID (shown in the Factories tab) instead of a stored code.

---

## 🚀 Installation

### Requirements
- Python 3.10+
- Windows 10/11, macOS 12+, or Linux (Ubuntu 20.04+)

### Quick Start

```bash
# 1. Extract the project
cd BarcodeManagementSystem

# 2. Create a virtual environment
python -m venv venv

# 3. Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the application
python main.py
```

### Default Login

| Field    | Value       |
|----------|-------------|
| Username | `admin`     |
| Password | `P@ssw0rd`  |

Change this immediately after first login via the Profile page.

---

## 📁 Folder Structure

```
BarcodeManagementSystem/
│
├── src/
│   ├── __init__.py
│   ├── auth_manager.py       # Login, hashing, sessions
│   ├── login_window.py       # Login screen
│   ├── main_window.py        # Sidebar shell + page routing
│   ├── home_tab.py            # Search + barcode generator
│   ├── management_tabs.py     # Factory/Category/Color/Size tabs
│   ├── profile_page.py        # Profile & security settings
│   ├── database_manager.py    # Excel CRUD + barcode logic
│   ├── barcode_generator.py    # PNG barcode image generation
│   ├── styles.py               # Dark enterprise theme
│   ├── widgets.py               # Toasts, tables, dialogs
│   └── logger.py
│
├── assets/icons/
├── docs/
│   ├── User_Manual.pdf / .docx
│   ├── Technical_Documentation.pdf / .docx
│   └── Installation_Guide.pdf / .docx
│
├── data/
│   └── users.json              # Hashed credentials (auto-created)
├── logs/                        # Auto-created
├── backups/                     # Auto-created
│
├── Database.xlsx                # Excel database (auto-created)
├── main.py
├── setup.py
├── requirements.txt
└── README.md
```

---

## 🗃️ Database Structure

`Database.xlsx` contains 5 sheets:

| Sheet | Columns |
|-------|---------|
| Factories | Row ID, Factory Name |
| Categories | Row ID, Category Name |
| Colors | Row ID, Color Name |
| Sizes | Row ID, Size Name |
| Products | Barcode, Factory, Factory Code, Category, Color, Size, Creation Date |

### Barcode Formula

```
Barcode = FactoryCode (entered manually) + FactoryRowID + CategoryRow + ColorRow + SizeRow
```

**Example:**
- Factory Code (typed in): `205`
- Factory "Factory Alpha" Row ID: `1`
- Category "T-Shirt" Row: `1`
- Color "Red" Row: `1`
- Size "L" Row: `4`

→ **Barcode: `2051114`**

---

## 🖥️ Usage

### Generate a Barcode
1. Go to the **Home** tab
2. In the **Generate Barcode** panel, type the **Factory Code** manually
3. Select Factory, Category, Color, Size
4. Click **Generate Barcode**
5. The barcode number + image are displayed and saved automatically
6. Click **Export PNG** or **Print**

### Search by Barcode / Product Details
- Select **Barcode Number** or **Product Details** from the search dropdown
- The result card shows all product details **and** the barcode image side-by-side automatically

### Search by Factory Name / Factory ID
- **Factory Name**: lists all products for that factory
- **Factory ID**: enter the factory's Row ID (from the Factories tab) to list its products

---

## 🛠️ Technologies

| Technology | Purpose |
|-----------|---------|
| Python 3.10+ | Core language |
| PyQt6 | Desktop GUI framework |
| openpyxl | Excel database read/write |
| python-barcode | Barcode image generation |
| Pillow | Image processing fallback |
| pandas | Data export utilities |

---

## 📦 Build Executable (Windows)

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name BarcodeMS main.py
```

The `.exe` will be in the `dist/` folder.

---

## 📄 License

MIT License.

---

## 📬 Contact

**BMS Corp** — barcode-ms@bmscorp.com
