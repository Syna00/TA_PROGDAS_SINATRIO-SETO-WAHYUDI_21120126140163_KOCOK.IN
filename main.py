"""
Kocok.in: Sistem Arisan Digital dengan Pencatatan Setoran dan Riwayat Transaksi
Tugas Akhir Praktikum Pemrograman Dasar 2026

Cara menjalankan:  python main.py   (hanya butuh Python 3, tkinter sudah bawaan)

Peta file (urutan pengerjaan):
  1. utils.py      fungsi bantu rupiah()
  2. anggota.py    OOP 4 pilar: Anggota (abstraction) -> AnggotaBiasa / Pengurus (inheritance),
                   atribut private + property (encapsulation), hitung_iuran() (polymorphism)
  3. transaksi.py  Transaksi, TransaksiSetoran, TransaksiKocok; batalkan() berbeda tiap kelas
  4. arisan.py     logika utama: QUEUE (deque) untuk giliran, STACK (list) untuk riwayat/undo,
                   serta if-else & operator untuk validasi dan hitung iuran
  5. gui.py        tampilan tkinter
  6. main.py       titik masuk program
"""

from gui import AplikasiKocokin

if __name__ == "__main__":
    AplikasiKocokin().mainloop()
