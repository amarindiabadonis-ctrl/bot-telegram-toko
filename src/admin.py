from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

load_dotenv()

VALID_CHANNELS = ("toko", "wa", "marketplace")
LOW_STOCK_THRESHOLD = 3
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "stok.json"

try:
    from src.data_stok import baca_data as _external_baca_data
    from src.data_stok import simpan_data as _external_simpan_data
except ImportError:
    _external_baca_data = None
    _external_simpan_data = None


def get_admin_ids() -> set[int]:
    raw = os.getenv("ADMIN_IDS", "")
    admin_ids: set[int] = set()
    for part in raw.split(","):
        cleaned = part.strip()
        if cleaned.isdigit():
            admin_ids.add(int(cleaned))
    return admin_ids


def is_admin(user_id: int | None) -> bool:
    if user_id is None:
        return False
    return user_id in get_admin_ids()


def load_barang() -> list[dict[str, Any]]:
    if callable(_external_baca_data):
        data = _external_baca_data()
        return list(data) if isinstance(data, list) else []

    if not DATA_PATH.exists():
        return []

    try:
        payload = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []

    barang = payload.get("barang", []) if isinstance(payload, dict) else []
    return list(barang) if isinstance(barang, list) else []


def save_barang(barang: list[dict[str, Any]]) -> bool:
    if callable(_external_simpan_data):
        try:
            _external_simpan_data(barang)
            return True
        except Exception:
            return False

    try:
        DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = DATA_PATH.with_suffix(".json.tmp")
        payload = {"barang": barang}
        tmp_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        os.replace(tmp_path, DATA_PATH)
        return True
    except OSError:
        return False


def find_barang_by_id(barang: list[dict[str, Any]], item_id: int) -> dict[str, Any] | None:
    for item in barang:
        try:
            if int(item.get("id", -1)) == item_id:
                return item
        except (TypeError, ValueError):
            continue
    return None
