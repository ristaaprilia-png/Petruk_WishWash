"""
storage.py
----------
Class PesananStorage: membaca dan menulis data pesanan ke berkas teks
supaya data tidak hilang saat aplikasi ditutup.

Seluruh operasi berkas memakai konteks manager `with open()` dengan mode:
    'r' -> memuat data      'w' -> menyimpan ulang seluruh data
    'a' -> menambah satu baris    'x' -> membuat berkas baru bila belum ada
"""

import csv  # csv: library bawaan untuk membaca dan menulis berkas tabel (.csv)
import os  # os: library bawaan untuk path berkas, folder, dan ukuran berkas

from services import KOLOM, Pesanan  # modul buatan sendiri: daftar kolom dan class Pesanan


class PesananStorage:
    """Penyimpanan data pesanan ke berkas pada `path`."""

    def __init__(self, path):
        """Menyimpan lokasi berkas data."""
        self.path = path

    def muat(self):
        """
        Membaca seluruh pesanan dari berkas (mode 'r').
        Mengembalikan (daftar_pesanan, daftar_peringatan). Berkas hilang atau
        rusak tidak membuat program crash: berkas dibuat ulang / baris yang
        bermasalah dilewati, lalu pengguna diberi peringatan.
        """
        hasil, peringatan = [], []
        try:
            with open(self.path, "r", newline="", encoding="utf-8") as berkas:
                pembaca = csv.DictReader(berkas)
                for nomor, baris in enumerate(pembaca, start=2):
                    try:
                        hasil.append(Pesanan.dari_baris(baris))
                    except ValueError as galat:
                        peringatan.append(f"Baris {nomor} dilewati: {galat}")
        except FileNotFoundError:
            self._buat_berkas_kosong()
            peringatan.append("Berkas data belum ada, berkas baru dibuat.")
        except (csv.Error, UnicodeDecodeError) as galat:
            self._amankan_berkas_rusak()
            hasil = []
            peringatan.append(f"Berkas data rusak ({galat}). Berkas lama disimpan "
                              f"dengan akhiran .rusak, aplikasi mulai dengan data kosong.")
        return hasil, peringatan

    def simpan_semua(self, daftar):
        """Menulis ulang seluruh data ke berkas (mode 'w')."""
        self._pastikan_folder()
        with open(self.path, "w", newline="", encoding="utf-8") as berkas:
            penulis = csv.DictWriter(berkas, fieldnames=KOLOM)
            penulis.writeheader()
            for pesanan in daftar:
                penulis.writerow(pesanan.ke_baris())

    def tambah_baris(self, pesanan):
        """Menambah satu pesanan di akhir berkas (mode 'a')."""
        self._pastikan_folder()
        perlu_header = (not os.path.exists(self.path)) or os.path.getsize(self.path) == 0
        with open(self.path, "a", newline="", encoding="utf-8") as berkas:
            penulis = csv.DictWriter(berkas, fieldnames=KOLOM)
            if perlu_header:
                penulis.writeheader()
            penulis.writerow(pesanan.ke_baris())

    # ---- bantuan internal ----
    def _pastikan_folder(self):
        """Membuat folder tujuan bila belum ada."""
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)

    def _buat_berkas_kosong(self):
        """Membuat berkas baru berisi header saja (mode 'x': gagal jika sudah ada)."""
        self._pastikan_folder()
        try:
            with open(self.path, "x", newline="", encoding="utf-8") as berkas:
                csv.DictWriter(berkas, fieldnames=KOLOM).writeheader()
        except FileExistsError:
            pass

    def _amankan_berkas_rusak(self):
        """Mengganti nama berkas rusak agar tidak tertimpa saat penyimpanan berikutnya."""
        try:
            os.replace(self.path, self.path + ".rusak")
        except OSError:
            pass
