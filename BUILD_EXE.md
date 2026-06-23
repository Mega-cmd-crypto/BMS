# Building the .exe

## Prerequisites
```
pip install -r requirements.txt
```

## Build single-file executable
```
pyinstaller build_exe.spec
```

The output will be at: `dist/BarcodeManagementSystem.exe`

## Important – Data Persistence
The database (`Database.xlsx`), user auth (`data/auth.json`), logs and backups
are stored **beside the .exe**, NOT inside it.

When you copy the .exe to another machine, the folders are created automatically
on first launch. Data is NEVER lost unless you manually delete the files.

**Recommended deployment structure:**
```
C:\BarcodeApp\
  BarcodeManagementSystem.exe   ← the exe
  Database.xlsx                 ← auto-created on first launch
  data\
    auth.json                   ← user credentials
  logs\
    bms.log
  backups\
```

To move to another computer: copy the entire `C:\BarcodeApp\` folder.

## Running from source (no build needed)
```
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
python main.py
```

## Default login
- Username: `admin`
- Password: `P@ssw0rd`
