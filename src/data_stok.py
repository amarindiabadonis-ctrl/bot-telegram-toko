"""Baca/simpan data stok, serta perintah /stok dan /harga."""
import json
import os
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


def cari_barang(kata_kunci=""):
    kata = kata_kunci.lower()
    return [b for b in baca_data() if kata in b["nama"].lower()]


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


async def stok(update, context):
    await update.message.reply_text(teks_stok(" ".join(context.args)))


async def harga(update, context):
    await update.message.reply_text(teks_harga(" ".join(context.args)))
