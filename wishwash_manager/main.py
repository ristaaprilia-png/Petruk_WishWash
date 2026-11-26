"""
main.py
-------
Titik masuk program WishWash Order Manager.
Jalankan dengan:  python main.py
"""

import os  # os: library bawaan untuk path berkas, folder, dan ukuran berkas
import tkinter as tk  # tkinter: library GUI bawaan Python untuk membuat jendela dan tombol

from services import PesananService  # modul buatan sendiri: logika data
from storage import PesananStorage  # modul buatan sendiri: baca/tulis berkas
from ui import AplikasiUI  # modul buatan sendiri: tampilan jendela

# Berkas data disimpan di folder data/, di samping main.py.
LOKASI_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "pesanan.csv")


def main():
    """Menyiapkan penyimpanan dan service, memuat data, lalu membuka jendela UI."""
    service = PesananService(PesananStorage(LOKASI_DATA))
    peringatan = service.muat()  # berkas hilang/rusak ditangani di storage, tidak crash
    root = tk.Tk()
    AplikasiUI(root, service, peringatan)
    root.mainloop()


if __name__ == "__main__":
    main()
