import os
import telebot
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    nama_user = message.from_user.first_name
    teks = (
        f"Halo {nama_user}! ??\n"
        "Selamat datang di Asisten Digital **Toko Pramuka & Marketplace**.\n\n"
        "Ketik /menu untuk melihat daftar perintah yang tersedia."
    )
    bot.reply_to(message, teks, parse_mode="Markdown")

@bot.message_handler(commands=['help'])
def send_help(message):
    teks = (
        "?? **Panduan Penggunaan Bot**\n\n"
        "• /start - Memulai bot\n"
        "• /menu - Menampilkan menu utama\n"
        "• /info - Jam buka, alamat, & WA borongan\n"
        "• /marketplace - Link toko online resmi\n"
        "• /stok - Cek ketersediaan barang\n"
        "• /harga - Cek daftar harga barang"
    )
    bot.reply_to(message, teks, parse_mode="Markdown")

@bot.message_handler(commands=['menu'])
def send_menu(message):
    teks = (
        "?? **MENU UTAMA TOKO PRAMUKA**\n\n"
        "?? /info — Alamat, jam buka & kontak WA\n"
        "?? /marketplace — Link Shopee / Tokopedia\n"
        "?? /stok — Cek stok perlengkapan pramuka\n"
        "?? /harga — Cek daftar harga\n"
        "? /help — Bantuan penggunaan bot"
    )
    bot.reply_to(message, teks, parse_mode="Markdown")

print("Bot sedang berjalan...")
bot.infinity_polling()
