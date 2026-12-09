"""Small JSON persistence layer for the learning version of ModelBay."""

import json
import os
import tempfile
from pathlib import Path
from threading import RLock
from typing import Any

from app.core.config import CART_FILE, PRODUCTS_FILE

# A lock prevents simultaneous requests in this Python process from overwriting
# each other's cart changes. This is not a substitute for a database in production.
_store_lock = RLock()


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def _write_json(path: Path, data: Any) -> None:
    """Write to a temporary file, then replace the original to avoid partial JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_name = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=path.parent, delete=False
        ) as temp_file:
            json.dump(data, temp_file, indent=2, ensure_ascii=False)
            temp_file.write("\n")
            temp_name = temp_file.name
        os.replace(temp_name, path)
    finally:
        if temp_name and os.path.exists(temp_name):
            os.unlink(temp_name)


def get_products() -> list[dict]:
    with _store_lock:
        return _read_json(PRODUCTS_FILE, [])


def get_product(product_id: str) -> dict | None:
    return next((p for p in get_products() if p["id"] == product_id), None)


def get_cart_data() -> dict:
    with _store_lock:
        return _read_json(CART_FILE, {})


def save_cart_data(data: dict) -> None:
    with _store_lock:
        _write_json(CART_FILE, data)


def modify_cart_data(mutator) -> Any:
    """Run a cart read-modify-write operation under one process lock."""
    with _store_lock:
        data = _read_json(CART_FILE, {})
        result = mutator(data)
        _write_json(CART_FILE, data)
        return result
