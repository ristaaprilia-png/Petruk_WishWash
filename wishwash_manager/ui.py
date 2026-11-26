"""
ui.py
-----
Class AplikasiUI: antarmuka grafis (tkinter) untuk WishWash Order Manager.

UI hanya mengatur tampilan dan menerima input; semua logika data (pencarian,
pengurutan, validasi, penyimpanan) dipanggil dari PesananService.
"""

import tkinter as tk  # tkinter: library GUI bawaan Python untuk membuat jendela dan tombol
from tkinter import ttk, messagebox  # ttk: widget bergaya modern (tabel, combobox); messagebox: kotak pesan
from datetime import date  # datetime.date: tanggal hari ini sebagai nilai bawaan

from services import KOLOM, filter_pesanan, hitung_total  # modul buatan sendiri: daftar kolom dan fungsi pengolah data
from validasi import LAYANAN_HARGA, DAFTAR_STATUS  # modul buatan sendiri: konstanta layanan dan status

# Judul kolom yang tampil di tabel dan lebar masing-masing kolom (piksel).
JUDUL_KOLOM = {
    "id_pesanan": "ID", "nama_pelanggan": "Nama Pelanggan", "layanan": "Layanan",
    "jumlah": "Jumlah", "harga_satuan": "Harga Satuan", "total": "Total",
    "status": "Status", "tanggal_masuk": "Tanggal Masuk",
}
LEBAR_KOLOM = {
    "id_pesanan": 80, "nama_pelanggan": 190, "layanan": 110, "jumlah": 70,
    "harga_satuan": 100, "total": 100, "status": 90, "tanggal_masuk": 110,
}
# Kebalikan JUDUL_KOLOM: dari judul yang tampil ke nama kolom data.
KOLOM_DARI_JUDUL = {judul: kolom for kolom, judul in JUDUL_KOLOM.items()}

# Warna tema aplikasi (biru muda). Ganti kode hex di sini untuk mengubah warnanya.
WARNA_LATAR = "#DCEBFA"      # latar jendela dan panel
WARNA_JUDUL = "#1F3A5F"      # teks judul panel
WARNA_HEADER_TABEL = "#B9D4F0"  # baris judul kolom tabel


def format_rupiah(angka):
    """Mengubah angka menjadi teks rupiah, contoh 48000 -> 'Rp48.000'."""
    return "Rp" + f"{angka:,}".replace(",", ".")


