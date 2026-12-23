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


def _format_nama_barang(item: dict[str, Any]) -> str:
    nama = str(item.get("nama", "Barang")).strip()
    ukuran = str(item.get("ukuran", "")).strip()
    return f"{nama} ({ukuran})" if ukuran else nama


def _stock_warning(stok: int) -> str:
    if stok == 0:
        return "\nCatatan: stok sudah habis (0), segera restok."
    if stok <= LOW_STOCK_THRESHOLD:
        return f"\nCatatan: stok menipis (batas <= {LOW_STOCK_THRESHOLD})."
    return ""


def apply_tambah_stok(user_id: int | None, text: str | None) -> str:
    if not is_admin(user_id):
        return "Maaf, perintah /tambah_stok hanya dapat digunakan oleh admin terdaftar."

    parsed = parse_tambah_stok_args(text)
    if not parsed.ok or not parsed.data:
        return parsed.error or "Input tidak valid."

    item_id = parsed.data["item_id"]
    jumlah = parsed.data["jumlah"]

    barang = load_barang()
    item = find_barang_by_id(barang, item_id)
    if item is None:
        return f"Barang dengan ID {item_id} tidak ditemukan di data stok."

    stok_lama = int(item.get("stok", 0))
    stok_baru = stok_lama + jumlah
    item["stok"] = stok_baru

    if not save_barang(barang):
        return "Gagal menyimpan perubahan stok. Silakan coba lagi."

    label = _format_nama_barang(item)
    return (
        f"Stok berhasil ditambah.\n"
        f"- Barang: {label} [ID {item_id}]\n"
        f"- Perubahan: +{jumlah} ({stok_lama} -> {stok_baru})"
    )


def apply_update_stok(user_id: int | None, text: str | None) -> str:
    if not is_admin(user_id):
        return "Maaf, perintah /update_stok hanya dapat digunakan oleh admin terdaftar."

    parsed = parse_update_stok_args(text)
    if not parsed.ok or not parsed.data:
        return parsed.error or "Input tidak valid."

    item_id = parsed.data["item_id"]
    laku = parsed.data["laku"]
    channel = parsed.data["channel"]

    barang = load_barang()
    item = find_barang_by_id(barang, item_id)
    if item is None:
        return f"Barang dengan ID {item_id} tidak ditemukan di data stok."

    stok_lama = int(item.get("stok", 0))
    if laku > stok_lama:
        label = _format_nama_barang(item)
        return (
            f"Stok tidak mencukupi untuk mencatat laku {laku} unit.\n"
            f"- Barang: {label} [ID {item_id}]\n"
            f"- Stok tersedia: {stok_lama}"
        )

    stok_baru = stok_lama - laku
    item["stok"] = stok_baru

    if not save_barang(barang):
        return "Gagal menyimpan perubahan stok. Silakan coba lagi."

    label = _format_nama_barang(item)
    warning = _stock_warning(stok_baru)
    return (
        f"Catatan laku berhasil disimpan.\n"
        f"- Barang: {label} [ID {item_id}]\n"
        f"- Kanal: {channel}\n"
        f"- Terjual: {laku} ({stok_lama} -> {stok_baru}){warning}"
    )

def build_laporan(user_id: int | None, text: str | None = None) -> str:
    if not is_admin(user_id):
        return "Maaf, perintah /laporan hanya dapat digunakan oleh admin terdaftar."

    parsed = parse_laporan_args(text)
    if not parsed.ok or not parsed.data:
        return parsed.error or "Format /laporan tidak valid."

    threshold = int(parsed.data["threshold"])
    barang = load_barang()
    if not barang:
        return "Belum ada data stok barang untuk direkap."

    total_jenis = len(barang)
    total_unit = 0
    total_nilai_toko = 0
    menipis: list[str] = []
    habis: list[str] = []

    for item in barang:
        stok = int(item.get("stok", 0))
        harga_toko = int(item.get("harga_toko", 0))
        item_id = item.get("id", "?")
        label = _format_nama_barang(item)

        total_unit += stok
        total_nilai_toko += stok * harga_toko

        if stok == 0:
            habis.append(f"- {label} [ID {item_id}] (stok: 0)")
        elif stok <= threshold:
            menipis.append(f"- {label} [ID {item_id}] (stok: {stok})")

    lines = [
        "Laporan Stok Toko Pramuka",
        f"- Jumlah jenis barang: {total_jenis}",
        f"- Total unit stok: {total_unit}",
        f"- Estimasi nilai (harga toko): Rp {total_nilai_toko:,}".replace(",", "."),
    ]

    if habis:
        lines.append("\nStok Habis (0):")
        lines.extend(habis)

    if menipis:
        lines.append(f"\nStok Menipis (<= {threshold}):")
        lines.extend(menipis)

    if not habis and not menipis:
        lines.append(f"\nStatus: semua barang aman (di atas {threshold} unit).")

    return "\n".join(lines)

def register_admin_handlers(bot: Any) -> None:
    @bot.message_handler(commands=["tambah_stok"])
    def handle_tambah_stok(message: Any) -> None:
        user_id = getattr(getattr(message, "from_user", None), "id", None)
        text = getattr(message, "text", "")
        reply = apply_tambah_stok(user_id, text)
        bot.reply_to(message, reply)

    @bot.message_handler(commands=["update_stok"])
    def handle_update_stok(message: Any) -> None:
        user_id = getattr(getattr(message, "from_user", None), "id", None)
        text = getattr(message, "text", "")
        reply = apply_update_stok(user_id, text)
        bot.reply_to(message, reply)

    @bot.message_handler(commands=["laporan"])
    def handle_laporan(message: Any) -> None:
        user_id = getattr(getattr(message, "from_user", None), "id", None)
        text = getattr(message, "text", "")
        reply = build_laporan(user_id, text)
        bot.reply_to(message, reply)
