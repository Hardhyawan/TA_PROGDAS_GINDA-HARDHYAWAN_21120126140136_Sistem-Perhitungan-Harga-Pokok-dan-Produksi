import math
import tkinter as tk
from tkinter import ttk, messagebox

# 1. KONSTANTA & PENGATURAN AWAL
JUDUL = "HitungHPP"
HARI_DALAM_BULAN = 30

PENGALI_HARGA = {
    "Kompetitif": 1.7, 
    "Standar": 2.0, 
    "Premium": 2.3
}
KONVERSI = {
    ("L", "ml"): 1000, 
    ("kg", "gr"): 1000
}

daftar_bahan = []  # List untuk menyimpan data bahan baku


# 2. FUNGSI BANTU (HELPER FUNCTIONS - Sesuai Modul Fungsi)

def ke_angka(teks): 
    teks = teks.strip().replace(".", "")
    if teks == "":
        return 0.0
    try:
        return float(teks)
    except ValueError:
        raise ValueError(f"'{teks}' bukan angka yang valid.")

def rupiah(angka):
    """Memformat angka menjadi format mata uang Rupiah."""
    return "Rp " + f"{angka:,.0f}".replace(",", ".")



# 3. STRUKTUR DATA & KELAS (OOP Dasar - Modul 5 & 6)
class StackSederhana:
    """Implementasi Stack (LIFO) sederhana untuk fitur Undo."""
    def __init__(self):
        self.data = []

    def push(self, item):
        self.data.append(item)

    def pop(self):
        if len(self.data) == 0:
            return None
        return self.data.pop()


class BahanBaku:
    """Kelas untuk merepresentasikan data bahan baku."""
    def __init__(self, nama, takaran, satuan_pakai, harga, jumlah_beli, satuan_beli):
        self.nama = nama
        self.takaran = takaran
        self.satuan_pakai = satuan_pakai
        self.harga = harga
        self.jumlah_beli = jumlah_beli
        self.satuan_beli = satuan_beli

    def hitung_biaya(self):
        if self.jumlah_beli <= 0:
            raise ValueError("Jumlah beli harus lebih dari 0.")

        faktor = 1
        if self.satuan_beli != self.satuan_pakai:
            faktor = KONVERSI.get((self.satuan_beli, self.satuan_pakai), 1)

        harga_per_satuan = self.harga / (self.jumlah_beli * faktor)
        return harga_per_satuan * self.takaran


class KalkulatorHPP:
    """Kelas untuk menghitung HPP, harga jual, dan BEP."""
    def __init__(self, bahan_list, total_tetap, target_unit):
        self.bahan_list = bahan_list
        self.total_tetap = total_tetap
        self.target_unit = target_unit

    def total_biaya_variabel(self):
        total = 0
        # Menggunakan perulangan for untuk menjumlahkan biaya bahan (Modul 3)
        for bahan in self.bahan_list:
            total += bahan.hitung_biaya()
        return total

    def biaya_tetap_per_unit(self):
        if self.target_unit > 0:
            return self.total_tetap / self.target_unit
        return 0

    def hitung_hpp(self):
        return self.total_biaya_variabel() + self.biaya_tetap_per_unit()

    def hitung_harga_jual(self, jenis):
        pengali = PENGALI_HARGA.get(jenis, 1.7)
        return math.ceil(self.hitung_hpp() * pengali / 1000) * 1000

    def hitung_bep(self, harga_jual):
        variabel = self.total_biaya_variabel()
        margin = harga_jual - variabel
        if margin <= 0:
            return None
        unit = math.ceil(self.total_tetap / margin)
        return unit, unit * harga_jual

    def hitung_proyeksi(self, harga_jual, target_laba):
        variabel = self.total_biaya_variabel()
        margin = harga_jual - variabel
        if margin <= 0:
            return None
        per_bulan = math.ceil((target_laba + self.total_tetap) / margin)
        per_hari = math.ceil(per_bulan / HARI_DALAM_BULAN)
        return per_bulan, per_hari, per_bulan * harga_jual


# 4. KOMPONEN TAMPILAN (UI / TKINTER)
BG, PUTIH, GARIS = "#f4f6fb", "#ffffff", "#e3e7f0"
TEKS, ABU, ABU_TUA = "#0f172a", "#8a94a8", "#4b5563"
BIRU, BIRU_GELAP, BIRU_MUDA = "#2440e0", "#1b32b8", "#e8ecff"
NETRAL, NETRAL_HOVER = "#eef0f6", "#e0e4ef"
MERAH = "#991b1b"
FONT, MONO = "Segoe UI", "Consolas"


