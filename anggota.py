"""OOP: class Anggota (abstraction) dan turunannya (inheritance, polymorphism)."""

from abc import ABC, abstractmethod


class Anggota(ABC):
    """Class induk (abstrak). Tidak bisa dibuat objeknya langsung."""

    def __init__(self, id, nama):
        self.__id = id                       # private (encapsulation)
        self.__nama = nama                   # private (encapsulation)
        self.sudah_menang = False

    @property
    def id(self):
        return self.__id

    @property
    def nama(self):
        return self.__nama

    @abstractmethod
    def jenis(self):
        """Nama jenis anggota, ditulis ulang oleh class turunan."""

    @abstractmethod
    def hitung_iuran(self, nominal):
        """Iuran yang harus dibayar, ditulis ulang oleh class turunan."""


class AnggotaBiasa(Anggota):
    def jenis(self):
        return "Anggota Biasa"

    def hitung_iuran(self, nominal):
        return nominal  # bayar penuh


class Pengurus(Anggota):
    POTONGAN = 10  # pengurus dapat potongan 10% sebagai imbalan mengelola

    def jenis(self):
        return "Pengurus"

    def hitung_iuran(self, nominal):
        return nominal - nominal * Pengurus.POTONGAN // 100
