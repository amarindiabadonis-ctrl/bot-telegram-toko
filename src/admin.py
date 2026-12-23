from __future__ import annotations

from dataclasses import dataclass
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


@dataclass(frozen=True)
class ParseResult:
    ok: bool
    data: dict[str, Any] | None = None
    error: str | None = None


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


def _tokenize_args(text: str | None) -> list[str]:
    if not text:
        return []
    parts = text.strip().split()
    if parts and parts[0].startswith("/"):
        return parts[1:]
    return parts


def parse_tambah_stok_args(text: str | None) -> ParseResult:
    args = _tokenize_args(text)
    if len(args) != 2:
        return ParseResult(
            ok=False,
            error="Format salah. Gunakan: /tambah_stok <id> <jumlah> (contoh: /tambah_stok 1 10).",
        )

    raw_id, raw_jumlah = args
    if not raw_id.isdigit() or int(raw_id) <= 0:
        return ParseResult(ok=False, error="ID barang harus berupa angka bulat positif (contoh: 1).")

    if not raw_jumlah.isdigit() or int(raw_jumlah) <= 0:
        return ParseResult(ok=False, error="Jumlah tambah stok harus lebih dari 0.")

    return ParseResult(
        ok=True,
        data={"item_id": int(raw_id), "jumlah": int(raw_jumlah)},
    )


def parse_update_stok_args(text: str | None) -> ParseResult:
    args = _tokenize_args(text)
    if len(args) not in (2, 3):
        return ParseResult(
            ok=False,
            error=(
                "Format salah. Gunakan: /update_stok <id> <laku> [toko|wa|marketplace] "
                "(contoh: /update_stok 2 3 wa)."
            ),
        )

    raw_id, raw_laku = args[0], args[1]
    if not raw_id.isdigit() or int(raw_id) <= 0:
        return ParseResult(ok=False, error="ID barang harus berupa angka bulat positif (contoh: 2).")

    if not raw_laku.isdigit():
        return ParseResult(ok=False, error="Jumlah laku harus berupa angka bulat 0 atau lebih.")

    channel = "toko"
    if len(args) == 3:
        channel = args[2].strip().lower()
        if channel not in VALID_CHANNELS:
            allowed = ", ".join(VALID_CHANNELS)
            return ParseResult(
                ok=False,
                error=f"Kanal tidak dikenal. Pilih salah satu: {allowed}.",
            )

    return ParseResult(
        ok=True,
        data={
            "item_id": int(raw_id),
            "laku": int(raw_laku),
            "channel": channel,
        },
    )


def parse_laporan_args(text: str | None) -> ParseResult:
    args = _tokenize_args(text)
    if len(args) == 0:
        return ParseResult(ok=True, data={"threshold": LOW_STOCK_THRESHOLD})

    if len(args) != 1 or not args[0].isdigit():
        return ParseResult(
            ok=False,
            error="Format salah. Gunakan: /laporan [batas_menipis] (contoh: /laporan 3).",
        )

    return ParseResult(ok=True, data={"threshold": int(args[0])})