class Tombol(tk.Canvas):
    def __init__(self, master, teks, perintah, bg=TEKS, fg="white", hover="#000000", lebar=130):
        super().__init__(master, width=lebar, height=38, bg=master.cget("bg"), highlightthickness=0, cursor="hand2")
        r, w, h = 10, lebar - 1, 37
        titik = [r, 0, w - r, 0, w, 0, w, r, w, h - r, w, h, w - r, h, r, h, 0, h, 0, h - r, 0, r, 0, 0]
        self.bentuk = self.create_polygon(titik, smooth=True, fill=bg, outline=bg)
        self.create_text(lebar / 2, 19, text=teks, fill=fg, font=(FONT, 10, "bold"))
        self.bind("<Enter>", lambda e: self.itemconfig(self.bentuk, fill=hover, outline=hover))
        self.bind("<Leave>", lambda e: self.itemconfig(self.bentuk, fill=bg, outline=bg))
        self.bind("<Button-1>", lambda e: perintah())


class InputField(tk.Entry):
    def __init__(self, master, placeholder=""):
        super().__init__(master, relief="flat", bg=PUTIH, fg=TEKS, font=(FONT, 10),
                         highlightthickness=1, highlightbackground=GARIS, highlightcolor=BIRU, insertbackground=TEKS)
        self.placeholder = placeholder
        self.kosong = False
        self.bind("<FocusIn>", self.saat_fokus)
        self.bind("<FocusOut>", self.saat_lepas)
        self.saat_lepas()

    def saat_fokus(self, event=None):
        if self.kosong:
            self.delete(0, "end")
            self.config(fg=TEKS)
            self.kosong = False

    def saat_lepas(self, event=None):
        if super().get() == "":
            self.insert(0, self.placeholder)
            self.config(fg=ABU)
            self.kosong = True

    def nilai(self):
        return "" if self.kosong else super().get()

    def isi(self, teks):
        self.saat_fokus()
        self.delete(0, "end")
        if teks == "":
            self.saat_lepas()
        else:
            self.insert(0, teks)
            self.config(fg=TEKS)
            self.kosong = False


def buat_kartu(parent, nomor, judul):
    kartu = tk.Frame(parent, bg=PUTIH, highlightthickness=1, highlightbackground=GARIS)
    kartu.pack(fill="x", pady=(0, 14))
    kepala = tk.Frame(kartu, bg=PUTIH)
    kepala.pack(fill="x", padx=20, pady=(18, 8))
    tk.Label(kepala, text=nomor, bg=NETRAL, fg=ABU_TUA, font=(MONO, 8, "bold"), padx=6, pady=2).pack(side="left")
    tk.Label(kepala, text=judul, bg=PUTIH, fg=TEKS, font=(FONT, 12, "bold")).pack(side="left", padx=10)
    isi = tk.Frame(kartu, bg=PUTIH)
    isi.pack(fill="x", padx=20, pady=(0, 18))
    return isi


def buat_sel(parent, label, placeholder, baris, kolom):
    sel = tk.Frame(parent, bg=PUTIH)
    sel.grid(row=baris, column=kolom, sticky="ew", padx=(0, 10), pady=4)
    tk.Label(sel, text=label.upper(), bg=PUTIH, fg=ABU, font=(MONO, 8)).pack(anchor="w")
    kotak = InputField(sel, placeholder)
    kotak.pack(fill="x", ipady=7, pady=(3, 0))
    return kotak


def buat_pilihan(parent, label, pilihan, baris, kolom):
    sel = tk.Frame(parent, bg=PUTIH)
    sel.grid(row=baris, column=kolom, sticky="ew", padx=(0, 10), pady=4)
    tk.Label(sel, text=label.upper(), bg=PUTIH, fg=ABU, font=(MONO, 8)).pack(anchor="w")
    combo = ttk.Combobox(sel, values=pilihan, state="readonly", font=(FONT, 10))
    combo.current(0)
    combo.pack(fill="x", ipady=4, pady=(3, 0))
    return combo


