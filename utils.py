"""Fungsi bantu yang dipakai di banyak file."""


def rupiah(angka):
    """Ubah angka 50000 menjadi teks 'Rp50.000'."""
    return "Rp" + f"{angka:,}".replace(",", ".")
