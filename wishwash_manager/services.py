"""
services.py
-----------
Logika pengolahan data pesanan laundry: class Pesanan dan PesananService,
algoritma pengurutan (merge sort) dan pencarian (linear & binary search),
serta fungsi agregat/filter yang memakai *args dan **kwargs.

Modul ini tidak bergantung pada UI sehingga mudah diuji dengan unittest.
"""

import re  # re: library bawaan untuk pola teks (regex), dipakai membaca nomor pada ID
from datetime import date  # datetime.date: tanggal hari ini sebagai nilai bawaan

from validasi import (LAYANAN_HARGA, validasi_pesanan, validasi_status)  # modul buatan sendiri: konstanta dan fungsi validasi

# Urutan kolom data (dipakai juga oleh storage.py sebagai header berkas).
KOLOM = ["id_pesanan", "nama_pelanggan", "layanan", "jumlah",
         "harga_satuan", "total", "status", "tanggal_masuk"]


class Pesanan:
    """Representasi satu pesanan laundry. Data divalidasi saat objek dibuat."""

    def __init__(self, id_pesanan, nama_pelanggan, layanan, jumlah,
                 harga_satuan, status="Diterima", tanggal_masuk=None):
        """Membuat pesanan; semua nilai divalidasi, ValueError dilempar jika tidak valid."""
        if tanggal_masuk is None:
            tanggal_masuk = date.today().isoformat()
        # validasi_pesanan melempar ValueError jika ada input yang tidak valid
        data = validasi_pesanan(id_pesanan, nama_pelanggan, layanan, jumlah,
                                harga_satuan, status, tanggal_masuk)
        self.id_pesanan = data["id_pesanan"]
        self.nama_pelanggan = data["nama_pelanggan"]
        self.layanan = data["layanan"]
        self.jumlah = data["jumlah"]
        self.harga_satuan = data["harga_satuan"]
        self.status = data["status"]
        self.tanggal_masuk = data["tanggal_masuk"]

    @property
    def total(self):
        """Total biaya = jumlah x harga satuan (dihitung otomatis, bukan diinput)."""
        return int(round(self.jumlah * self.harga_satuan))

    def ke_baris(self):
        """Mengubah pesanan menjadi dict (satu baris data) untuk disimpan ke berkas."""
        return {
            "id_pesanan": self.id_pesanan,
            "nama_pelanggan": self.nama_pelanggan,
            "layanan": self.layanan,
            "jumlah": f"{self.jumlah:g}",
            "harga_satuan": self.harga_satuan,
            "total": self.total,
            "status": self.status,
            "tanggal_masuk": self.tanggal_masuk,
        }

    @classmethod
    def dari_baris(cls, baris):
        """
        Membuat Pesanan dari satu baris data (dict). Kolom 'total' diabaikan
        dan dihitung ulang agar selalu konsisten. Melempar ValueError jika
        ada kolom hilang atau nilainya tidak valid (berkas rusak).
        """
        try:
            return cls(baris["id_pesanan"], baris["nama_pelanggan"],
                       baris["layanan"], baris["jumlah"], baris["harga_satuan"],
                       baris["status"], baris["tanggal_masuk"])
        except KeyError as galat:
            raise ValueError(f"kolom {galat} tidak ditemukan") from None

    def __repr__(self):
        """Teks ringkas pesanan, berguna saat debugging."""
        return f"Pesanan({self.id_pesanan}, {self.nama_pelanggan}, {self.layanan}, {self.total})"


# --------------------------------------------------------------------------
# Algoritma pengurutan dan pencarian
# --------------------------------------------------------------------------

def merge_sort(data, key=lambda x: x, menurun=False):
    """
    Mengurutkan data dengan algoritma merge sort (stabil, O(n log n)).

    Parameter:
        data    : list yang akan diurutkan (tidak diubah, hasilnya list baru).
        key     : fungsi (boleh lambda) untuk mengambil nilai pembanding.
        menurun : True untuk urutan dari besar ke kecil.
    """
    if len(data) <= 1:
        return list(data)
    tengah = len(data) // 2
    kiri = merge_sort(data[:tengah], key, menurun)
    kanan = merge_sort(data[tengah:], key, menurun)

    hasil, i, j = [], 0, 0
    while i < len(kiri) and j < len(kanan):
        nilai_kiri, nilai_kanan = key(kiri[i]), key(kanan[j])
        # Jika nilai sama, ambil dari kiri dulu agar urutan asli terjaga (stabil)
        ambil_kiri = nilai_kiri >= nilai_kanan if menurun else nilai_kiri <= nilai_kanan
        if ambil_kiri:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


