"""
Tabungin - tampilan modern (CustomTkinter).
Letakkan file ini satu folder dengan tabungin_core.py, lalu jalankan:
    pip install customtkinter pillow
    python tabungin_app.py

Logo aplikasi: simpan image_tabungku.png satu folder dengan file ini
(dipakai di sidebar dan sebagai ikon jendela). Ganti file itu untuk ganti logo.

Logo asli (opsional): simpan PNG di folder "icons" dengan nama
ovo.png, gopay.png, dana.png, qris.png, bca.png, bri.png.
Kalau file tidak ada, aplikasi membuat ikon sederhana otomatis.
"""
# PENERAPAN 8 MODUL: lihat tag [MODUL n] di komentar. Modul 8 (GUI) = seluruh file ini
# memakai CustomTkinter (window, frame, button, entry, label, dialog, event command).
import os
import re
import tkinter as tk
from datetime import date, timedelta
from tkinter import filedialog

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFont, ImageOps

from tabungin_core import (Tabungin, Impian, TIPE_MENABUNG, METODE_TOPUP, MAKS_TOPUP, rupiah,
                           Stack, Queue)

FOLDER = os.path.dirname(os.path.abspath(__file__))
LOGO_APP = os.path.join(FOLDER, "icons", "image_tabungku.png")   # logo aplikasi
LATAR_GAMBAR = next(                                              # background kustom
    (p for p in (os.path.join(FOLDER, "icons", "background_tabungin.png"),
                 os.path.join(FOLDER, "background_tabungin.png")) if os.path.exists(p)), "")

# ---------- Warna ----------
AKSEN, AKSEN_HOVER = "#2563eb", "#1d4ed8"        # biru utama (sesuai logo & background)
BIRU, BIRU_HOVER = "#7c3aed", "#6d28d9"          # tombol Tarik Dana (ungu, beda dari aksen)
EMAS, MERAH = "#f59e0b", "#ef4444"
LATAR = ("#dbeafe", "#0f172a")
SIDEBAR = ("#f4f8ff", "#0b1220")
KARTU = ("#ffffff", "#1e293b")
KOTAK = ("#dbe7f7", "#334155")
ABU = ("#5b6b82", "#94a3b8")
TEKS = ("#0f172a", "#f8fafc")
TEKS_NAV = ("#334155", "#cbd5e1")
BRAND = {
    "OVO": "#4C2A86", "GoPay": "#00AED6", "DANA": "#118EEA",
    "QRIS": "#E31E24", "BCA": "#0060AF", "BRI": "#00529C",
}
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


# ---------- Fungsi bantu ----------
# [MODUL 4] function dengan parameter default & return; [MODUL 2] if + raise
def parse_nominal(teks: str, nama: str = "Nominal") -> int:
    """Terima '1.500.000' atau 'Rp 1500000' -> 1500000."""
    digit = re.sub(r"\D", "", teks)
    if not digit:
        raise ValueError(f"{nama} harus berupa angka.")
    return int(digit)


def format_ribuan(teks: str) -> str:
    """'1500000' -> '1.500.000' (huruf selain angka dibuang)."""
    digit = re.sub(r"\D", "", teks).lstrip("0")
    return f"{int(digit):,}".replace(",", ".") if digit else ""


def posisi_kursor(baru: str, digit_sebelum: int) -> int:
    """Posisi kursor setelah angka ke-N pada teks yang sudah diformat."""
    if digit_sebelum <= 0:
        return 0
    hitung = 0
    for i, ch in enumerate(baru):          # [MODUL 3] for + [MODUL 2] if di dalam loop (nested)
        if ch.isdigit():
            hitung += 1
            if hitung == digit_sebelum:
                return i + 1
    return len(baru)


def pasang_ribuan(entry, var, maks=None, saat_lewat=None):
    """
    Isian nominal otomatis diberi titik ribuan saat diketik.
    Kalau diberi `maks`, angka yang melebihi batas dipotong ke batas itu dan
    `saat_lewat(True)` dipanggil (False saat nominal kembali di bawah batas).
    """
    sibuk = {"ya": False}

    def berubah(*_):
        if sibuk["ya"]:
            return
        sibuk["ya"] = True
        try:
            teks = var.get()
            digit = re.sub(r"\D", "", teks).lstrip("0")
            lewat = bool(maks and digit and int(digit) > maks)
            baru = format_ribuan(str(maks)) if lewat else format_ribuan(teks)
            if baru != teks:
                try:
                    dalam = entry._entry
                    pos = dalam.index("insert")
                    sebelum = len(re.sub(r"\D", "", teks[:pos]).lstrip("0"))
                    var.set(baru)
                    dalam.icursor(len(baru) if lewat else posisi_kursor(baru, sebelum))
                except (AttributeError, tk.TclError):
                    var.set(baru)
            if saat_lewat:
                saat_lewat(lewat)
        finally:
            sibuk["ya"] = False

    var.trace_add("write", berubah)


def fmt_tanggal(iso: str) -> str:
    y, m, d = iso[:10].split("-")
    return f"{int(d)} {BULAN[int(m) - 1]} {y}"


def fmt_persen(p: float) -> str:        # [MODUL 2] ekspresi kondisi (if-else satu baris)
    return f"{int(p)}%" if p >= 10 else f"{p:.1f}%"


def muat_foto(path: str, ukuran: int = 104):
    if not (path and os.path.exists(path)):
        return None
    try:
        img = ImageOps.fit(Image.open(path).convert("RGB"), (ukuran * 2, ukuran * 2))
        return ctk.CTkImage(light_image=img, dark_image=img, size=(ukuran, ukuran))
    except Exception:
        return None


def muat_logo(ukuran: int = 44):
    """Logo aplikasi untuk sidebar (None kalau file tidak ada)."""
    if not os.path.exists(LOGO_APP):
        return None
    try:
        img = Image.open(LOGO_APP).convert("RGBA")
        img = img.crop(img.getchannel("A").getbbox())      # buang tepi transparan
        sisi = max(img.size)
        kotak = Image.new("RGBA", (sisi, sisi), (0, 0, 0, 0))
        kotak.paste(img, ((sisi - img.width) // 2, (sisi - img.height) // 2))
        kotak = kotak.resize((ukuran * 3, ukuran * 3), Image.LANCZOS)
        return ctk.CTkImage(light_image=kotak, dark_image=kotak, size=(ukuran, ukuran))
    except Exception:
        return None


# ---------- Ikon metode top up ----------
_IKON = {}


def _font_tebal(ukuran):
    for nama in ("arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"):
        try:
            return ImageFont.truetype(nama, ukuran)
        except OSError:
            continue
    try:
        return ImageFont.load_default(ukuran)
    except TypeError:
        return ImageFont.load_default()


def buat_ikon(metode: str, S: int = 192) -> Image.Image:
    """Ikon sederhana: kotak putih bulat dengan nama metode berwarna merek."""
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, S - 1, S - 1), radius=44, fill="#ffffff")
    ukuran = 96
    while ukuran > 20:                     # [MODUL 3] while: kecilkan font sampai muat
        f = _font_tebal(ukuran)
        kotak = d.textbbox((0, 0), metode, font=f)
        if kotak[2] - kotak[0] <= S * 0.78:
            break
        ukuran -= 4
    kotak = d.textbbox((0, 0), metode, font=f)
    x = (S - (kotak[2] - kotak[0])) / 2 - kotak[0]
    y = (S - (kotak[3] - kotak[1])) / 2 - kotak[1]
    d.text((x, y), metode, font=f, fill=BRAND[metode])
    return img


