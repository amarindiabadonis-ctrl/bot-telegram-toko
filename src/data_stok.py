"""Baca/simpan data stok, serta perintah /stok dan /harga."""
import json
import os
from html import escape
from pathlib import Path

FILE_STOK = Path(__file__).resolve().parent.parent / "data" / "stok.json"


def baca_data():
    """Kembalikan daftar barang. Daftar kosong jika file hilang atau rusak."""
    try:
        with open(FILE_STOK, encoding="utf-8") as f:
            return json.load(f)["barang"]
    except (FileNotFoundError, json.JSONDecodeError, KeyError, TypeError):
        return []


def simpan_data(barang):
    """Simpan lewat file sementara agar data lama tidak rusak jika gagal."""
    sementara = FILE_STOK.with_suffix(".tmp")
    with open(sementara, "w", encoding="utf-8") as f:
        json.dump({"barang": barang}, f, indent=2, ensure_ascii=False)
    os.replace(sementara, FILE_STOK)


def rupiah(angka):
    return "Rp" + f"{angka:,}".replace(",", ".")


def barang_valid(b):
    """Cek kelengkapan dan tipe kolom satu barang."""
    if not isinstance(b, dict):
        return False
    teks_ok = all(isinstance(b.get(k), str) for k in ("nama", "ukuran"))
    angka_ok = all(
        type(b.get(k)) is int and b[k] >= 0
        for k in ("id", "harga_toko", "harga_marketplace", "stok")
    )
    return teks_ok and angka_ok


def cari_barang(kata_kunci=""):
    kata = kata_kunci.lower()
    data = baca_data()
    if not isinstance(data, list):
        return []
    return [b for b in data if barang_valid(b) and kata in b["nama"].lower()]


def teks_stok(kata_kunci=""):
    hasil = cari_barang(kata_kunci)
    if not hasil:
        return "Maaf, barang tidak ditemukan atau data belum tersedia."
    return "\n".join(
        f"{b['id']}. {b['nama']} ({b['ukuran']}): "
        + (f"{b['stok']} pcs" if b["stok"] > 0 else "habis")
        for b in hasil
    )


def teks_harga(kata_kunci=""):
    hasil = cari_barang(kata_kunci)
    if not hasil:
        return "Maaf, barang tidak ditemukan atau data belum tersedia."
    return "\n\n".join(
        f"{b['nama']} ({b['ukuran']})\n"
        f"Toko: {rupiah(b['harga_toko'])}\n"
        f"Marketplace: {rupiah(b['harga_marketplace'])}"
        for b in hasil
    )


def register_stok_handlers(bot):
    """Daftarkan /stok dan /harga ke bot pyTelegramBotAPI."""

    def kata_kunci(message):
        bagian = message.text.split(maxsplit=1)
        return bagian[1] if len(bagian) > 1 else ""

    @bot.message_handler(commands=["stok"])
    def stok(message):
        teks = escape(teks_stok(kata_kunci(message)))
        bot.reply_to(message, teks, parse_mode="HTML")

    @bot.message_handler(commands=["harga"])
    def harga(message):
        teks = escape(teks_harga(kata_kunci(message)))
        bot.reply_to(message, teks, parse_mode="HTML")