def linear_search_nama(daftar, kata):
    """
    Pencarian linear: mengembalikan semua pesanan yang nama pelanggannya
    memuat `kata` (sebagian kata, tidak peka huruf besar/kecil).
    """
    kata = kata.strip().lower()
    if not kata:
        return list(daftar)
    hasil = []
    for pesanan in daftar:
        if kata in pesanan.nama_pelanggan.lower():
            hasil.append(pesanan)
    return hasil


def binary_search_id(daftar_terurut, id_dicari):
    """
    Pencarian biner berdasarkan ID pesanan, O(log n).
    SYARAT: daftar sudah terurut naik menurut id_pesanan.
    Mengembalikan indeks pesanan, atau -1 bila tidak ditemukan.
    """
    kiri, kanan = 0, len(daftar_terurut) - 1
    while kiri <= kanan:
        tengah = (kiri + kanan) // 2
        id_tengah = daftar_terurut[tengah].id_pesanan
        if id_tengah == id_dicari:
            return tengah
        if id_tengah < id_dicari:
            kiri = tengah + 1
        else:
            kanan = tengah - 1
    return -1


# --------------------------------------------------------------------------
# Fungsi lanjutan: *args, **kwargs, lambda
# --------------------------------------------------------------------------

def hitung_total(*args):
    """Menjumlahkan total dari sejumlah pesanan yang diberikan (*args)."""
    return sum(pesanan.total for pesanan in args)


def filter_pesanan(daftar, **kwargs):
    """
    Menyaring pesanan berdasarkan atribut apa pun lewat **kwargs, misalnya
    filter_pesanan(data, status="Dicuci", layanan="Jaket").
    Teks dibandingkan tanpa peka huruf besar/kecil.
    """
    for nama_atribut in kwargs:
        if nama_atribut not in KOLOM:
            raise ValueError(f"Filter '{nama_atribut}' tidak dikenal.")

    def cocok(pesanan):
        """Memeriksa apakah satu pesanan memenuhi semua filter."""
        for nama_atribut, nilai in kwargs.items():
            nilai_pesanan = getattr(pesanan, nama_atribut)
            if isinstance(nilai_pesanan, str):
                if nilai_pesanan.lower() != str(nilai).lower():
                    return False
            elif nilai_pesanan != nilai:
                return False
        return True

    return list(filter(cocok, daftar))


# Kunci pengurutan per kolom (lambda): satu fungsi merge_sort melayani semua kolom.
KUNCI_URUT = {
    "id_pesanan": lambda p: p.id_pesanan,
    "nama_pelanggan": lambda p: p.nama_pelanggan.lower(),
    "layanan": lambda p: p.layanan,
    "jumlah": lambda p: p.jumlah,
    "harga_satuan": lambda p: p.harga_satuan,
    "total": lambda p: p.total,
    "status": lambda p: p.status,
    "tanggal_masuk": lambda p: p.tanggal_masuk,
}


