"""auth_manager.py – Secure authentication with configurable storage path"""

import hashlib, hmac, os, json, logging
from datetime import datetime
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

DEFAULT_ADMIN = {"username": "admin", "password": "P@ssw0rd", "role": "Administrator"}
ROLES = ["Administrator", "Manager", "Warehouse Employee", "Data Entry Employee", "Viewer"]


def _hash_password(password: str, salt: Optional[str] = None) -> tuple[str, str]:
    if salt is None:
        salt = os.urandom(32).hex()
    key = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 260_000)
    return key.hex(), salt


def _verify_password(password: str, stored_hash: str, salt: str) -> bool:
    key, _ = _hash_password(password, salt)
    return hmac.compare_digest(key, stored_hash)


class AuthManager:
    def __init__(self, users_file: str = ""):
        if users_file:
            self._file = Path(users_file)
        else:
            # Fallback: beside this module's parent
            self._file = Path(__file__).parent.parent / "data" / "auth.json"
        self._file.parent.mkdir(parents=True, exist_ok=True)
        self._users: dict = {}

    def initialize(self) -> None:
        if self._file.exists():
            try:
                with open(self._file, "r", encoding="utf-8") as f:
                    self._users = json.load(f)
                logger.info("Auth loaded from %s", self._file)
                return
            except Exception as e:
                logger.warning("Auth file corrupt, resetting: %s", e)
        # Create default admin
        h, s = _hash_password(DEFAULT_ADMIN["password"])
        self._users = {
            "admin": {
                "username": "admin",
                "password_hash": h,
                "salt": s,
                "role": "Administrator",
                "created": datetime.now().isoformat(),
                "last_login": None,
            }
        }
        self._save()
        logger.info("Default admin account created")

    def _save(self) -> None:
        with open(self._file, "w", encoding="utf-8") as f:
            json.dump(self._users, f, indent=2, ensure_ascii=False)

    def login(self, username: str, password: str) -> tuple[bool, str]:
        user = self._users.get(username.lower())
        if not user:
            return False, "Invalid username or password."
        if not _verify_password(password, user["password_hash"], user["salt"]):
            return False, "Invalid username or password."
        user["last_login"] = datetime.now().isoformat()
        self._save()
        return True, "OK"

    def get_user(self, username: str) -> Optional[dict]:
        return self._users.get(username.lower())

    def change_password(self, username: str, current_pw: str, new_pw: str) -> tuple[bool, str]:
        user = self._users.get(username.lower())
        if not user:
            return False, "User not found."
        if not _verify_password(current_pw, user["password_hash"], user["salt"]):
            return False, "Current password is incorrect."
        if len(new_pw) < 8:
            return False, "Password must be at least 8 characters."
        import re
        if not re.search(r'[A-Z]', new_pw):
            return False, "Password needs at least 1 uppercase letter."
        if not re.search(r'[a-z]', new_pw):
            return False, "Password needs at least 1 lowercase letter."
        if not re.search(r'\d', new_pw):
            return False, "Password needs at least 1 number."
        if not re.search(r'[^A-Za-z0-9]', new_pw):
            return False, "Password needs at least 1 special character."
        h, s = _hash_password(new_pw)
        user["password_hash"] = h; user["salt"] = s
        self._save()
        return True, "Password changed successfully."

    def change_username(self, old_name: str, new_name: str) -> tuple[bool, str]:
        new_name = new_name.strip().lower()
        if not new_name:
            return False, "Username cannot be empty."
        if new_name in self._users:
            return False, "Username already taken."
        user = self._users.pop(old_name.lower(), None)
        if not user:
            return False, "User not found."
        user["username"] = new_name
        self._users[new_name] = user
        self._save()
        return True, "Username changed."
