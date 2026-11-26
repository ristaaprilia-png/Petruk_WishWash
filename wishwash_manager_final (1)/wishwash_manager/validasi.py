"""
validasi.py
-----------
Modul validasi input untuk WishWash Order Manager.

Semua fungsi di sini memeriksa satu jenis input dan melempar ValueError
(lewat `raise`) bila input tidak valid. Modul ini juga menyimpan konstanta
layanan dan status di satu tempat, sehingga perubahan harga/layanan cukup
dilakukan di sini (salah satu poin refactoring).
"""

import math  # math: library bawaan; math.isfinite menolak angka tak hingga/NaN
from datetime import datetime  # datetime.strptime: memeriksa format tanggal YYYY-MM-DD

# Daftar layanan beserta harga satuannya (Rp per kg atau per item).
LAYANAN_HARGA = {
    "Cuci Kering": 6000,
    "Cuci Setrika": 8000,
    "Setrika Saja": 5000,
    "Selimut": 25000,
    "Jaket": 15000,
}

# Urutan status pesanan dari awal sampai selesai.
DAFTAR_STATUS = ["Diterima", "Dicuci", "Disetrika", "Selesai", "Diambil"]

FORMAT_TANGGAL = "%Y-%m-%d"


def validasi_id(id_pesanan):
    """Memastikan ID pesanan terisi. Mengembalikan ID tanpa spasi, huruf besar."""
    if id_pesanan is None or not str(id_pesanan).strip():
        raise ValueError("ID pesanan wajib diisi.")
    return str(id_pesanan).strip().upper()


def validasi_nama(nama):
    """Memastikan nama pelanggan tidak kosong. Mengembalikan nama yang sudah dirapikan."""
    if nama is None or not str(nama).strip():
        raise ValueError("Nama pelanggan wajib diisi.")
    return " ".join(str(nama).split())


def validasi_layanan(layanan):
    """Memastikan layanan termasuk dalam daftar layanan yang tersedia."""
    if layanan not in LAYANAN_HARGA:
        daftar = ", ".join(LAYANAN_HARGA)
        raise ValueError(f"Layanan tidak dikenal. Pilih salah satu: {daftar}.")
    return layanan


def validasi_jumlah(jumlah):
    """Memastikan jumlah (kg/item) berupa angka lebih dari 0. Koma desimal diterima."""
    try:
        angka = float(str(jumlah).strip().replace(",", "."))
    except ValueError:
        raise ValueError("Jumlah harus berupa angka.") from None
    if not math.isfinite(angka) or angka <= 0:
        raise ValueError("Jumlah harus lebih dari 0.")
    return angka


def validasi_harga(harga):
    """Memastikan harga satuan berupa bilangan bulat yang tidak negatif."""
    try:
        angka = int(str(harga).strip())
    except ValueError:
        raise ValueError("Harga harus berupa bilangan bulat.") from None
    if angka < 0:
        raise ValueError("Harga tidak boleh negatif.")
    return angka


def validasi_status(status):
    """Memastikan status termasuk dalam daftar status yang tersedia."""
    if status not in DAFTAR_STATUS:
        daftar = ", ".join(DAFTAR_STATUS)
        raise ValueError(f"Status tidak dikenal. Pilih salah satu: {daftar}.")
    return status


def validasi_tanggal(tanggal):
    """Memastikan tanggal berformat YYYY-MM-DD dan benar-benar ada di kalender."""
    try:
        datetime.strptime(str(tanggal).strip(), FORMAT_TANGGAL)
    except ValueError:
        raise ValueError("Tanggal harus berformat YYYY-MM-DD, contoh 2026-11-12.") from None
    return str(tanggal).strip()


def validasi_pesanan(id_pesanan, nama_pelanggan, layanan, jumlah,
                     harga_satuan, status, tanggal_masuk):
    """
    Menjalankan semua validasi sekaligus (pemeriksaan dipusatkan di sini agar
    tidak diulang di banyak tempat). Mengembalikan dict berisi nilai yang sudah
    bersih, atau melempar ValueError pada kesalahan pertama yang ditemukan.
    """
    return {
        "id_pesanan": validasi_id(id_pesanan),
        "nama_pelanggan": validasi_nama(nama_pelanggan),
        "layanan": validasi_layanan(layanan),
        "jumlah": validasi_jumlah(jumlah),
        "harga_satuan": validasi_harga(harga_satuan),
        "status": validasi_status(status),
        "tanggal_masuk": validasi_tanggal(tanggal_masuk),
    }
