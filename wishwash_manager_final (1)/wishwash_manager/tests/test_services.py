"""
test_services.py
----------------
Pengujian unit untuk logika pengolahan data, pencarian, dan pengurutan.
Pengujian dijalankan terpisah dari UI (tidak memakai tkinter).

Jalankan dari folder proyek:  python -m unittest discover -s tests -v
"""

import os  # os: library bawaan untuk path berkas, folder, dan ukuran berkas
import sys  # sys: library bawaan; dipakai menambah folder induk ke jalur impor
import unittest  # unittest: framework pengujian bawaan Python

# Agar modul di folder induk (services.py, validasi.py) bisa di-import.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services import PesananService, hitung_total, filter_pesanan  # noqa: E402


class TestPesananService(unittest.TestCase):
    """Menguji PesananService dan fungsi pendukungnya memakai data di memori."""

    def setUp(self):
        """Dijalankan sebelum tiap tes: menyiapkan 4 pesanan contoh."""
        self.service = PesananService()  # tanpa storage = data hanya di memori
        self.service.tambah("Budi Santoso", "Cuci Setrika", 6, id_pesanan="ORD-001",
                            status="Diambil", tanggal_masuk="2026-11-08")   # 48.000
        self.service.tambah("Sari Wulandari", "Cuci Kering", 4, id_pesanan="ORD-002",
                            status="Dicuci", tanggal_masuk="2026-11-10")    # 24.000
        self.service.tambah("Dewi Lestari", "Selimut", 2, id_pesanan="ORD-003",
                            status="Selesai", tanggal_masuk="2026-11-09")   # 50.000
        self.service.tambah("Andi Pratama", "Setrika Saja", 3.5, id_pesanan="ORD-004",
                            status="Dicuci", tanggal_masuk="2026-11-12")    # 17.500

    def test_hitung_total_args(self):
        """hitung_total(*args) menjumlahkan total beberapa pesanan dengan benar."""
        semua = self.service.semua()
        self.assertEqual(hitung_total(*semua), 48000 + 24000 + 50000 + 17500)
        self.assertEqual(hitung_total(semua[0], semua[1]), 72000)
        self.assertEqual(hitung_total(), 0)  # tanpa argumen = 0

    def test_filter_status_kwargs(self):
        """filter_pesanan(status=...) hanya mengembalikan pesanan berstatus tersebut."""
        hasil = filter_pesanan(self.service.semua(), status="Dicuci")
        self.assertEqual([p.id_pesanan for p in hasil], ["ORD-002", "ORD-004"])
        gabungan = self.service.filter(status="dicuci", layanan="Cuci Kering")
        self.assertEqual([p.id_pesanan for p in gabungan], ["ORD-002"])
        with self.assertRaises(ValueError):
            self.service.filter(warna="biru")  # filter yang tidak dikenal

    def test_cari_nama(self):
        """Pencarian nama sebagian kata, tidak peka huruf besar/kecil."""
        self.assertEqual([p.id_pesanan for p in self.service.cari_nama("AN")],
                         ["ORD-001", "ORD-002", "ORD-004"])
        self.assertEqual(self.service.cari_nama("tidak ada"), [])
        # binary search ID: ditemukan dan tidak ditemukan
        self.assertEqual(self.service.cari_id("ord-003").nama_pelanggan, "Dewi Lestari")
        self.assertIsNone(self.service.cari_id("ORD-999"))

    def test_urut_total_menurun(self):
        """Merge sort mengurutkan total dari terbesar ke terkecil (dan sebaliknya)."""
        menurun = self.service.urutkan(self.service.semua(), "total", menurun=True)
        self.assertEqual([p.total for p in menurun], [50000, 48000, 24000, 17500])
        naik = self.service.urutkan(self.service.semua(), "total")
        self.assertEqual([p.total for p in naik], [17500, 24000, 48000, 50000])

    def test_validasi_harga_negatif(self):
        """Input tidak valid (harga negatif, nama kosong, jumlah 0, ID ganda) memicu ValueError."""
        with self.assertRaises(ValueError):
            self.service.tambah("Rina", "Jaket", 1, harga_satuan=-5000)
        with self.assertRaises(ValueError):
            self.service.tambah("   ", "Jaket", 1)
        with self.assertRaises(ValueError):
            self.service.tambah("Rina", "Jaket", 0)
        with self.assertRaises(ValueError):
            self.service.tambah("Rina", "Jaket", 1, id_pesanan="ORD-001")
        self.assertEqual(len(self.service.semua()), 4)  # data tidak bertambah


if __name__ == "__main__":
    unittest.main()