def muat_ikon(metode: str, ukuran: int = 40):
    kunci = (metode, ukuran)
    if kunci not in _IKON:
        S = 192
        path = os.path.join(FOLDER, "icons", f"{metode.lower()}.png")
        img = None
        if os.path.exists(path):
            try:
                logo = Image.open(path).convert("RGBA")
                logo.thumbnail((S - 44, S - 44))
                img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
                ImageDraw.Draw(img).rounded_rectangle((0, 0, S - 1, S - 1), radius=44, fill="#ffffff")
                img.paste(logo, ((S - logo.width) // 2, (S - logo.height) // 2), logo)
            except Exception:
                img = None
        if img is None:
            img = buat_ikon(metode, S)
        _IKON[kunci] = ctk.CTkImage(light_image=img, dark_image=img, size=(ukuran, ukuran))
    return _IKON[kunci]


# ---------- Emoji berwarna (transparan, gaya kartun) ----------
# Label Tk di Windows menampilkan emoji hitam-putih. Di sini emoji digambar
# sebagai gambar RGBA transparan memakai font emoji sistem (berwarna).
_EMOJI = {}


def _render_emoji(ch: str, S: int):
    """Gambar satu emoji di kanvas transparan. None kalau tidak ada font emoji berwarna."""
    for nama, px in (("seguiemj.ttf", 128), ("NotoColorEmoji.ttf", 109),
                     ("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109),
                     ("/System/Library/Fonts/Apple Color Emoji.ttc", 160)):
        try:
            f = ImageFont.truetype(nama, px)
            img = Image.new("RGBA", (px * 2, px * 2), (0, 0, 0, 0))
            ImageDraw.Draw(img).text((px // 2, px // 2), ch, font=f, embedded_color=True)
        except Exception:
            continue
        kotak = img.getbbox()
        if not kotak:
            continue
        img = img.crop(kotak)
        sisi = max(img.size)
        persegi = Image.new("RGBA", (sisi, sisi), (0, 0, 0, 0))
        persegi.paste(img, ((sisi - img.width) // 2, (sisi - img.height) // 2))
        return persegi.resize((S, S), Image.LANCZOS)
    return None


def gambar_emoji(kandidat: tuple, ukuran: int = 96):
    """Emoji pertama di `kandidat` yang didukung font sistem -> CTkImage transparan (atau None)."""
    kunci = (kandidat, ukuran)
    if kunci not in _EMOJI:
        S = ukuran * 2
        hilang = _render_emoji("\U0010FFFF", S)          # gambar 'kotak kosong' sebagai pembanding
        hasil = None
        for ch in kandidat:
            img = _render_emoji(ch, S)
            if img and not (hilang and img.tobytes() == hilang.tobytes()):
                hasil = ctk.CTkImage(light_image=img, dark_image=img, size=(ukuran, ukuran))
                break
        _EMOJI[kunci] = hasil
    return _EMOJI[kunci]


def gambar_pesawat_kertas(ukuran: int = 34):
    """Pesawat kertas terbang berwarna, latar transparan (digambar sendiri, tanpa font emoji)."""
    K = 8                                   # gambar besar lalu dikecilkan supaya halus
    S = 256 * K
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def p(*titik):
        return [(x * K, y * K) for x, y in titik]

    ujung, ekor, lipat, kunci, sirip = (236, 30), (22, 112), (98, 150), (126, 226), (150, 178)
    d.polygon(p(ujung, ekor, lipat), fill="#93c5fd")        # sayap atas (terang)
    d.polygon(p(ujung, lipat, sirip), fill="#3b82f6")       # badan
    d.polygon(p(lipat, sirip, kunci), fill="#1e40af")       # lipatan bawah (gelap)
    d.polygon(p(ujung, sirip, kunci), fill="#2563eb")       # sayap bawah
    return ctk.CTkImage(light_image=img.resize((256, 256), Image.LANCZOS),
                        dark_image=img.resize((256, 256), Image.LANCZOS), size=(ukuran, ukuran))


# ---------- Teks tampilan ----------
def teks_tenggat(item: Impian) -> str:
    h = item.hari_tersisa
    if h is None:
        return "Tanpa target tanggal"
    tgl = fmt_tanggal(item.tanggal_target)
    if h < 0:
        return f"Target {tgl} (lewat {-h} hari)"
    if h == 0:
        return f"Target {tgl} (hari ini)"
    return f"Target {tgl} ({h} hari lagi)"


def teks_saran(item: Impian):
    s = item.saran()
    if s:
        return f"💡 Tabung {rupiah(s[0])} per {s[1]} agar tercapai tepat waktu", AKSEN
    h = item.hari_tersisa
    if h is not None and h == 0:
        return f"⏰ Hari terakhir, sisa {rupiah(item.sisa)}", EMAS
    if h is not None:
        return "⚠️ Tenggat sudah lewat", MERAH
    return "Tanpa target tanggal, nabung kapan saja", ABU


def label(master, teks, **kw):
    return ctk.CTkLabel(master, text=teks, anchor="w", **kw)


def font(ukuran=14, tebal=False):
    return ctk.CTkFont(size=ukuran, weight="bold" if tebal else "normal")


FONT_ISI, FONT_JUDUL = "Segoe UI", "Segoe UI Semibold"   # cadangan otomatis jika tidak ada di sistem


def font_ui(ukuran=14, judul=False):
    return ctk.CTkFont(family=FONT_JUDUL if judul else FONT_ISI, size=ukuran,
                       weight="normal")


def tombol_abu(master, teks, command, **kw):
    return ctk.CTkButton(master, text=teks, fg_color=KOTAK, hover_color=ABU,
                         text_color=TEKS, command=command, **kw)


def kolom_nominal(master, var, lebar=None, tinggi=54, placeholder="0", maks=None, saat_lewat=None):
    """Isian nominal bergaya: kapsul dengan lencana 'Rp' biru, angka besar,
    dan bingkai biru yang menyala saat diklik. Mengembalikan (kapsul, entry)."""
    opsi = {"width": lebar} if lebar else {}
    kapsul = ctk.CTkFrame(master, corner_radius=16, fg_color=KARTU, border_width=2,
                          border_color=KOTAK, height=tinggi, **opsi)
    kapsul.pack_propagate(False)
    ctk.CTkLabel(kapsul, text="Rp", width=46, height=tinggi - 18, corner_radius=11,
                 fg_color=AKSEN, text_color="#ffffff", font=font(16, True)).pack(
        side="left", padx=(9, 4), pady=9)
    entry = ctk.CTkEntry(kapsul, textvariable=var, height=tinggi - 24, border_width=0,
                         corner_radius=0, fg_color=KARTU, bg_color=KARTU,
                         font=font(22, True), placeholder_text=placeholder)
    entry.pack(side="left", fill="x", expand=True, padx=(4, 18), pady=10)
    entry.bind("<FocusIn>", lambda e: kapsul.configure(border_color=AKSEN), add="+")
    entry.bind("<FocusOut>", lambda e: kapsul.configure(border_color=KOTAK), add="+")
    pasang_ribuan(entry, var, maks, saat_lewat)
    return kapsul, entry


def chip_nominal(master, teks, command, **kw):
    """Tombol nominal cepat berbentuk pil dengan garis biru."""
    return ctk.CTkButton(master, text=teks, height=36, corner_radius=18, font=font(12, True),
                         fg_color="transparent", border_width=1, border_color=AKSEN,
                         text_color=AKSEN, hover_color=KOTAK, command=command, **kw)


# ---------- Dialog ----------
# [MODUL 5] inheritance: Dialog mewarisi CTkToplevel (jendela GUI) [MODUL 8]
class Dialog(ctk.CTkToplevel):
    """Jendela dialog yang bisa diubah ukurannya dan isinya bisa di-scroll."""

    def __init__(self, parent, judul, lebar=420, tinggi=300, scroll=True, ubah_ukuran=True):
        super().__init__(parent)
        self.title(judul)
        self.resizable(ubah_ukuran, ubah_ukuran)
        self.transient(parent)
        parent.update_idletasks()
        lebar = min(lebar, self.winfo_screenwidth() - 60)
        tinggi = min(tinggi, max(300, self.winfo_screenheight() - 140))
        self.minsize(min(lebar, 340), min(tinggi, 260))
        x = parent.winfo_rootx() + (parent.winfo_width() - lebar) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - tinggi) // 2
        self.geometry(f"{lebar}x{tinggi}+{max(x, 0)}+{max(y, 0)}")

        self.footer = ctk.CTkFrame(self, fg_color="transparent")
        self.footer.pack(side="bottom", fill="x")
        if scroll:
            self.body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        else:
            self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True)
        self.after(150, self._fokus)

    def _fokus(self):
        try:
            self.lift()
            self.focus_force()
            self.grab_set()
        except tk.TclError:
            pass


class Pesan(Dialog):                         # [MODUL 5] subclass dari Dialog
    def __init__(self, parent, judul, pesan, galat=False):   # constructor
        super().__init__(parent, judul, 400, 280, scroll=False, ubah_ukuran=False)
        warna = MERAH if galat else AKSEN
        ctk.CTkLabel(self.body, text="!" if galat else "✓", width=60, height=60, corner_radius=30,
                     fg_color=warna, text_color="#ffffff", font=font(30, True)).pack(pady=(26, 10))
        bersih = re.sub(r"[^\w\s!?'.,()-]+", "", judul).strip() or judul
        ctk.CTkLabel(self.body, text=bersih, font=font(20, True), text_color=warna).pack()
        ctk.CTkLabel(self.body, text=pesan, wraplength=340, justify="center").pack(padx=24, pady=(6, 0))
        ctk.CTkButton(self.footer, text="OK", width=140, height=40, corner_radius=20, font=font(14, True),
                      fg_color=warna, hover_color=warna, command=self.destroy).pack(pady=18)


class Konfirmasi(Dialog):
    def __init__(self, parent, judul, pesan, aksi, label_ya="Ya"):
        super().__init__(parent, judul, 420, 230, scroll=False)
        label(self.body, judul, font=font(18, True)).pack(padx=24, pady=(24, 6), fill="x")
        label(self.body, pesan, wraplength=360, justify="left").pack(padx=24, fill="x")
        baris = ctk.CTkFrame(self.footer, fg_color="transparent")
        baris.pack(pady=18)
        tombol_abu(baris, "Batal", self.destroy, width=110).pack(side="left", padx=6)
        ctk.CTkButton(baris, text=label_ya, width=110, fg_color=MERAH, hover_color="#dc2626",
                      command=lambda: (self.destroy(), aksi())).pack(side="left", padx=6)


class DialogTambah(Dialog):
    ISIAN = ("#f1f5fb", "#0f172a")      # warna dasar kolom isian di dalam kartu

    def __init__(self, app):
        super().__init__(app, "Tambah Impian", 480, 700, scroll=False, ubah_ukuran=False)
        self.configure(fg_color=LATAR)
        self.app = app
        self.foto = ""
        self.nama = tk.StringVar()
        self.harga = tk.StringVar()
        self.tipe = tk.StringVar(value=TIPE_MENABUNG[0].capitalize())
        self.tanggal = tk.StringVar(value=(date.today() + timedelta(days=90)).isoformat())
        b = self.body

        # --- banner ---
        banner = ctk.CTkFrame(b, corner_radius=20, fg_color=AKSEN)
        banner.pack(padx=20, pady=(18, 12), fill="x")
        isi = ctk.CTkFrame(banner, fg_color="transparent")
        isi.pack(fill="x", padx=16, pady=14)
        lingkaran = ctk.CTkFrame(isi, width=52, height=52, corner_radius=26, fg_color="#ffffff")
        lingkaran.pack(side="left")
        lingkaran.pack_propagate(False)
        self.ikon_pesawat = gambar_pesawat_kertas(32)        # simpan referensi gambar
        ctk.CTkLabel(lingkaran, text="", image=self.ikon_pesawat).pack(expand=True)
        teks = ctk.CTkFrame(isi, fg_color="transparent")
        teks.pack(side="left", padx=12)
        label(teks, "Impian baru ✨", font=font_ui(25, True), text_color="#ffffff").pack(fill="x")
        label(teks, "Ceritakan barang yang ingin kamu wujudkan", font=font_ui(13),
              text_color="#dbeafe").pack(fill="x")

        # --- kartu: nama & harga ---
        k1 = self._kartu(b)
        self._judul(k1, "NAMA BARANG")
        self._entry(k1, self.nama, "Contoh: Sepatu Lari").pack(padx=16, pady=(2, 10), fill="x")
        self._judul(k1, "HARGA")
        kapsul, _ = kolom_nominal(k1, self.harga, tinggi=48, placeholder="Contoh: 1.500.000")
        kapsul.pack(padx=16, pady=(2, 14), fill="x")

        # --- kartu: tipe & tanggal ---
        k2 = self._kartu(b)
        self._judul(k2, "TIPE MENABUNG")
        ctk.CTkSegmentedButton(
            k2, values=[t.capitalize() for t in TIPE_MENABUNG], variable=self.tipe, height=38,
            corner_radius=12, font=font_ui(14), selected_color=AKSEN, selected_hover_color=AKSEN_HOVER,
            unselected_color=KOTAK, unselected_hover_color=KOTAK, text_color=TEKS,
            command=self.hitung).pack(padx=16, pady=(2, 10), fill="x")
        self._judul(k2, "TARGET TERCAPAI (TTTT-BB-HH, boleh kosong)")
        self._entry(k2, self.tanggal, "").pack(padx=16, pady=(2, 10), fill="x")
        saran = ctk.CTkFrame(k2, corner_radius=12, fg_color=KOTAK)
        saran.pack(padx=16, pady=(0, 14), fill="x")
        self.lbl_saran = label(saran, "", text_color=AKSEN, font=font_ui(13), wraplength=390, justify="left")
        self.lbl_saran.pack(padx=12, pady=8, fill="x")

        # --- kartu: foto ---
        k3 = self._kartu(b)
        self._judul(k3, "FOTO BARANG")
        baris = ctk.CTkFrame(k3, fg_color="transparent")
        baris.pack(padx=16, pady=(2, 14), fill="x")
        ctk.CTkButton(baris, text="📷  Pilih foto", width=130, height=40, corner_radius=12,
                      font=font_ui(14), fg_color=KOTAK, hover_color=ABU, text_color=TEKS,
                      command=self.pilih_foto).pack(side="left")
        self.lbl_foto = label(baris, "belum dipilih", text_color=ABU, font=font_ui(13))
        self.lbl_foto.pack(side="left", padx=12)
        self.preview = ctk.CTkLabel(baris, text="")
        self.preview.pack(side="right")

        ctk.CTkButton(self.footer, text="Simpan Impian", height=46, corner_radius=23, fg_color=AKSEN,
                      hover_color=AKSEN_HOVER, font=font_ui(16, True), command=self.simpan).pack(
            padx=24, pady=(6, 18), fill="x")

        self.harga.trace_add("write", self.hitung)
        self.tanggal.trace_add("write", self.hitung)
        self.hitung()

    @staticmethod
    def _kartu(master):
        k = ctk.CTkFrame(master, corner_radius=18, fg_color=KARTU)
        k.pack(padx=20, pady=6, fill="x")
        return k

    @staticmethod
    def _judul(master, teks):
        label(master, teks, font=font_ui(11, True), text_color=AKSEN).pack(padx=18, pady=(12, 0), fill="x")

    def _entry(self, master, var, placeholder):
        return ctk.CTkEntry(master, textvariable=var, height=42, corner_radius=12, border_width=2,
                            border_color=KOTAK, fg_color=self.ISIAN, font=font_ui(15),
                            placeholder_text=placeholder)

    def hitung(self, *_):
        teks = "💡 Isi harga dan tanggal target untuk melihat saran menabung."
        try:
            tmp = Impian("x", parse_nominal(self.harga.get()), self.tipe.get().lower(),
                         tanggal_target=self.tanggal.get().strip())
            s = tmp.saran()
            if s:
                teks = f"💡 Tabung {rupiah(s[0])} per {s[1]}, selama {s[2]} {s[1]}."
        except ValueError:
            pass
        self.lbl_saran.configure(text=teks)

    def pilih_foto(self):
        path = filedialog.askopenfilename(
            parent=self, filetypes=[("Gambar", "*.png *.jpg *.jpeg *.gif *.webp"), ("Semua", "*.*")])
        if path:
            self.foto = path
            self.lbl_foto.configure(text=os.path.basename(path))
            gambar = muat_foto(path, 70)
            if gambar:
                self.preview.configure(image=gambar)
        self.after(100, self._fokus)

    def simpan(self):
        try:
            self.app.data.tambah_impian(
                self.nama.get(), parse_nominal(self.harga.get(), "Harga"),
                self.tipe.get().lower(), self.foto, self.tanggal.get().strip())
        except ValueError as e:
            Pesan(self, "Gagal", str(e), galat=True)
            return
        self.destroy()
        self.app.refresh()


class DialogNominal(Dialog):
    """Dasar dialog menabung / tarik dana: banner berwarna, isian nominal, tombol cepat.
    Ukuran tetap dan tanpa scroll."""
    IKON = "💰"

    def __init__(self, app, index, judul, tombol, warna, warna_hover, tinggi=600):
        super().__init__(app, judul, 440, tinggi, scroll=False, ubah_ukuran=False)
        self.app, self.index = app, index
        self.item = app.data.impian[index]
        self.nominal = tk.StringVar()
        b = self.body

        # --- banner ---
        banner = ctk.CTkFrame(b, corner_radius=20, fg_color=warna)
        banner.pack(padx=20, pady=(20, 16), fill="x")
        atas = ctk.CTkFrame(banner, fg_color="transparent")
        atas.pack(fill="x", padx=16, pady=(16, 10))
        ctk.CTkLabel(atas, text=self.IKON, width=52, height=52, corner_radius=26, fg_color="#ffffff",
                     font=font(24)).pack(side="left")
        teks = ctk.CTkFrame(atas, fg_color="transparent")
        teks.pack(side="left", padx=12, fill="x", expand=True)
        label(teks, judul, font=font(13), text_color="#e0e7ff").pack(fill="x")
        label(teks, self.item.nama, font=font(20, True), text_color="#ffffff").pack(fill="x")
        stat = ctk.CTkFrame(banner, fg_color="transparent")
        stat.pack(fill="x", padx=12, pady=(0, 14))
        for i, (jdl, nilai) in enumerate(self.statistik()):
            stat.grid_columnconfigure(i, weight=1, uniform="stat")
            kotak = ctk.CTkFrame(stat, corner_radius=12, fg_color=warna_hover)
            kotak.grid(row=0, column=i, padx=4, sticky="nsew")
            label(kotak, jdl, font=font(11), text_color="#e0e7ff").pack(padx=12, pady=(8, 0), fill="x")
            label(kotak, nilai, font=font(15, True), text_color="#ffffff").pack(padx=12, pady=(0, 8), fill="x")

        # --- isian nominal ---
        label(b, "Berapa nominalnya?", font=font(14, True)).pack(padx=24, fill="x")
        kapsul, self.entry = kolom_nominal(b, self.nominal, placeholder="Bebas, sesukamu")
        kapsul.pack(padx=24, pady=(4, 12), fill="x")
        self.entry.bind("<Return>", lambda e: self.simpan())
        self.after(250, self.entry.focus)

        chip = ctk.CTkFrame(b, fg_color="transparent")
        chip.pack(padx=21, fill="x")
        for i, n in enumerate((10_000, 25_000, 50_000, 100_000)):
            chip.grid_columnconfigure(i, weight=1, uniform="chip")
            chip_nominal(chip, f"Rp{n // 1000}rb", lambda n=n: self.nominal.set(str(n)), width=10).grid(
                row=0, column=i, padx=3, sticky="ew")
        self.tambahan(b)

        ctk.CTkButton(self.footer, text=tombol, height=46, corner_radius=23, fg_color=warna,
                      hover_color=warna_hover, font=font(15, True), command=self.simpan).pack(
            padx=24, pady=(6, 20), fill="x")

    # [MODUL 6] ABSTRACTION: DialogNominal hanya kerangka; subclass wajib mengisi 3 method ini
    # [MODUL 6] POLYMORPHISM: nama method sama, isi beda di DialogMenabung & DialogTarik
    def statistik(self):
        return []

    def tambahan(self, b): ...

    def simpan(self):
        raise NotImplementedError("simpan() harus di-override oleh subclass")


class DialogMenabung(DialogNominal):        # [MODUL 5] inheritance bertingkat; [MODUL 6] override
    IKON = "💰"

    def __init__(self, app, index):
        super().__init__(app, index, "Menabung", "Tabung Sekarang", AKSEN, AKSEN_HOVER)

    def statistik(self):
        return [("Sisa target", rupiah(self.item.sisa)), ("Saldo dompet", self.app.teks_saldo())]

    def tambahan(self, b):
        s = self.item.saran()
        if s:
            ctk.CTkButton(
                b, text=f"💡  Sesuai saran: {rupiah(s[0])} per {s[1]}", height=42, corner_radius=21,
                font=font(14, True), fg_color="transparent", border_width=2, border_color=AKSEN,
                text_color=AKSEN, hover_color=KOTAK, command=lambda: self.nominal.set(str(s[0])),
            ).pack(padx=24, pady=(14, 0), fill="x")

    def simpan(self):
        try:                                  # [MODUL 2] try/except menangkap error validasi
            self.app.data.menabung(self.index, parse_nominal(self.nominal.get()))
        except ValueError as e:
            Pesan(self, "Gagal", str(e), galat=True)
            return
        item = self.app.data.impian[self.index]
        self.destroy()
        self.app.refresh()
        if item.tercapai:                     # [MODUL 2] pengkondisian
            Pesan(self.app, "Selamat! 🎉",
                  f"Impian '{item.nama}' tercapai! Kamu bisa melihatnya di halaman Tercapai.")


class DialogTarik(DialogNominal):            # [MODUL 5] inheritance; [MODUL 6] override
    IKON = "💸"

    def __init__(self, app, index):
        super().__init__(app, index, "Tarik Dana", "Tarik Dana", BIRU, BIRU_HOVER)

    def statistik(self):
        return [("Dana terkumpul", rupiah(self.item.terkumpul)), ("Dikembalikan ke", "Saldo dompet")]

    def tambahan(self, b):
        ctk.CTkButton(b, text=f"Tarik semua: {rupiah(self.item.terkumpul)}", height=42, corner_radius=21,
                      font=font(14, True), fg_color="transparent", border_width=2, border_color=BIRU,
                      text_color=BIRU, hover_color=KOTAK,
                      command=lambda: self.nominal.set(str(self.item.terkumpul))).pack(
            padx=24, pady=(14, 0), fill="x")

    def simpan(self):
        try:
            nominal = parse_nominal(self.nominal.get())
            self.app.data.tarik_dana(self.index, nominal)
        except ValueError as e:
            Pesan(self, "Gagal", str(e), galat=True)
            return
        self.destroy()
        self.app.refresh()
        Pesan(self.app, "Dana ditarik ✅", f"{rupiah(nominal)} dikembalikan ke saldo dompet.")


class DialogRiwayat(Dialog):
    def __init__(self, app, index):
        super().__init__(app, "Riwayat Menabung", 460, 620, scroll=False, ubah_ukuran=False)
        self.configure(fg_color=LATAR)
        item = app.data.impian[index]
        b = self.body

        # --- banner ---
        banner = ctk.CTkFrame(b, corner_radius=20, fg_color=AKSEN)
        banner.pack(padx=20, pady=(18, 12), fill="x")
        atas = ctk.CTkFrame(banner, fg_color="transparent")
        atas.pack(fill="x", padx=16, pady=(16, 10))
        ctk.CTkLabel(atas, text="🕒", width=52, height=52, corner_radius=26, fg_color="#ffffff",
                     font=font(24)).pack(side="left")
        teks = ctk.CTkFrame(atas, fg_color="transparent")
        teks.pack(side="left", padx=12, fill="x", expand=True)
        label(teks, "Riwayat menabung", font=font_ui(13), text_color="#dbeafe").pack(fill="x")
        label(teks, item.nama, font=font_ui(22, True), text_color="#ffffff").pack(fill="x")
        stat = ctk.CTkFrame(banner, fg_color="transparent")
        stat.pack(fill="x", padx=12, pady=(0, 14))
        for i, (jdl, nilai) in enumerate((("Terkumpul", rupiah(item.terkumpul)),
                                          ("Progres", fmt_persen(item.persen)),
                                          ("Transaksi", str(len(item.riwayat))))):
            stat.grid_columnconfigure(i, weight=1, uniform="stat")
            kotak = ctk.CTkFrame(stat, corner_radius=12, fg_color=AKSEN_HOVER)
            kotak.grid(row=0, column=i, padx=4, sticky="nsew")
            label(kotak, jdl, font=font_ui(11), text_color="#dbeafe").pack(padx=10, pady=(8, 0), fill="x")
            label(kotak, nilai, font=font_ui(14, True), text_color="#ffffff").pack(padx=10, pady=(0, 8), fill="x")

        # --- daftar ---
        label(b, "AKTIVITAS", font=font_ui(11, True), text_color=AKSEN).pack(padx=26, fill="x")
        daftar = ctk.CTkScrollableFrame(b, fg_color="transparent")
        daftar.pack(fill="both", expand=True, padx=12, pady=(2, 6))
        if not item.riwayat:
            ctk.CTkLabel(daftar, text="🌱", font=font(48)).pack(pady=(40, 0))
            ctk.CTkLabel(daftar, text="Belum ada aktivitas", font=font_ui(17, True)).pack(pady=(4, 0))
            ctk.CTkLabel(daftar, text="Yuk mulai menabung untuk impian ini!", text_color=ABU,
                         font=font_ui(13)).pack(pady=4)
        # [MODUL 7] STACK: semua transaksi di-push, lalu di-pop -> yang terbaru tampil paling atas (LIFO)
        tumpukan = Stack()
        for r in item.riwayat:                # [MODUL 3] for
            tumpukan.push(r)
        while not tumpukan.kosong():          # [MODUL 3] while
            r = tumpukan.pop()
            tarik = r.get("jenis", "tabung") == "tarik"
            warna = BIRU if tarik else AKSEN
            baris = ctk.CTkFrame(daftar, corner_radius=14, fg_color=KARTU)
            baris.pack(fill="x", pady=4, padx=4)
            ctk.CTkLabel(baris, text="−" if tarik else "+", width=40, height=40, corner_radius=20,
                         fg_color=warna, text_color="#ffffff", font=font(20, True)).pack(
                side="left", padx=(12, 10), pady=10)
            kiri = ctk.CTkFrame(baris, fg_color="transparent")
            kiri.pack(side="left", pady=8)
            label(kiri, "Tarik dana" if tarik else "Menabung", font=font_ui(14, True)).pack(fill="x")
            label(kiri, r["waktu"], text_color=ABU, font=font_ui(12)).pack(fill="x")
            ctk.CTkLabel(baris, text=f"{'-' if tarik else '+'}{rupiah(r['nominal'])}",
                         text_color=warna, font=font_ui(15, True)).pack(side="right", padx=14)

        ctk.CTkButton(self.footer, text="Tutup", height=44, corner_radius=22, fg_color=KOTAK,
                      hover_color=ABU, text_color=TEKS, font=font_ui(15, True),
                      command=self.destroy).pack(padx=24, pady=(6, 18), fill="x")


# ---------- Aplikasi utama ----------
# [MODUL 8] GUI: jendela utama (CTk), [MODUL 5] class + constructor + object Tabungin (self.data)
class TabunginApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Tabungin")
        self.geometry("1040x700")
        self.minsize(900, 600)
        self._pasang_ikon_jendela()
        self.data = Tabungin()
        self.metode = METODE_TOPUP[0]
        self.nominal_topup = tk.StringVar()

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._buat_sidebar()
        self.konten = ctk.CTkFrame(self, corner_radius=0, fg_color=LATAR)
        self.konten.grid(row=0, column=1, sticky="nsew")
        self._pasang_latar()
        self.halaman = {                       # [MODUL 1] dictionary halaman
            "impian": self._halaman_impian(),
            "tercapai": self._halaman_tercapai(),
            "topup": self._halaman_topup(),
        }
        self.tampil("impian")
        self.refresh()

    def _pasang_ikon_jendela(self):
        """Ikon di title bar/taskbar. Ditunda karena CustomTkinter menimpa ikon di awal."""
        if not os.path.exists(LOGO_APP):
            return

        def pasang():
            try:
                from PIL import ImageTk
                img = Image.open(LOGO_APP).convert("RGBA").resize((256, 256), Image.LANCZOS)
                self._ikon_jendela = ImageTk.PhotoImage(img)   # simpan referensi
                self.iconphoto(True, self._ikon_jendela)
            except Exception:
                pass
        self.after(300, pasang)

    def _pasang_latar(self):
        """Gambar background di area konten. Dibuat sebelum halaman supaya ada di lapisan paling belakang."""
        self.bg_label = None
        if not LATAR_GAMBAR:
            return
        try:
            self.bg_terang = Image.open(LATAR_GAMBAR).convert("RGB")
            # versi mode gelap: gambar yang sama, dicampur dengan warna latar gelap
            self.bg_gelap = Image.blend(self.bg_terang, Image.new("RGB", self.bg_terang.size, "#0f172a"), 0.8)
        except Exception:
            return
        self.bg_label = ctk.CTkLabel(self.konten, text="")
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        self.konten.bind("<Configure>", self._atur_latar)

    def _atur_latar(self, event):
        if not self.bg_label or event.width < 10 or event.height < 10:
            return
        ukuran = (event.width, event.height)
        self._bg_img = ctk.CTkImage(light_image=ImageOps.fit(self.bg_terang, ukuran),
                                    dark_image=ImageOps.fit(self.bg_gelap, ukuran), size=ukuran)
        self.bg_label.configure(image=self._bg_img)

    def teks_saldo(self):
        return "Rp ••••••" if self.data.sembunyi_saldo else rupiah(self.data.saldo)

    # ----- Sidebar -----
    def _buat_sidebar(self):
        side = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=SIDEBAR)
        side.grid(row=0, column=0, sticky="ns")
        side.pack_propagate(False)

        self.logo = muat_logo(48)
        merek = ctk.CTkFrame(side, fg_color="transparent")
        merek.pack(padx=24, pady=(30, 0), fill="x")
        if self.logo:
            ctk.CTkLabel(merek, text="", image=self.logo).pack(side="left", padx=(0, 10))
            label(merek, "Tabungin", font=font(26, True), text_color=AKSEN).pack(side="left")
        else:                                   # cadangan kalau file logo tidak ditemukan
            label(merek, "💰 Tabungin", font=font(26, True), text_color=AKSEN).pack(side="left")
        label(side, "Wujudkan impianmu", text_color=ABU).pack(padx=24, pady=(4, 28), fill="x")

        self.nav = {}                           # [MODUL 1] dictionary (tombol menu)
        for kunci, teks in (("impian", "🎯  Tabungan Impian"), ("tercapai", "🏆  Tercapai"),
                            ("topup", "💳  Top Up")):
            self.nav[kunci] = ctk.CTkButton(
                side, text=teks, anchor="w", height=44, corner_radius=12, font=font(15, True),
                fg_color="transparent", hover_color=KOTAK, text_color=TEKS_NAV,
                command=lambda k=kunci: self.tampil(k))   # [MODUL 4] lambda + [MODUL 8] event klik
            self.nav[kunci].pack(padx=16, pady=4, fill="x")

        self.switch = ctk.CTkSwitch(side, text="Mode gelap", progress_color=AKSEN, command=self._ganti_tema)
        self.switch.pack(side="bottom", padx=24, pady=(10, 24), anchor="w")

        kartu = ctk.CTkFrame(side, corner_radius=16, fg_color=AKSEN)
        kartu.pack(side="bottom", padx=16, fill="x")
        atas = ctk.CTkFrame(kartu, fg_color="transparent")
        atas.pack(fill="x", padx=16, pady=(10, 0))
        label(atas, "Saldo dompet", text_color="#dbeafe").pack(side="left")
        self.btn_mata = ctk.CTkButton(atas, text="👁", width=34, height=28, fg_color="transparent",
                                      hover_color=AKSEN_HOVER, command=self.toggle_saldo)
        self.btn_mata.pack(side="right")
        self.lbl_saldo = label(kartu, "", font=font(22, True), text_color="#ffffff")
        self.lbl_saldo.pack(padx=16, pady=(0, 14), fill="x")

    def toggle_saldo(self):
        self.data.sembunyi_saldo = not self.data.sembunyi_saldo
        self.data.simpan()
        self.lbl_saldo.configure(text=self.teks_saldo())
        self.btn_mata.configure(text="🙈" if self.data.sembunyi_saldo else "👁")

    def _ganti_tema(self):
        ctk.set_appearance_mode("dark" if self.switch.get() else "light")

    def tampil(self, nama):
        for f in self.halaman.values():        # [MODUL 3] for
            f.pack_forget()
        self.halaman[nama].pack(fill="both", expand=True)
        for k, b in self.nav.items():
            aktif = k == nama
            b.configure(fg_color=AKSEN if aktif else "transparent",
                        text_color="#ffffff" if aktif else TEKS_NAV)

    # ----- Komponen bersama -----
    def _kepala_halaman(self, f, judul, tombol=None):
        kepala = ctk.CTkFrame(f, fg_color="transparent")
        kepala.pack(fill="x", padx=28, pady=(26, 0))
        label(kepala, judul, font=font(28, True)).pack(side="left")
        if tombol:
            ctk.CTkButton(kepala, text=tombol[0], height=40, corner_radius=12, font=font(14, True),
                          fg_color=AKSEN, hover_color=AKSEN_HOVER, command=tombol[1]).pack(side="right")
        ringkas = label(f, "", text_color=ABU)
        ringkas.pack(padx=28, pady=(2, 8), fill="x")
        daftar = ctk.CTkScrollableFrame(f, fg_color="transparent")
        daftar.pack(fill="both", expand=True, padx=18, pady=(0, 16))
        return ringkas, daftar

    @staticmethod
    def _kosong(master, emoji, judul, sub):
        gambar = gambar_emoji(emoji, 110)
        if gambar:
            ctk.CTkLabel(master, text="", image=gambar).pack(pady=(60, 0))
        else:                                   # cadangan kalau font emoji berwarna tidak ada
            ctk.CTkLabel(master, text=emoji[0], font=font(54)).pack(pady=(60, 0))
        ctk.CTkLabel(master, text=judul, font=font(20, True)).pack()
        ctk.CTkLabel(master, text=sub, text_color=ABU).pack(pady=4)

    @staticmethod
    def _foto_kartu(kartu, item):
        foto = muat_foto(item.foto)
        if foto:
            ctk.CTkLabel(kartu, image=foto, text="").grid(row=0, column=0, padx=16, pady=16)
        else:
            kotak = ctk.CTkFrame(kartu, width=104, height=104, corner_radius=14, fg_color=KOTAK)
            kotak.grid(row=0, column=0, padx=16, pady=16)
            kotak.grid_propagate(False)
            ctk.CTkLabel(kotak, text="🎯", font=font(36)).place(relx=0.5, rely=0.5, anchor="center")

    # ----- Halaman Tabungan Impian -----
    def _halaman_impian(self):
        f = ctk.CTkFrame(self.konten, fg_color="transparent")
        self.lbl_ringkasan, self.daftar = self._kepala_halaman(
            f, "Tabungan Impian", ("+ Tambah Impian", lambda: DialogTambah(self)))
        return f

    def _kartu(self, index, item):
        kartu = ctk.CTkFrame(self.daftar, corner_radius=18, fg_color=KARTU)
        kartu.pack(fill="x", padx=8, pady=8)
        kartu.grid_columnconfigure(1, weight=1)
        self._foto_kartu(kartu, item)

        info = ctk.CTkFrame(kartu, fg_color="transparent")
        info.grid(row=0, column=1, sticky="nsew", pady=14)
        label(info, item.nama, font=font(19, True)).pack(fill="x")
        label(info, f"{item.tipe.capitalize()}  •  {teks_tenggat(item)}", text_color=ABU).pack(fill="x")

        baris = ctk.CTkFrame(info, fg_color="transparent")
        baris.pack(fill="x", pady=(10, 4))
        bar = ctk.CTkProgressBar(baris, height=12, corner_radius=6, progress_color=AKSEN)
        bar.set(item.persen / 100)
        bar.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(baris, text=fmt_persen(item.persen), width=56, font=font(15, True)).pack(side="left", padx=(8, 0))

        label(info, f"{rupiah(item.terkumpul)} dari {rupiah(item.target)}").pack(fill="x")
        teks, warna = teks_saran(item)
        label(info, teks, text_color=warna).pack(fill="x", pady=(4, 0))

        aksi = ctk.CTkFrame(kartu, fg_color="transparent")
        aksi.grid(row=0, column=2, padx=12)
        ctk.CTkButton(aksi, text="Menabung", width=98, height=34, fg_color=AKSEN, hover_color=AKSEN_HOVER,
                      command=lambda i=index: DialogMenabung(self, i)).grid(row=0, column=0, padx=3, pady=3)
        ctk.CTkButton(aksi, text="Tarik Dana", width=98, height=34, fg_color=BIRU, hover_color=BIRU_HOVER,
                      state="normal" if item.terkumpul > 0 else "disabled",
                      command=lambda i=index: DialogTarik(self, i)).grid(row=0, column=1, padx=3, pady=3)
        tombol_abu(aksi, "Riwayat", lambda i=index: DialogRiwayat(self, i),
                   width=98, height=34).grid(row=1, column=0, padx=3, pady=3)
        ctk.CTkButton(aksi, text="Hapus", width=98, height=34, fg_color="transparent", border_width=1,
                      border_color=MERAH, text_color=MERAH, hover_color=KOTAK,
                      command=lambda i=index: self.hapus(i)).grid(row=1, column=1, padx=3, pady=3)

    def hapus(self, index):
        item = self.data.impian[index]

        def aksi():
            self.data.hapus_impian(index)
            self.refresh()

        Konfirmasi(self, "Hapus impian?",
                   f"'{item.nama}' akan dihapus. Uang terkumpul {rupiah(item.terkumpul)} "
                   "dikembalikan ke saldo dompet.", aksi, "Ya, hapus")

    # ----- Halaman Tercapai -----
    def _halaman_tercapai(self):
        f = ctk.CTkFrame(self.konten, fg_color="transparent")
        self.lbl_ringkasan_tercapai, self.daftar_tercapai = self._kepala_halaman(f, "Tercapai 🏆")
        return f

    @staticmethod
    def _chip(master, judul, nilai):
        c = ctk.CTkFrame(master, corner_radius=10, fg_color=KOTAK)
        label(c, judul, text_color=ABU, font=font(11)).pack(padx=10, pady=(6, 0), fill="x")
        label(c, nilai, font=font(13, True)).pack(padx=10, pady=(0, 6), fill="x")
        return c

    def _kartu_tercapai(self, index, item):
        kartu = ctk.CTkFrame(self.daftar_tercapai, corner_radius=18, fg_color=KARTU,
                             border_width=2, border_color=EMAS)
        kartu.pack(fill="x", padx=8, pady=8)
        kartu.grid_columnconfigure(1, weight=1)
        self._foto_kartu(kartu, item)

        info = ctk.CTkFrame(kartu, fg_color="transparent")
        info.grid(row=0, column=1, sticky="nsew", pady=14)
        ctk.CTkLabel(info, text="  🏆  TERCAPAI  ", fg_color=EMAS, text_color="#1f2937",
                     corner_radius=10, height=24, font=font(11, True)).pack(anchor="w", pady=(0, 6))
        label(info, item.nama, font=font(19, True)).pack(fill="x")
        label(info, f"{item.tipe.capitalize()}  •  {item.jumlah_menabung} kali menabung",
              text_color=ABU).pack(fill="x")

        waktu = item.waktu_tercapai
        d = item.durasi_hari
        durasi = "-" if d is None else ("Hari yang sama" if d == 0 else f"{d} hari")
        chips = ctk.CTkFrame(info, fg_color="transparent")
        chips.pack(fill="x", pady=(10, 0))
        for judul, nilai in (("Terkumpul", rupiah(item.target)),
                             ("Tercapai pada", fmt_tanggal(waktu) if waktu else "-"),
                             ("Durasi", durasi)):
            self._chip(chips, judul, nilai).pack(side="left", padx=(0, 8))

        aksi = ctk.CTkFrame(kartu, fg_color="transparent")
        aksi.grid(row=0, column=2, padx=14)
        tombol_abu(aksi, "Riwayat", lambda i=index: DialogRiwayat(self, i), width=98, height=34).pack(pady=3)
        ctk.CTkButton(aksi, text="Hapus", width=98, height=34, fg_color="transparent", border_width=1,
                      border_color=MERAH, text_color=MERAH, hover_color=KOTAK,
                      command=lambda i=index: self.hapus(i)).pack(pady=3)

    # ----- Halaman Top Up -----
    def _halaman_topup(self):
        f = ctk.CTkFrame(self.konten, fg_color="transparent")
        label(f, "Top Up Saldo", font=font(28, True)).pack(padx=28, pady=(26, 0), fill="x")
        label(f, "Simulasi saja, tidak ada uang sungguhan yang berpindah.", text_color=ABU).pack(
            padx=28, pady=(2, 14), fill="x")

        grid = ctk.CTkFrame(f, fg_color="transparent")
        grid.pack(padx=22, fill="x")
        self.tile = {}
        for i, m in enumerate(METODE_TOPUP):
            grid.grid_columnconfigure(i % 3, weight=1)
            b = ctk.CTkButton(
                grid, text=f"  {m}", image=muat_ikon(m, 38), compound="left", height=64,
                corner_radius=14, font=font(17, True), fg_color=BRAND[m], hover_color=BRAND[m],
                border_color=TEKS, command=lambda m=m: self._pilih_metode(m))
            b.grid(row=i // 3, column=i % 3, padx=6, pady=6, sticky="ew")
            self.tile[m] = b
        self._pilih_metode(self.metode)

        label(f, "Nominal top up (Rp)").pack(padx=28, pady=(16, 0), fill="x")
        baris = ctk.CTkFrame(f, fg_color="transparent")
        baris.pack(padx=28, pady=(2, 0), fill="x")
        kapsul, _ = kolom_nominal(baris, self.nominal_topup, lebar=280,
                                  placeholder="10.000 - 100.000.000",
                                  maks=MAKS_TOPUP, saat_lewat=self._batas_topup)
        kapsul.pack(side="left")
        for n in (50_000, 100_000, 200_000, 500_000):
            chip_nominal(baris, rupiah(n), lambda n=n: self.nominal_topup.set(str(n)),
                         width=92).pack(side="left", padx=(8, 0))
        self.lbl_batas = label(f, "", text_color=ABU)
        self.lbl_batas.pack(padx=30, pady=(6, 0), fill="x")
        self._batas_topup(False)

        ctk.CTkButton(f, text="Top Up Sekarang", height=44, width=200, corner_radius=12, font=font(15, True),
                      fg_color=AKSEN, hover_color=AKSEN_HOVER, command=self.lakukan_topup
                      ).pack(padx=28, pady=16, anchor="w")

        label(f, "Top up terakhir", font=font(16, True)).pack(padx=28, fill="x")
        self.list_topup = ctk.CTkScrollableFrame(f, fg_color="transparent")
        self.list_topup.pack(fill="both", expand=True, padx=18, pady=(4, 16))
        return f

    def _batas_topup(self, lewat):
        if lewat:
            self.lbl_batas.configure(
                text=f"⚠️ Maksimal top up {rupiah(MAKS_TOPUP)}. Nominal disesuaikan ke batas.",
                text_color=MERAH)
        else:
            self.lbl_batas.configure(
                text=f"Minimal {rupiah(10_000)}, maksimal {rupiah(MAKS_TOPUP)} per top up.",
                text_color=ABU)

    def _pilih_metode(self, m):
        self.metode = m
        for k, b in self.tile.items():
            b.configure(border_width=4 if k == m else 0)

    def lakukan_topup(self):
        try:
            nominal = parse_nominal(self.nominal_topup.get())
            self.data.top_up(self.metode, nominal)
        except ValueError as e:
            Pesan(self, "Gagal", str(e), galat=True)
            return
        self.nominal_topup.set("")
        self.refresh()
        Pesan(self, "Berhasil ✅", f"Top up {rupiah(nominal)} lewat {self.metode} berhasil (simulasi).")

    # ----- Perbarui tampilan -----
    def refresh(self):
        self.lbl_saldo.configure(text=self.teks_saldo())
        self.btn_mata.configure(text="🙈" if self.data.sembunyi_saldo else "👁")

        semua = list(enumerate(self.data.impian))
        aktif = [(i, it) for i, it in semua if not it.tercapai]
        selesai = sorted(((i, it) for i, it in semua if it.tercapai),
                         key=lambda p: p[1].waktu_tercapai, reverse=True)
        self.nav["tercapai"].configure(text=f"🏆  Tercapai ({len(selesai)})" if selesai else "🏆  Tercapai")

        # [MODUL 7] QUEUE: impian aktif di-enqueue, lalu di-dequeue -> yang pertama dibuat tampil dulu (FIFO)
        antrean = Queue()
        for p in aktif:
            antrean.enqueue(p)

        # Tabungan Impian (yang masih berjalan)
        for w in self.daftar.winfo_children():
            w.destroy()
        if aktif:                           # [MODUL 2] if / else
            self.lbl_ringkasan.configure(
                text=f"{len(aktif)} impian berjalan  •  terkumpul "
                     f"{rupiah(sum(it.terkumpul for _, it in aktif))} dari "
                     f"{rupiah(sum(it.target for _, it in aktif))}")
            while not antrean.kosong():      # [MODUL 3] while
                i, it = antrean.dequeue()
                self._kartu(i, it)
        else:
            self.lbl_ringkasan.configure(text="")
            if selesai:
                self._kosong(self.daftar, ("🎉",), "TAMBAHIN TABUNGAN IMPIAN LU WOI!",
                             "Klik '+ Tambah Impian' untuk menabung lagi.")
            else:
                # muka tutup mulut (cadangan 🤭 kalau 🫢 belum ada di Windows lama)
                self._kosong(self.daftar, ("🫢", "🤭"), "TAMBAHIN TABUNGAN IMPIAN LU WOI!",
                             "Klik '+ Tambah Impian' untuk mulai menabung.")

        # Tercapai
        for w in self.daftar_tercapai.winfo_children():
            w.destroy()
        if selesai:
            self.lbl_ringkasan_tercapai.configure(
                text=f"{len(selesai)} impian tercapai  •  total {rupiah(sum(it.target for _, it in selesai))}")
            for i, it in selesai:
                self._kartu_tercapai(i, it)
        else:
            self.lbl_ringkasan_tercapai.configure(text="")
            self._kosong(self.daftar_tercapai, ("😚", "😗"), "Belum ada yang tercapai dawg",
                         "Terus menabung, impianmu akan muncul di sini.")

        # Top up terakhir
        for w in self.list_topup.winfo_children():
            w.destroy()
        if not self.data.riwayat_topup:
            label(self.list_topup, "Belum ada top up.", text_color=ABU).pack(pady=20)
        for r in reversed(self.data.riwayat_topup):
            baris = ctk.CTkFrame(self.list_topup, corner_radius=12, fg_color=KARTU)
            baris.pack(fill="x", pady=4, padx=4)
            if r["metode"] in BRAND:
                ctk.CTkLabel(baris, image=muat_ikon(r["metode"], 30), text="").pack(
                    side="left", padx=(12, 6), pady=8)
            ctk.CTkLabel(baris, text=r["metode"], font=font(14, True), width=60, anchor="w").pack(side="left")
            label(baris, r["waktu"], text_color=ABU).pack(side="left", padx=6)
            ctk.CTkLabel(baris, text=f"+{rupiah(r['nominal'])}", text_color=AKSEN,
                         font=font(14, True)).pack(side="right", padx=14)


if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    TabunginApp().mainloop()
