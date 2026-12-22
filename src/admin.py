import os
from dotenv import load_dotenv

load_dotenv()

VALID_SOURCES = ("toko", "wa", "marketplace")

DUMMY_STOK = {
    "kacu_pramuka": {
        "nama": "Kacu Pramuka",
        "stok": {"toko": 20, "wa": 5, "marketplace": 10},
    },
    "topi_boni": {
        "nama": "Topi Boni",
        "stok": {"toko": 12, "wa": 2, "marketplace": 6},
    },
}


def get_admin_ids() -> set[int]:
    raw = os.getenv("ADMIN_IDS", "")
    ids = set()
    for part in raw.split(","):
        item = part.strip()
        if item.isdigit():
            ids.add(int(item))
    return ids


def is_admin(user_id: int) -> bool:
    return user_id in get_admin_ids()


def parse_positive_int(raw_value: str) -> int | None:
    try:
        value = int(raw_value)
    except (ValueError, TypeError):
        return None
    return value if value > 0 else None


def tambah_stok(kode: str, jumlah: int, sumber: str = "toko", nama: str | None = None) -> tuple[bool, str]:
    sumber = sumber.lower().strip()
    if sumber not in VALID_SOURCES:
        return False, "Sumber harus salah satu dari: toko, wa, marketplace."
    if jumlah <= 0:
        return False, "Jumlah harus bilangan bulat lebih dari 0."

    kode = kode.strip().lower()
    if kode not in DUMMY_STOK:
        DUMMY_STOK[kode] = {
            "nama": nama or kode.replace("_", " ").title(),
            "stok": {"toko": 0, "wa": 0, "marketplace": 0},
        }

    DUMMY_STOK[kode]["stok"][sumber] += jumlah
    total = sum(DUMMY_STOK[kode]["stok"].values())
    return True, f"{DUMMY_STOK[kode]['nama']} (+{jumlah} di {sumber}). Total: {total}."


def update_stok(kode: str, jumlah: int, sumber: str) -> tuple[bool, str]:
    sumber = sumber.lower().strip()
    if sumber not in VALID_SOURCES:
        return False, "Sumber harus salah satu dari: toko, wa, marketplace."
    if jumlah < 0:
        return False, "Stok tidak boleh negatif."

    kode = kode.strip().lower()
    if kode not in DUMMY_STOK:
        return False, f"Barang '{kode}' belum ada di data dummy."

    DUMMY_STOK[kode]["stok"][sumber] = jumlah
    total = sum(DUMMY_STOK[kode]["stok"].values())
    return True, f"{DUMMY_STOK[kode]['nama']} di {sumber} diubah jadi {jumlah}. Total: {total}."


def buat_laporan() -> str:
    if not DUMMY_STOK:
        return "Belum ada data stok."

    baris = ["Laporan Stok (Dummy):"]
    rekap_sumber = {"toko": 0, "wa": 0, "marketplace": 0}

    for kode, item in DUMMY_STOK.items():
        stok = item["stok"]
        total = sum(stok.values())
        for s in VALID_SOURCES:
            rekap_sumber[s] += stok[s]
        baris.append(
            f"- {item['nama']} ({kode}): toko={stok['toko']}, wa={stok['wa']}, mp={stok['marketplace']} | total={total}"
        )

    baris.append(
        f"Rekap sumber -> toko: {rekap_sumber['toko']}, wa: {rekap_sumber['wa']}, marketplace: {rekap_sumber['marketplace']}"
    )
    return "\n".join(baris)


def register_admin_handlers(bot) -> None:
    @bot.message_handler(commands=["tambah_stok"])
    def handle_tambah_stok(message):
        if not is_admin(message.from_user.id):
            bot.reply_to(message, "Akses ditolak. Perintah ini khusus admin.")
            return

        parts = (message.text or "").split()
        if len(parts) < 3:
            bot.reply_to(message, "Format: /tambah_stok <kode> <jumlah> [toko|wa|marketplace]")
            return

        kode = parts[1]
        jumlah = parse_positive_int(parts[2])
        sumber = parts[3] if len(parts) >= 4 else "toko"

        if jumlah is None:
            bot.reply_to(message, "Jumlah harus angka bulat positif.")
            return

        ok, info = tambah_stok(kode, jumlah, sumber)
        bot.reply_to(message, info if ok else f"Gagal: {info}")

    @bot.message_handler(commands=["update_stok"])
    def handle_update_stok(message):
        if not is_admin(message.from_user.id):
            bot.reply_to(message, "Akses ditolak. Perintah ini khusus admin.")
            return

        parts = (message.text or "").split()
        if len(parts) != 4:
            bot.reply_to(message, "Format: /update_stok <kode> <jumlah> <toko|wa|marketplace>")
            return

        kode, raw_jumlah, sumber = parts[1], parts[2], parts[3]
        try:
            jumlah = int(raw_jumlah)
        except ValueError:
            bot.reply_to(message, "Jumlah harus angka bulat.")
            return

        ok, info = update_stok(kode, jumlah, sumber)
        bot.reply_to(message, info if ok else f"Gagal: {info}")

    @bot.message_handler(commands=["laporan"])
    def handle_laporan(message):
        if not is_admin(message.from_user.id):
            bot.reply_to(message, "Akses ditolak. Perintah ini khusus admin.")
            return

        bot.reply_to(message, buat_laporan())


if __name__ == "__main__":
    print("ADMIN_IDS terdeteksi:", sorted(get_admin_ids()))
    print(tambah_stok("kacu_pramuka", 5, "wa")[1])
    print(update_stok("topi_boni", 15, "marketplace")[1])
    print(buat_laporan())
