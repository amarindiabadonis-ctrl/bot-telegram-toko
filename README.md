# Bot Telegram Asisten Digital - Toko Pramuka & Marketplace
Proyek PKL Gamelab Indonesia.

## Tim Pengembang
- **Orang 1 (Repo & Info Toko):** Amar (feature/info-toko)
- **Orang 2 (Data JSON & Cek Stok):** Jaisullah (feature/cek-stok)
- **Orang 3 (Fitur Admin & Wawancara):** Muhammad Rahil Syuhada (feature/admin-stok)

## Cara Instalasi & Menjalankan Bot
1. Clone repository ini:
   git clone https://github.com
2. Install library yang dibutuhkan:
   pip install -r requirements.txt
3. Salin .env.example menjadi .env, lalu isi BOT_TOKEN dan ADMIN_IDS.
4. Jalankan bot:
   python src/main.py

## Daftar Perintah Bot
- /start — Memulai percakapan dengan bot
- /menu — Menampilkan menu utama
- /info — Informasi alamat toko, jam buka, dan kontak WA
- /marketplace — Tautan toko online resmi (Shopee & Tokopedia)
- /stok — Mengecek ketersediaan stok perlengkapan pramuka
- /harga — Mengecek daftar harga barang
- /help — Bantuan penggunaan bot
