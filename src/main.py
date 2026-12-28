import os
import telebot
from dotenv import load_dotenv
from data_stok import teks_stok, teks_harga

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    nama_user = message.from_user.first_name
    teks = (
        f"Halo {nama_user}! 👋\n"
        "Selamat datang di Asisten Digital **Toko Tunas Muda** (Pramuka & Marketplace).\n\n"
        "Ketik /menu untuk melihat daftar perintah yang tersedia."
    )
    bot.reply_to(message, teks, parse_mode="Markdown")

@bot.message_handler(commands=['help'])
def send_help(message):
    teks = (
        "ℹ️ **Panduan Penggunaan Bot**\n\n"
        "• /start - Memulai bot\n"
        "• /menu - Menampilkan menu utama\n"
        "• /info - Alamat, jam buka, & kontak WA toko\n"
        "• /marketplace - Link Shopee & TikTok Shop resmi\n"
        "• /stok - Cek ketersediaan perlengkapan pramuka\n"
        "• /harga - Cek daftar harga toko & online"
    )
    bot.reply_to(message, teks, parse_mode="Markdown")

@bot.message_handler(commands=['menu'])
def send_menu(message):
    teks = (
        "📋 **MENU UTAMA TOKO TUNAS MUDA**\n\n"
        "🏪 /info — Alamat, jam buka & kontak WA\n"
        "🛒 /marketplace — Link Shopee & TikTok Shop\n"
        "📦 /stok — Cek stok perlengkapan pramuka\n"
        "💰 /harga — Cek daftar harga\n"
        "❓ /help — Bantuan penggunaan bot"
    )
    bot.reply_to(message, teks, parse_mode="Markdown")

@bot.message_handler(commands=['info'])
def send_info(message):
    teks = (
        "🏪 **INFORMASI TOKO TUNAS MUDA**\n\n"
        "📍 **Alamat:** Jl. Raya Boyolali-Semarang No.17, Dusun I, Randusari, Kec. Teras, Kab. Boyolali, Jawa Tengah\n"
        "⏰ **Jam Operasional:** Setiap Hari, 07.30 - 17.00 WIB\n"
        "📞 **WhatsApp Toko / Borongan:** 0878-3768-1831\n\n"
        "📌 **Catatan Penting:**\n"
        "• Melayani pembelian eceran maupun paket grosir/kodi untuk sekolah & gugus depan.\n"
        "• Wajib melampirkan **video unboxing** apabila terdapat kendala pada paket pesanan."
    )
    bot.reply_to(message, teks, parse_mode="Markdown")

@bot.message_handler(commands=['marketplace'])
def send_marketplace(message):
    teks = (
        "🛒 **TOKO ONLINE / MARKETPLACE RESMI**\n\n"
        "Belanja praktis dengan promo & pilihan COD melalui akun resmi kami:\n\n"
        "🟠 **Shopee (Toko Pelangi 88):**\nhttps://shp.ee"
        "🟠 **Shopee (rumahpramuka.id):**\nhttps://shp.ee"
        "⚫ **TikTok Shop (Toko Pelangi 88):**\nhttps://tiktok.com"
        "💡 *Ketik /stok untuk mengecek ketersediaan barang sebelum memesan.*"
    )
    bot.reply_to(message, teks, parse_mode="Markdown")

@bot.message_handler(commands=['stok'])
def send_stok(message):
    kata_kunci = message.text.replace('/stok', '').strip()
    hasil = teks_stok(kata_kunci)
    bot.reply_to(message, f"📦 **DAFTAR STOK BARANG**\n\n{hasil}", parse_mode="Markdown")

@bot.message_handler(commands=['harga'])
def send_harga(message):
    kata_kunci = message.text.replace('/harga', '').strip()
    hasil = teks_harga(kata_kunci)
    bot.reply_to(message, f"💰 **DAFTAR HARGA BARANG**\n\n{hasil}", parse_mode="Markdown")

print("Bot sedang berjalan...")
bot.infinity_polling()