class AplikasiUI:
    """Jendela utama aplikasi: tabel pesanan, pencarian, pengurutan, dan form input."""

    def __init__(self, root, service, peringatan=None):
        """Menyimpan service, menyiapkan keadaan tampilan awal, lalu membangun jendela."""
        self.root = root
        self.service = service
        # Keadaan tampilan saat ini (dipakai ulang setiap kali tabel disegarkan)
        self.kata_cari = ""
        self.mode_cari = "Nama"
        self.filter_status = "Semua"
        self.kolom_urut = "id_pesanan"
        self.menurun = False

        self._bangun_ui()
        self.segarkan()
        if peringatan:
            messagebox.showwarning("Peringatan data", "\n".join(peringatan))

    # ------------------------------------------------------------------
    # Pembuatan tampilan
    # ------------------------------------------------------------------
    def _atur_tema(self):
        """Memberi warna biru muda pada jendela, panel, dan judul kolom tabel."""
        gaya = ttk.Style(self.root)
        gaya.theme_use("clam")  # tema "clam" mengizinkan warna kustom di semua sistem
        self.root.configure(bg=WARNA_LATAR)
        gaya.configure(".", background=WARNA_LATAR)
        gaya.configure("TLabelframe", background=WARNA_LATAR)
        gaya.configure("TLabelframe.Label", background=WARNA_LATAR, foreground=WARNA_JUDUL)
        gaya.configure("Treeview.Heading", background=WARNA_HEADER_TABEL, foreground=WARNA_JUDUL)
        gaya.configure("Treeview", rowheight=24)

    def _bangun_ui(self):
        """Menyusun seluruh komponen jendela."""
        self._atur_tema()
        self.root.title("WishWash Order Manager")
        self.root.geometry("1020x680")
        self.root.minsize(920, 600)

        # --- Panel cari & filter ---
        panel_cari = ttk.LabelFrame(self.root, text="Cari dan Filter")
        panel_cari.pack(fill="x", padx=10, pady=(10, 4))
        self.var_kata = tk.StringVar()
        self.var_mode = tk.StringVar(value="Nama")
        self.var_filter = tk.StringVar(value="Semua")

        ttk.Label(panel_cari, text="Kata kunci:").grid(row=0, column=0, padx=6, pady=6)
        kolom_cari = ttk.Entry(panel_cari, textvariable=self.var_kata, width=26)
        kolom_cari.grid(row=0, column=1, padx=4)
        kolom_cari.bind("<Return>", lambda _e: self.cari())
        ttk.Combobox(panel_cari, textvariable=self.var_mode, state="readonly",
                     values=["Nama", "ID (tepat)"], width=11).grid(row=0, column=2, padx=4)
        ttk.Button(panel_cari, text="Cari", command=self.cari).grid(row=0, column=3, padx=4)
        ttk.Label(panel_cari, text="Status:").grid(row=0, column=4, padx=(16, 4))
        pilih_status = ttk.Combobox(panel_cari, textvariable=self.var_filter, state="readonly",
                                    values=["Semua"] + DAFTAR_STATUS, width=11)
        pilih_status.grid(row=0, column=5, padx=4)
        pilih_status.bind("<<ComboboxSelected>>", lambda _e: self.terapkan_filter())
        ttk.Button(panel_cari, text="Reset", command=self.reset).grid(row=0, column=6, padx=10)

        # --- Panel pengurutan ---
        panel_urut = ttk.LabelFrame(self.root, text="Urutkan")
        panel_urut.pack(fill="x", padx=10, pady=4)
        self.var_urut = tk.StringVar(value=JUDUL_KOLOM["id_pesanan"])
        self.var_arah = tk.StringVar(value="naik")
        ttk.Label(panel_urut, text="Berdasarkan:").grid(row=0, column=0, padx=6, pady=6)
        ttk.Combobox(panel_urut, textvariable=self.var_urut, state="readonly",
                     values=[JUDUL_KOLOM[k] for k in KOLOM], width=16).grid(row=0, column=1, padx=4)
        ttk.Radiobutton(panel_urut, text="Naik", variable=self.var_arah, value="naik").grid(row=0, column=2, padx=6)
        ttk.Radiobutton(panel_urut, text="Turun", variable=self.var_arah, value="turun").grid(row=0, column=3, padx=6)
        ttk.Button(panel_urut, text="Urutkan", command=self.urutkan).grid(row=0, column=4, padx=10)

        # --- Tabel data ---
        bingkai_tabel = ttk.Frame(self.root)
        bingkai_tabel.pack(fill="both", expand=True, padx=10, pady=4)
        self.tabel = ttk.Treeview(bingkai_tabel, columns=KOLOM, show="headings", selectmode="browse")
        for kolom in KOLOM:
            # lambda dengan nilai bawaan agar tiap judul kolom memanggil kolomnya sendiri
            self.tabel.heading(kolom, text=JUDUL_KOLOM[kolom],
                               command=lambda k=kolom: self.urut_dari_judul(k))
            rata = "e" if kolom in ("jumlah", "harga_satuan", "total") else "w"
            self.tabel.column(kolom, width=LEBAR_KOLOM[kolom], anchor=rata)
        gulir = ttk.Scrollbar(bingkai_tabel, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=gulir.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        gulir.pack(side="right", fill="y")

        # --- Panel kelola pesanan terpilih ---
        panel_kelola = ttk.LabelFrame(self.root, text="Kelola Pesanan Terpilih")
        panel_kelola.pack(fill="x", padx=10, pady=4)
        self.var_status_baru = tk.StringVar(value=DAFTAR_STATUS[1])
        ttk.Label(panel_kelola, text="Status baru:").grid(row=0, column=0, padx=6, pady=6)
        ttk.Combobox(panel_kelola, textvariable=self.var_status_baru, state="readonly",
                     values=DAFTAR_STATUS, width=12).grid(row=0, column=1, padx=4)
        ttk.Button(panel_kelola, text="Ubah Status", command=self.ubah_status).grid(row=0, column=2, padx=8)
        ttk.Button(panel_kelola, text="Hapus Pesanan", command=self.hapus).grid(row=0, column=3, padx=8)

        # --- Form tambah pesanan ---
        form = ttk.LabelFrame(self.root, text="Tambah Pesanan Baru")
        form.pack(fill="x", padx=10, pady=4)
        self.var_nama = tk.StringVar()
        self.var_layanan = tk.StringVar()
        self.var_jumlah = tk.StringVar()
        self.var_harga = tk.StringVar()
        self.var_tanggal = tk.StringVar(value=date.today().isoformat())

        ttk.Label(form, text="Nama pelanggan:").grid(row=0, column=0, padx=6, pady=4, sticky="e")
        ttk.Entry(form, textvariable=self.var_nama, width=26).grid(row=0, column=1, padx=4)
        ttk.Label(form, text="Layanan:").grid(row=0, column=2, padx=6, sticky="e")
        pilih_layanan = ttk.Combobox(form, textvariable=self.var_layanan, state="readonly",
                                     values=list(LAYANAN_HARGA), width=16)
        pilih_layanan.grid(row=0, column=3, padx=4)
        pilih_layanan.bind("<<ComboboxSelected>>", lambda _e: self._isi_harga_standar())
        ttk.Label(form, text="Jumlah (kg/item):").grid(row=1, column=0, padx=6, pady=4, sticky="e")
        ttk.Entry(form, textvariable=self.var_jumlah, width=12).grid(row=1, column=1, padx=4, sticky="w")
        ttk.Label(form, text="Harga satuan (Rp):").grid(row=1, column=2, padx=6, sticky="e")
        ttk.Entry(form, textvariable=self.var_harga, width=12).grid(row=1, column=3, padx=4, sticky="w")
        ttk.Label(form, text="Tanggal (YYYY-MM-DD):").grid(row=1, column=4, padx=6, sticky="e")
        ttk.Entry(form, textvariable=self.var_tanggal, width=14).grid(row=1, column=5, padx=4)
        ttk.Button(form, text="Tambah", command=self.tambah).grid(row=0, column=5, padx=10)

        # --- Bilah status ---
        self.var_info = tk.StringVar()
        ttk.Label(self.root, textvariable=self.var_info, relief="sunken", anchor="w").pack(
            fill="x", side="bottom", padx=10, pady=(4, 10))

    # ------------------------------------------------------------------
    # Menampilkan data
    # ------------------------------------------------------------------
    def segarkan(self):
        """
        Menghitung data yang ditampilkan: filter status -> pencarian -> pengurutan,
        lalu mengisi ulang tabel dan bilah status.
        """
        data = self.service.semua()
        if self.filter_status != "Semua":
            data = filter_pesanan(data, status=self.filter_status)
        if self.kata_cari:
            if self.mode_cari == "Nama":
                data = self.service.cari_nama(self.kata_cari, data)
            else:
                ditemukan = self.service.cari_id(self.kata_cari)
                data = [p for p in data if ditemukan and p.id_pesanan == ditemukan.id_pesanan]
        data = self.service.urutkan(data, self.kolom_urut, self.menurun)

        self.tabel.delete(*self.tabel.get_children())
        for p in data:
            self.tabel.insert("", "end", iid=p.id_pesanan, values=(
                p.id_pesanan, p.nama_pelanggan, p.layanan, f"{p.jumlah:g}",
                format_rupiah(p.harga_satuan), format_rupiah(p.total),
                p.status, p.tanggal_masuk))
        self._perbarui_judul_kolom()
        semua = len(self.service.semua())
        self.var_info.set(f" Menampilkan {len(data)} dari {semua} pesanan  |  "
                          f"Pendapatan yang tampil: {format_rupiah(hitung_total(*data))}")

    def _perbarui_judul_kolom(self):
        """Memberi tanda panah (^ naik, v turun) pada judul kolom yang sedang dipakai mengurutkan."""
        for kolom in KOLOM:
            teks = JUDUL_KOLOM[kolom]
            if kolom == self.kolom_urut:
                teks += "  v" if self.menurun else "  ^"
            self.tabel.heading(kolom, text=teks)

    # ------------------------------------------------------------------
    # Aksi pencarian, filter, dan pengurutan
    # ------------------------------------------------------------------
    def cari(self):
        """Menjalankan pencarian berdasarkan kata kunci dan mode yang dipilih."""
        self.kata_cari = self.var_kata.get().strip()
        self.mode_cari = "Nama" if self.var_mode.get() == "Nama" else "ID"
        self.segarkan()

    def terapkan_filter(self):
        """Menyaring tabel berdasarkan status."""
        self.filter_status = self.var_filter.get()
        self.segarkan()

    def reset(self):
        """Menghapus pencarian dan filter, menampilkan semua data."""
        self.var_kata.set("")
        self.var_filter.set("Semua")
        self.kata_cari, self.filter_status = "", "Semua"
        self.segarkan()

    def urutkan(self):
        """Mengurutkan sesuai kolom dan arah yang dipilih di panel Urutkan."""
        self.kolom_urut = KOLOM_DARI_JUDUL[self.var_urut.get()]
        self.menurun = (self.var_arah.get() == "turun")
        self.segarkan()

    def urut_dari_judul(self, kolom):
        """Klik judul kolom: urutkan menurut kolom itu; klik lagi membalik arah."""
        if self.kolom_urut == kolom:
            self.menurun = not self.menurun
        else:
            self.kolom_urut, self.menurun = kolom, False
        self.var_urut.set(JUDUL_KOLOM[kolom])
        self.var_arah.set("turun" if self.menurun else "naik")
        self.segarkan()

    # ------------------------------------------------------------------
    # Aksi tambah, ubah status, hapus
    # ------------------------------------------------------------------
    def _isi_harga_standar(self):
        """Mengisi kolom harga dengan harga standar layanan yang dipilih."""
        self.var_harga.set(str(LAYANAN_HARGA.get(self.var_layanan.get(), "")))

    def _pesanan_terpilih(self):
        """Mengembalikan ID pesanan yang dipilih di tabel, atau None (dengan pesan)."""
        pilihan = self.tabel.selection()
        if not pilihan:
            messagebox.showinfo("Pilih pesanan", "Klik satu baris pesanan di tabel dulu.")
            return None
        return pilihan[0]

    def tambah(self):
        """Menambah pesanan dari form. Kesalahan input ditampilkan sebagai pesan, bukan crash."""
        try:
            pesanan = self.service.tambah(
                nama_pelanggan=self.var_nama.get(),
                layanan=self.var_layanan.get(),
                jumlah=self.var_jumlah.get(),
                harga_satuan=self.var_harga.get().strip() or None,
                tanggal_masuk=self.var_tanggal.get().strip() or None,
            )
        except ValueError as galat:
            messagebox.showerror("Input tidak valid", str(galat))
            return
        except OSError as galat:
            messagebox.showerror("Gagal menyimpan", f"Data tidak dapat disimpan: {galat}")
            return
        for variabel in (self.var_nama, self.var_jumlah, self.var_harga):
            variabel.set("")
        self.var_layanan.set("")
        self.segarkan()
        messagebox.showinfo("Berhasil", f"Pesanan {pesanan.id_pesanan} ditambahkan.")

    def ubah_status(self):
        """Mengubah status pesanan yang dipilih."""
        id_pesanan = self._pesanan_terpilih()
        if id_pesanan is None:
            return
        try:
            self.service.ubah_status(id_pesanan, self.var_status_baru.get())
        except (ValueError, OSError) as galat:
            messagebox.showerror("Gagal mengubah status", str(galat))
            return
        self.segarkan()

    def hapus(self):
        """Menghapus pesanan yang dipilih setelah konfirmasi."""
        id_pesanan = self._pesanan_terpilih()
        if id_pesanan is None:
            return
        if not messagebox.askyesno("Konfirmasi", f"Hapus pesanan {id_pesanan}?"):
            return
        try:
            self.service.hapus(id_pesanan)
        except (ValueError, OSError) as galat:
            messagebox.showerror("Gagal menghapus", str(galat))
            return
        self.segarkan()
