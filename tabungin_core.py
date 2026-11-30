"""
Tabungin - logika inti (tanpa antarmuka).
Bisa dipakai dari terminal, Tkinter, atau Flask.
Data disimpan di tabungin.json supaya tidak hilang saat program ditutup.
"""
# ---------------------------------------------------------------------------
# PENERAPAN 8 MODUL (ringkas, lihat tag [MODUL n] di komentar)
#  1 Variabel/Tipe Data/Array : int, str, float, bool, tuple, list, dict
#  2 Pengkondisian            : if / elif / else
#  3 Perulangan               : for, while
#  4 Function & Method        : function biasa, method, return & void
#  5 OOP I                    : class, object, constructor, inheritance
#  6 OOP II                   : encapsulation, getter/setter, polymorphism, abstraction
#  7 Stack & Queue            : class Stack (LIFO) dan Queue (FIFO)
#  8 GUI                      : tabungin_app.py (CustomTkinter)
# ---------------------------------------------------------------------------
import json
import math
import os
from dataclasses import dataclass, asdict, field
from datetime import datetime, date

# [MODUL 1] variabel & tipe data: str (DATA_FILE), tuple (TIPE_MENABUNG, METODE_TOPUP), int (MAKS_TOPUP)
DATA_FILE = "tabungin.json"
TIPE_MENABUNG = ("harian", "mingguan", "bulanan")
METODE_TOPUP = ("OVO", "GoPay", "DANA", "QRIS", "BCA", "BRI")
MAKS_TOPUP = 100_000_000       # batas satu kali top up (Rp)


# [MODUL 7] Struktur data Stack & Queue (dibuat sendiri dari list)
class Stack:
    """Stack = LIFO: yang terakhir masuk, yang pertama keluar."""
    def __init__(self):                      # [MODUL 5] constructor
        self._data = []                      # [MODUL 6] atribut private (protected)

    def push(self, x):                       # [MODUL 4] method void
        self._data.append(x)

    def pop(self):                           # [MODUL 4] method dengan return
        return self._data.pop()

    def kosong(self) -> bool:
        return len(self._data) == 0


class Queue:
    """Queue = FIFO: yang pertama masuk, yang pertama keluar."""
    def __init__(self):
        self._data = []

    def enqueue(self, x):
        self._data.append(x)

    def dequeue(self):
        return self._data.pop(0)

    def kosong(self) -> bool:
        return len(self._data) == 0


# [MODUL 5] class + object. Impian = UDT (User Data Type, [MODUL 6]) yang
# membungkus banyak variabel (nama, target, tipe, ...) jadi satu objek.
@dataclass
class Impian:
    nama: str
    target: int                    # harga barang (Rp)
    tipe: str                      # harian / mingguan / bulanan
    foto: str = ""                 # path file gambar
    tanggal_target: str = ""       # TTTT-BB-HH, boleh kosong
    tanggal_dibuat: str = ""       # TTTT-BB-HH
    tanggal_tercapai: str = ""     # TTTT-BB-HH JJ:MM, terisi saat 100%
    terkumpul: int = 0
    riwayat: list = field(default_factory=list)   # [MODUL 1] array (list) berisi dict

    # [MODUL 6] @property = getter: nilai dihitung & dibaca tanpa diubah dari luar
    @property
    def persen(self) -> float:
        return min(100.0, self.terkumpul / self.target * 100)

    @property
    def sisa(self) -> int:
        return max(0, self.target - self.terkumpul)

    @property
    def tercapai(self) -> bool:
        return self.terkumpul >= self.target

    @property
    def hari_tersisa(self):
        """Jumlah hari menuju tanggal target (None kalau tidak ada target)."""
        if not self.tanggal_target:        # [MODUL 2] pengkondisian
            return None
        tgl = datetime.strptime(self.tanggal_target, "%Y-%m-%d").date()
        return (tgl - date.today()).days

    @property
    def waktu_tercapai(self) -> str:
        if self.tanggal_tercapai:
            return self.tanggal_tercapai
        if self.riwayat:                       # data lama tanpa tanggal_tercapai
            return self.riwayat[-1]["waktu"]
        return ""

    @property
    def durasi_hari(self):
        """Berapa hari dari dibuat sampai tercapai (None kalau tidak diketahui)."""
        if not (self.tanggal_dibuat and self.waktu_tercapai):
            return None
        a = date.fromisoformat(self.tanggal_dibuat)
        b = datetime.strptime(self.waktu_tercapai, "%Y-%m-%d %H:%M").date()
        return max(0, (b - a).days)

    @property
    def jumlah_menabung(self) -> int:
        # [MODUL 3] perulangan (for) di dalam sum()
        return sum(1 for r in self.riwayat if r.get("jenis", "tabung") == "tabung")

    def saran(self):
        """
        Saran menabung agar tepat waktu.
        Mengembalikan (nominal_per_periode, satuan, jumlah_periode) atau None.
        """
        hari = self.hari_tersisa
        if self.tercapai or hari is None or hari <= 0:   # [MODUL 2] kondisi gabungan (or)
            return None
        if self.tipe == "harian":            # [MODUL 2] if / elif / else
            jumlah, satuan = hari, "hari"
        elif self.tipe == "mingguan":
            jumlah, satuan = math.ceil(hari / 7), "minggu"
        else:
            jumlah, satuan = max(1, math.ceil(hari / 30)), "bulan"
        return math.ceil(self.sisa / jumlah), satuan, jumlah   # [MODUL 4] return banyak nilai