class PesananService:
    """
    Mengelola daftar pesanan: tambah, ubah status, hapus, cari, urutkan, filter,
    dan hitung pendapatan. `storage` (opsional) adalah objek penyimpanan; bila
    None, data hanya disimpan di memori (berguna untuk pengujian).
    """

    def __init__(self, storage=None):
        """Menyimpan objek storage (boleh None) dan menyiapkan daftar pesanan kosong."""
        self.storage = storage
        self._data = []

    # ---- memuat / membaca data ----
    def muat(self):
        """Memuat data dari penyimpanan. Mengembalikan list pesan peringatan."""
        if self.storage is None:
            return []
        self._data, peringatan = self.storage.muat()
        return peringatan

    def semua(self):
        """Mengembalikan salinan seluruh daftar pesanan."""
        return list(self._data)

    # ---- tambah / ubah / hapus ----
    def id_berikutnya(self):
        """Membuat ID baru berformat ORD-001, ORD-002, ... mengikuti ID terbesar."""
        terbesar = 0
        for pesanan in self._data:
            cocok = re.fullmatch(r"ORD-(\d+)", pesanan.id_pesanan)
            if cocok:
                terbesar = max(terbesar, int(cocok.group(1)))
        return f"ORD-{terbesar + 1:03d}"

    def tambah(self, nama_pelanggan, layanan, jumlah, harga_satuan=None,
               status="Diterima", tanggal_masuk=None, id_pesanan=None):
        """
        Menambah pesanan baru. Jika harga_satuan kosong, dipakai harga standar
        layanan. Melempar ValueError bila input tidak valid atau ID sudah ada.
        """
        if not id_pesanan:
            id_pesanan = self.id_berikutnya()
        if harga_satuan in (None, ""):
            harga_satuan = LAYANAN_HARGA.get(layanan)
        pesanan = Pesanan(id_pesanan, nama_pelanggan, layanan, jumlah,
                          harga_satuan, status, tanggal_masuk)
        if self._cari_objek(pesanan.id_pesanan) is not None:
            raise ValueError(f"ID {pesanan.id_pesanan} sudah dipakai.")
        self._data.append(pesanan)
        if self.storage is not None:
            try:
                self.storage.tambah_baris(pesanan)
            except OSError:
                self._data.remove(pesanan)  # batalkan jika gagal disimpan
                raise
        return pesanan

    def ubah_status(self, id_pesanan, status_baru):
        """Mengubah status pesanan lalu menyimpan ulang. ValueError jika tidak valid."""
        validasi_status(status_baru)
        pesanan = self._cari_objek(id_pesanan)
        if pesanan is None:
            raise ValueError(f"Pesanan {id_pesanan} tidak ditemukan.")
        status_lama = pesanan.status
        pesanan.status = status_baru
        self._simpan_semua(kembalikan=lambda: setattr(pesanan, "status", status_lama))
        return pesanan

    def hapus(self, id_pesanan):
        """Menghapus pesanan berdasarkan ID lalu menyimpan ulang."""
        pesanan = self._cari_objek(id_pesanan)
        if pesanan is None:
            raise ValueError(f"Pesanan {id_pesanan} tidak ditemukan.")
        posisi = self._data.index(pesanan)
        self._data.remove(pesanan)
        self._simpan_semua(kembalikan=lambda: self._data.insert(posisi, pesanan))

    def _simpan_semua(self, kembalikan):
        """Menulis ulang seluruh data; jika gagal, perubahan dibatalkan lewat `kembalikan`."""
        if self.storage is None:
            return
        try:
            self.storage.simpan_semua(self._data)
        except OSError:
            kembalikan()
            raise

    # ---- pencarian ----
    def _cari_objek(self, id_pesanan):
        """Mencari pesanan menurut ID memakai binary search. None jika tidak ada."""
        id_dicari = str(id_pesanan).strip().upper()
        terurut = merge_sort(self._data, key=lambda p: p.id_pesanan)
        indeks = binary_search_id(terurut, id_dicari)
        return terurut[indeks] if indeks >= 0 else None

    def cari_id(self, id_pesanan):
        """Mencari satu pesanan menurut ID (binary search). None jika tidak ditemukan."""
        return self._cari_objek(id_pesanan)

    def cari_nama(self, kata, daftar=None):
        """Mencari pesanan menurut sebagian nama pelanggan (linear search)."""
        return linear_search_nama(self._data if daftar is None else daftar, kata)

    # ---- pengurutan, filter, agregat ----
    def urutkan(self, daftar, kolom, menurun=False):
        """Mengurutkan `daftar` menurut `kolom` dengan merge sort."""
        if kolom not in KUNCI_URUT:
            raise ValueError(f"Kolom '{kolom}' tidak dikenal.")
        return merge_sort(daftar, key=KUNCI_URUT[kolom], menurun=menurun)

    def filter(self, **kwargs):
        """Menyaring seluruh data dengan filter fleksibel (**kwargs)."""
        return filter_pesanan(self._data, **kwargs)

    def pendapatan(self, **kwargs):
        """Total pendapatan seluruh pesanan, atau yang cocok dengan filter (**kwargs)."""
        return hitung_total(*filter_pesanan(self._data, **kwargs))
