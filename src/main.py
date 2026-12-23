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

print("Bot sedang berjalan...")
bot.infinity_polling()
