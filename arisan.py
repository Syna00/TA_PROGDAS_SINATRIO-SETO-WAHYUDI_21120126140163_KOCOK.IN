"""Logika utama arisan (tanpa GUI): QUEUE untuk giliran, STACK untuk riwayat/undo."""

from collections import deque
import random

from anggota import AnggotaBiasa, Pengurus
from transaksi import TransaksiSetoran, TransaksiKocok
from utils import rupiah

PESAN_SELESAI = "Arisan sudah selesai, semua anggota sudah mendapat giliran."


class Arisan:
    def __init__(self, nominal=50000):
        self.nominal = nominal
        self.anggota = []          # semua anggota
        self.antrean = deque()     # QUEUE: anggota yang belum dapat giliran
        self.lunas = set()         # id anggota yang sudah setor di ronde ini
        self.ronde = 1
        self.riwayat = []          # STACK: transaksi terakhir ada di ujung list
        self.id_berikut = 1        # nomor id untuk anggota yang akan didaftarkan

    # ---------- info ----------
    @property
    def sudah_mulai(self):
        return len(self.riwayat) > 0

    @property
    def selesai(self):
        return len(self.anggota) > 0 and len(self.antrean) == 0

    def total_ronde(self):
        """Total uang jika semua anggota sudah setor."""
        total = 0
        for a in self.anggota:
            total += a.hitung_iuran(self.nominal)
        return total

    def total_terkumpul(self):
        total = 0
        for a in self.anggota:
            if a.id in self.lunas:
                total += a.hitung_iuran(self.nominal)
        return total

    # ---------- pengaturan & anggota ----------
    def atur_nominal(self, nominal):
        if self.sudah_mulai:
            raise ValueError("Iuran tidak bisa diubah setelah arisan berjalan.")
        if nominal <= 0:
            raise ValueError("Iuran harus lebih dari 0.")
        self.nominal = nominal

    def tambah_anggota(self, nama, jenis):
        nama = nama.strip()
        if self.sudah_mulai:
            raise ValueError("Anggota tidak bisa ditambah setelah arisan berjalan.")
        if nama == "":
            raise ValueError("Nama anggota tidak boleh kosong.")
        for a in self.anggota:
            if a.nama.lower() == nama.lower():
                raise ValueError(f"Nama '{nama}' sudah terdaftar.")

        if jenis == "Pengurus":
            baru = Pengurus(self.id_berikut, nama)
        else:
            baru = AnggotaBiasa(self.id_berikut, nama)
        self.id_berikut += 1
        self.anggota.append(baru)
        self.antrean.append(baru)   # masuk antrean giliran
        return baru

    def hapus_anggota(self, anggota):
        if self.sudah_mulai:
            raise ValueError("Anggota tidak bisa dihapus setelah arisan berjalan.")
        self.anggota.remove(anggota)
        self.antrean.remove(anggota)

    # ---------- setoran ----------
    def catat_setoran(self, anggota, nominal):
        if self.selesai:
            raise ValueError(PESAN_SELESAI)
        if anggota.id in self.lunas:
            raise ValueError(f"{anggota.nama} sudah lunas di ronde {self.ronde}.")
        wajib = anggota.hitung_iuran(self.nominal)
        if nominal != wajib:
            raise ValueError(f"Setoran harus pas. Iuran {anggota.nama} adalah {rupiah(wajib)}.")
        self.lunas.add(anggota.id)
        self.riwayat.append(TransaksiSetoran(self.ronde, anggota, wajib))  # push ke stack

    # ---------- kocok ----------
    def kocok(self, mode="acak"):
        if len(self.anggota) < 2:
            raise ValueError("Minimal harus ada 2 anggota.")
        if self.selesai:
            raise ValueError(PESAN_SELESAI)
        if len(self.lunas) < len(self.anggota):
            sisa = len(self.anggota) - len(self.lunas)
            raise ValueError(f"Belum bisa dikocok. Masih ada {sisa} anggota yang belum setor.")

        if mode == "acak":
            posisi = random.randrange(len(self.antrean))   # pilih acak dari antrean
        else:
            posisi = 0                                      # urut: yang paling depan (FIFO)
        penerima = self.antrean[posisi]
        del self.antrean[posisi]
        penerima.sudah_menang = True

        total = self.total_ronde()
        self.riwayat.append(TransaksiKocok(self.ronde, penerima, total, posisi))  # push ke stack

        self.lunas = set()   # ronde baru, setoran dimulai dari nol
        self.ronde += 1
        return penerima, total

    # ---------- undo ----------
    def undo(self):
        if len(self.riwayat) == 0:
            raise ValueError("Belum ada transaksi yang bisa dibatalkan.")
        transaksi = self.riwayat.pop()   # pop dari stack
        transaksi.batalkan(self)
        return transaksi