class Tabungin:
    """[MODUL 5] class utama; [MODUL 6] encapsulation: saldo disimpan private (_saldo)."""
    def __init__(self, file_data: str = DATA_FILE):    # [MODUL 5] constructor
        self.file_data = file_data
        self._saldo = 0                # saldo dompet hasil top up (private)
        self.sembunyi_saldo = False    # saldo disembunyikan di tampilan?
        self.impian: list[Impian] = []
        self.riwayat_topup: list[dict] = []
        self.muat()

    # [MODUL 6] getter & setter untuk saldo
    @property
    def saldo(self) -> int:
        return self._saldo

    @saldo.setter
    def saldo(self, nilai: int):
        if nilai < 0:                  # [MODUL 2] validasi sebelum menetapkan nilai
            raise ValueError("Saldo tidak boleh negatif.")
        self._saldo = nilai

    # ---------- Tabungan Impian ----------
    # [MODUL 4] method dengan parameter; void (tambah) vs return (item)
    def tambah_impian(self, nama, target, tipe, foto="", tanggal_target=""):
        if not nama.strip():               # [MODUL 2] if berantai untuk validasi input
            raise ValueError("Nama barang tidak boleh kosong.")
        if target <= 0:
            raise ValueError("Harga harus lebih dari 0.")
        if tipe not in TIPE_MENABUNG:
            raise ValueError(f"Tipe harus salah satu dari {TIPE_MENABUNG}.")
        if tanggal_target:
            try:
                tgl = datetime.strptime(tanggal_target, "%Y-%m-%d").date()
            except ValueError:
                raise ValueError("Format tanggal harus TTTT-BB-HH, contoh 2027-03-31.")
            if tgl <= date.today():
                raise ValueError("Tanggal target harus setelah hari ini.")
        item = Impian(nama.strip(), int(target), tipe, foto, tanggal_target,
                      tanggal_dibuat=date.today().isoformat())
        self.impian.append(item)
        self.simpan()
        return item

    def menabung(self, index: int, nominal: int):
        if nominal <= 0:
            raise ValueError("Nominal harus lebih dari 0.")
        item = self.impian[index]          # [MODUL 1] akses array lewat index
        if item.tercapai:
            raise ValueError("Impian ini sudah tercapai.")
        if nominal > self.saldo:
            raise ValueError("Saldo tidak cukup,  top up dulu wok.")
        nominal = min(nominal, item.sisa)      # tidak boleh melebihi sisa target
        self.saldo -= nominal
        item.terkumpul += nominal
        item.riwayat.append({"waktu": self._now(), "nominal": nominal, "jenis": "tabung"})
        if item.tercapai:
            item.tanggal_tercapai = self._now()
        self.simpan()
        return item

    def tarik_dana(self, index: int, nominal: int):
        """Tarik dana dari sebuah impian kembali ke saldo dompet."""
        if nominal <= 0:
            raise ValueError("Nominal harus lebih dari 0.")
        item = self.impian[index]
        if nominal > item.terkumpul:
            raise ValueError(f"Dana terkumpul hanya {rupiah(item.terkumpul)}.")
        item.terkumpul -= nominal
        self.saldo += nominal
        if not item.tercapai:
            item.tanggal_tercapai = ""
        item.riwayat.append({"waktu": self._now(), "nominal": nominal, "jenis": "tarik"})
        self.simpan()
        return item

    def hapus_impian(self, index: int):
        item = self.impian.pop(index)
        self.saldo += item.terkumpul   # uang dikembalikan ke saldo
        self.simpan()

    # ---------- Virtual Top Up (simulasi) ----------
    def top_up(self, metode: str, nominal: int):
        if metode not in METODE_TOPUP:
            raise ValueError(f"Metode harus salah satu dari {METODE_TOPUP}.")
        if nominal < 10_000:
            raise ValueError("Minimal top up Rp10.000.")
        if nominal > MAKS_TOPUP:
            raise ValueError(f"Maksimal top up {rupiah(MAKS_TOPUP)} per transaksi.")
        self.saldo += nominal
        self.riwayat_topup.append(
            {"waktu": self._now(), "metode": metode, "nominal": nominal}
        )
        self.simpan()

    # ---------- Penyimpanan ----------
    def simpan(self):
        data = {                       # [MODUL 1] dictionary
            "saldo": self.saldo,
            "sembunyi_saldo": self.sembunyi_saldo,
            "impian": [asdict(i) for i in self.impian],
            "riwayat_topup": self.riwayat_topup,
        }
        with open(self.file_data, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def muat(self):
        if not os.path.exists(self.file_data):
            return
        with open(self.file_data, encoding="utf-8") as f:
            data = json.load(f)
        self.saldo = data.get("saldo", 0)
        self.sembunyi_saldo = data.get("sembunyi_saldo", False)
        self.impian = [Impian(**i) for i in data.get("impian", [])]   # [MODUL 3] perulangan (list comprehension)
        self.riwayat_topup = data.get("riwayat_topup", [])

    @staticmethod
    def _now():
        return datetime.now().strftime("%Y-%m-%d %H:%M")


# [MODUL 4] function biasa (di luar class), dipanggil langsung: rupiah(1000)
def rupiah(n: int) -> str:
    return "Rp" + f"{n:,}".replace(",", ".")


if __name__ == "__main__":
    # Demo cepat di terminal
    app = Tabungin("demo.json")
    app.top_up("GoPay", 500_000)
    app.tambah_impian("Sepatu Lari", 1_200_000, "mingguan", "", "2099-01-01")
    app.menabung(0, 300_000)
    app.tarik_dana(0, 100_000)
    for i in app.impian:
        print(f"{i.nama}: {rupiah(i.terkumpul)} / {rupiah(i.target)} ({i.persen:.1f}%)")
    print("Saldo:", rupiah(app.saldo))
