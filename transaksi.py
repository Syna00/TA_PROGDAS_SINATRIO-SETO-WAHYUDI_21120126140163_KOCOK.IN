"""Transaksi yang disimpan di STACK (riwayat) untuk fitur Undo."""

from abc import ABC, abstractmethod

from utils import rupiah


class Transaksi(ABC):
    def __init__(self, ronde):
        self.ronde = ronde

    @abstractmethod
    def deskripsi(self):
        """Teks yang ditampilkan di daftar riwayat."""

    @abstractmethod
    def batalkan(self, arisan):
        """Mengembalikan keadaan arisan seperti sebelum transaksi ini."""


class TransaksiSetoran(Transaksi):
    def __init__(self, ronde, anggota, nominal):
        super().__init__(ronde)
        self.anggota = anggota
        self.nominal = nominal

    def deskripsi(self):
        return f"Ronde {self.ronde}: {self.anggota.nama} setor {rupiah(self.nominal)}"

    def batalkan(self, arisan):
        arisan.lunas.discard(self.anggota.id)


class TransaksiKocok(Transaksi):
    def __init__(self, ronde, penerima, total, posisi_antrean):
        super().__init__(ronde)
        self.penerima = penerima
        self.total = total
        self.posisi_antrean = posisi_antrean

    def deskripsi(self):
        return f"Ronde {self.ronde}: KOCOK -> {self.penerima.nama} terima {rupiah(self.total)}"

    def batalkan(self, arisan):
        # kembalikan penerima ke posisi semula di antrean
        arisan.antrean.insert(self.posisi_antrean, self.penerima)
        self.penerima.sudah_menang = False
        # kocok hanya boleh terjadi kalau semua anggota sudah lunas,
        # jadi sebelum dikocok semua anggota pasti berstatus lunas
        arisan.lunas = set()
        for a in arisan.anggota:
            arisan.lunas.add(a.id)
        arisan.ronde = self.ronde