def garis_putus(parent):
    garis = tk.Canvas(parent, height=2, bg=PUTIH, highlightthickness=0)
    garis.create_line(0, 1, 2000, 1, fill=GARIS, dash=(4, 4))
    return garis


# 5. KELAS APLIKASI UTAMA (USER INTERFACE)

class AplikasiHPP(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(JUDUL)
        self.geometry("1180x800")
        self.minsize(900, 600)
        self.configure(bg=BG)

        self.undo_stack = StackSederhana()
        self.jenis_pilihan = "Kompetitif"

        self.atur_gaya()
        self.buat_kerangka()
        self.buat_kolom_kiri()
        self.buat_kolom_kanan()
        self.hitung()

    def atur_gaya(self):
        gaya = ttk.Style(self)
        gaya.theme_use("clam")
        gaya.configure("Treeview", background=PUTIH, fieldbackground=PUTIH, foreground=TEKS, rowheight=28, borderwidth=0, font=(FONT, 10))
        gaya.configure("Treeview.Heading", background=NETRAL, foreground=ABU_TUA, relief="flat", font=(FONT, 9, "bold"), padding=6)
        gaya.configure("TCombobox", fieldbackground=PUTIH, background=PUTIH, bordercolor=GARIS, padding=4)

    def buat_kerangka(self):
        self.kanvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        scroll = ttk.Scrollbar(self, orient="vertical", command=self.kanvas.yview)
        self.kanvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.kanvas.pack(side="left", fill="both", expand=True)
        
        self.halaman = tk.Frame(self.kanvas, bg=BG)
        self.jendela = self.kanvas.create_window((0, 0), window=self.halaman, anchor="n")
        self.halaman.bind("<Configure>", lambda e: self.kanvas.configure(scrollregion=self.kanvas.bbox("all")))
        self.kanvas.bind("<Configure>", self.atur_lebar)
        self.bind_all("<MouseWheel>", lambda e: self.kanvas.yview_scroll(-1 if e.delta > 0 else 1, "units"))
        self.halaman.grid_columnconfigure(0, weight=3, uniform="k")
        self.halaman.grid_columnconfigure(1, weight=2, uniform="k")

        hero = tk.Frame(self.halaman, bg=BG)
        hero.grid(row=0, column=0, columnspan=2, sticky="w", pady=(26, 16))
        tk.Label(hero, text="KALKULATOR HPP PRODUK JADI", bg=BG, fg=BIRU, font=(MONO, 9, "bold")).pack(anchor="w")
        tk.Label(hero, text="Hitung HPP minuman & makanan saji.", bg=BG, fg=TEKS, font=(FONT, 26, "bold"), justify="left").pack(anchor="w", pady=(6, 4))

    def atur_lebar(self, event):
        self.kanvas.itemconfig(self.jendela, width=min(event.width - 20, 1100))
        self.kanvas.coords(self.jendela, event.width / 2, 0)

    def buat_kolom_kiri(self):
        kiri = tk.Frame(self.halaman, bg=BG)
        kiri.grid(row=1, column=0, sticky="new", padx=(0, 16))

        # Bagian 1: Data Produk
        k1 = buat_kartu(kiri, "01", "Data produk")
        k1.grid_columnconfigure(0, weight=1)
        self.e_produk = buat_sel(k1, "Nama produk", "", 0, 0)

        # Bagian 2: Bahan Baku
        k2 = buat_kartu(kiri, "02", "Bahan baku (biaya variabel)")
        k2.grid_columnconfigure((0, 1, 2), weight=1, uniform="b")
        self.e_nama = buat_sel(k2, "Nama bahan", "", 0, 0)
        self.e_takaran = buat_sel(k2, "Takaran pakai", "", 0, 1)
        self.c_pakai = buat_pilihan(k2, "Satuan pakai", ["ml", "gr", "pcs"], 0, 2)
        self.e_harga = buat_sel(k2, "Harga beli (Rp)", "", 1, 0)
        self.e_jumlah = buat_sel(k2, "Jumlah beli", "", 1, 1)
        self.c_beli = buat_pilihan(k2, "Satuan beli", ["ml", "L", "gr", "kg", "pcs"], 1, 2)

        tombol = tk.Frame(k2, bg=PUTIH)
        tombol.grid(row=2, column=0, columnspan=3, sticky="w", pady=(8, 10))
        Tombol(tombol, "+  Tambah bahan", self.tambah_bahan, bg=BIRU, hover=BIRU_GELAP, lebar=150).pack(side="left")
        Tombol(tombol, "Undo", self.undo_bahan, bg=NETRAL, fg=TEKS, hover=NETRAL_HOVER, lebar=80).pack(side="left", padx=8)

        wadah = tk.Frame(k2, highlightthickness=1, highlightbackground=GARIS)
        wadah.grid(row=3, column=0, columnspan=3, sticky="ew")
        self.tabel = ttk.Treeview(wadah, columns=("nama", "takaran", "harga", "biaya"), show="headings", height=5)
        for kolom, judul, lebar in [("nama", "BAHAN", 190), ("takaran", "TAKARAN", 90), ("harga", "HARGA BELI", 110), ("biaya", "BIAYA", 110)]:
            self.tabel.heading(kolom, text=judul)
            self.tabel.column(kolom, width=lebar)
        self.tabel.pack(fill="x")

        # Bagian 3: Biaya Tetap
        k3 = buat_kartu(kiri, "03", "Biaya tetap per bulan")
        k3.grid_columnconfigure((0, 1), weight=1, uniform="t")
        self.e_sewa = buat_sel(k3, "Sewa tempat (Rp)", "", 0, 0)
        self.e_gaji = buat_sel(k3, "Gaji karyawan (Rp)", "", 0, 1)
        self.e_listrik = buat_sel(k3, "Listrik & air (Rp)", "", 1, 0)
        self.e_susut = buat_sel(k3, "Penyusutan alat (Rp)", "", 1, 1)
        self.e_target = buat_sel(k3, "Target penjualan (unit/bulan)", "", 2, 0)
        self.e_laba = buat_sel(k3, "Target laba per bulan (Rp)", "", 2, 1)
        self.e_target.isi("1000")
        self.e_laba.isi("10000000")

        self.kotak_tetap = [self.e_sewa, self.e_gaji, self.e_listrik, self.e_susut]
        for kotak in self.kotak_tetap + [self.e_target, self.e_laba]:
            kotak.bind("<KeyRelease>", lambda e: self.hitung())

    def buat_kolom_kanan(self):
        kanan = tk.Frame(self.halaman, bg=BG)
        kanan.grid(row=1, column=1, sticky="new")

        nota = tk.Frame(kanan, bg=PUTIH, highlightthickness=1, highlightbackground=GARIS)
        nota.pack(fill="x", pady=(0, 14))
        tk.Label(nota, text="NOTA PERHITUNGAN", bg=PUTIH, fg=ABU, font=(MONO, 8)).pack(anchor="w", padx=20, pady=(18, 0))
        tk.Label(nota, text="Rincian HPP", bg=PUTIH, fg=TEKS, font=(FONT, 14, "bold")).pack(anchor="w", padx=20)
        garis_putus(nota).pack(fill="x", padx=20, pady=12)

        rincian = tk.Frame(nota, bg=PUTIH)
        rincian.pack(fill="x", padx=20)
        rincian.grid_columnconfigure(1, weight=1)
        tk.Label(rincian, text="Biaya variabel / produk", bg=PUTIH, fg=ABU_TUA, font=(FONT, 10)).grid(row=0, column=0, sticky="w", pady=3)
        self.lbl_var = tk.Label(rincian, text="Rp 0", bg=PUTIH, fg=TEKS, font=(MONO, 10))
        self.lbl_var.grid(row=0, column=1, sticky="e")
        tk.Label(rincian, text="Alokasi biaya tetap", bg=PUTIH, fg=ABU_TUA, font=(FONT, 10)).grid(row=1, column=0, sticky="w", pady=3)
        self.lbl_tetap = tk.Label(rincian, text="Rp 0", bg=PUTIH, fg=TEKS, font=(MONO, 10))
        self.lbl_tetap.grid(row=1, column=1, sticky="e")

        garis_putus(nota).pack(fill="x", padx=20, pady=12)
        total = tk.Frame(nota, bg=PUTIH)
        total.pack(fill="x", padx=20)
        tk.Label(total, text="TOTAL HPP", bg=PUTIH, fg=ABU_TUA, font=(MONO, 9, "bold")).pack(side="left")
        self.lbl_hpp = tk.Label(total, text="Rp 0", bg=PUTIH, fg=BIRU, font=(FONT, 20, "bold"))
        self.lbl_hpp.pack(side="right")
        self.lbl_pesan = tk.Label(nota, text="", bg=PUTIH, fg=MERAH, font=(FONT, 9), wraplength=320, justify="left")
        self.lbl_pesan.pack(anchor="w", padx=20, pady=(4, 0))

        tk.Label(nota, text="SARAN HARGA JUAL (KLIK UNTUK MEMILIH)", bg=PUTIH, fg=ABU, font=(MONO, 8)).pack(anchor="w", padx=20, pady=(12, 4))
        wadah_saran = tk.Frame(nota, bg=PUTIH)
        wadah_saran.pack(fill="x", padx=20)
        
        self.kotak_saran = {}
        for jenis in PENGALI_HARGA:
            kotak = tk.Frame(wadah_saran, bg=PUTIH, highlightthickness=1, highlightbackground=GARIS, cursor="hand2")
            kotak.pack(fill="x", pady=3)
            kotak.grid_columnconfigure(1, weight=1)
            lbl_nama = tk.Label(kotak, text=jenis, bg=PUTIH, fg=TEKS, font=(FONT, 10, "bold"))
            lbl_harga = tk.Label(kotak, text="Rp 0", bg=PUTIH, fg=BIRU, font=(FONT, 12, "bold"))
            lbl_detail = tk.Label(kotak, text="", bg=PUTIH, fg=ABU_TUA, font=(MONO, 8))
            lbl_nama.grid(row=0, column=0, sticky="w", padx=10, pady=(8, 0))
            lbl_harga.grid(row=0, column=1, sticky="e", padx=10, pady=(8, 0))
            lbl_detail.grid(row=1, column=0, columnspan=2, sticky="w", padx=10, pady=(0, 8))
            for widget in (kotak, lbl_nama, lbl_harga, lbl_detail):
                widget.bind("<Button-1>", lambda e, j=jenis: self.pilih_jenis(j))
            self.kotak_saran[jenis] = (kotak, lbl_harga, lbl_detail)

        tk.Label(nota, text="BEP & PROYEKSI LABA", bg=PUTIH, fg=ABU, font=(MONO, 8)).pack(anchor="w", padx=20, pady=(14, 4))
        biru = tk.Frame(nota, bg=BIRU)
        biru.pack(fill="x", padx=20)
        biru.grid_columnconfigure(1, weight=1)
        
        self.nilai_bep = {}
        for i, (teks, kunci) in enumerate([("BEP (unit / bulan)", "bep_unit"), ("BEP (rupiah)", "bep_rp"), ("Harus jual / hari", "per_hari"), ("Harus jual / bulan", "per_bulan"), ("Omzet / bulan", "omzet")]):
            tk.Label(biru, text=teks, bg=BIRU, fg=BIRU_MUDA, font=(FONT, 10)).grid(row=i, column=0, sticky="w", padx=14, pady=(10 if i == 0 else 3, 3 if i < 4 else 10))
            lbl = tk.Label(biru, text="-", bg=BIRU, fg="white", font=(MONO, 10, "bold"))
            lbl.grid(row=i, column=1, sticky="e", padx=14, pady=(10 if i == 0 else 3, 3 if i < 4 else 10))
            self.nilai_bep[kunci] = lbl

        aksi = tk.Frame(nota, bg=PUTIH)
        aksi.pack(fill="x", padx=20, pady=18)
        Tombol(aksi, "Hitung HPP", self.hitung, bg=TEKS, lebar=130).pack(side="left")
        Tombol(aksi, "Reset", self.reset, bg=NETRAL, fg=TEKS, hover=NETRAL_HOVER, lebar=80).pack(side="left", padx=8)

    def tambah_bahan(self):
        try:
            nama = self.e_nama.nilai().strip()
            if nama == "":
                raise ValueError("Nama bahan tidak boleh kosong.")
            
            bahan = BahanBaku(
                nama=nama,
                takaran=ke_angka(self.e_takaran.nilai()),
                satuan_pakai=self.c_pakai.get(),
                harga=ke_angka(self.e_harga.nilai()),
                jumlah_beli=ke_angka(self.e_jumlah.nilai()),
                satuan_beli=self.c_beli.get()
            )
            bahan.hitung_biaya()
        except ValueError as error:
            messagebox.showwarning("Input Salah", str(error))
            return

        daftar_bahan.append(bahan)
        self.undo_stack.push(bahan)
        self.isi_tabel()
        
        for kotak in (self.e_nama, self.e_takaran, self.e_harga, self.e_jumlah):
            kotak.isi("")
        self.hitung()

    def undo_bahan(self):
        bahan = self.undo_stack.pop()
        if bahan is None or bahan not in daftar_bahan:
            messagebox.showinfo("Undo", "Tidak ada bahan yang bisa di-undo.")
            return
        daftar_bahan.remove(bahan)
        self.isi_tabel()
        self.hitung()

    def isi_tabel(self):
        for baris in self.tabel.get_children():
            self.tabel.delete(baris)
        for b in daftar_bahan:
            self.tabel.insert("", "end", values=(b.nama, f"{b.takaran:g} {b.satuan_pakai}", rupiah(b.harga), rupiah(b.hitung_biaya())))

    def pilih_jenis(self, jenis):
        self.jenis_pilihan = jenis
        self.hitung()

    def warnai_saran(self):
        for jenis, (kotak, lbl_harga, lbl_detail) in self.kotak_saran.items():
            aktif = (jenis == self.jenis_pilihan)
            bg = BIRU_MUDA if aktif else PUTIH
            kotak.config(bg=bg, highlightbackground=BIRU if aktif else GARIS)
            for widget in kotak.winfo_children():
                widget.config(bg=bg)

    def hitung(self):
        try:
            total_tetap = 0
            for kotak in self.kotak_tetap:
                total_tetap += ke_angka(kotak.nilai())
                
            target_unit = ke_angka(self.e_target.nilai())
            target_laba = ke_angka(self.e_laba.nilai())
            
            if target_unit <= 0:
                raise ValueError("Target penjualan harus lebih dari 0.")
                
            kalkulator = KalkulatorHPP(daftar_bahan, total_tetap, target_unit)
            hpp = kalkulator.hitung_hpp()
        except ValueError as error:
            self.lbl_pesan.config(text=str(error))
            return
            
        self.lbl_pesan.config(text="")
        self.lbl_var.config(text=rupiah(kalkulator.total_biaya_variabel()))
        self.lbl_tetap.config(text=rupiah(kalkulator.biaya_tetap_per_unit()))
        self.lbl_hpp.config(text=rupiah(hpp))

        for jenis, (kotak, lbl_harga, lbl_detail) in self.kotak_saran.items():
            harga_jual = kalkulator.hitung_harga_jual(jenis)
            margin = ((harga_jual - hpp) / harga_jual * 100) if harga_jual > 0 else 0
            lbl_harga.config(text=rupiah(harga_jual))
            lbl_detail.config(text=f"Profit {rupiah(harga_jual - hpp)}  |  Margin {margin:.1f}%")
            
        self.warnai_saran()

        harga_jual = kalkulator.hitung_harga_jual(self.jenis_pilihan)
        bep = kalkulator.hitung_bep(harga_jual)
        proyeksi = kalkulator.hitung_proyeksi(harga_jual, target_laba)
        
        if harga_jual > 0 and bep is None:
            self.lbl_pesan.config(text="Harga jual di bawah biaya variabel, BEP tidak bisa dihitung.")

        if bep is None:
            for lbl in self.nilai_bep.values():
                lbl.config(text="-")
        else:
            self.nilai_bep["bep_unit"].config(text=f"{bep[0]} unit")
            self.nilai_bep["bep_rp"].config(text=rupiah(bep[1]))
            self.nilai_bep["per_hari"].config(text=f"{proyeksi[1]} pcs")
            self.nilai_bep["per_bulan"].config(text=f"{proyeksi[0]} pcs")
            self.nilai_bep["omzet"].config(text=rupiah(proyeksi[2]))

    def reset(self):
        daftar_bahan.clear()
        self.undo_stack = StackSederhana()
        self.jenis_pilihan = "Kompetitif"
        self.isi_tabel()
        
        for kotak in (self.e_produk, self.e_nama, self.e_takaran, self.e_harga, self.e_jumlah,
                      self.e_sewa, self.e_gaji, self.e_listrik, self.e_susut):
            kotak.isi("")
            
        self.e_target.isi("1000")
        self.e_laba.isi("10000000")
        self.hitung()


if __name__ == "__main__":
    AplikasiHPP().mainloop()