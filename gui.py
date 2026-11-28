"""Tampilan (GUI) tkinter. Semua aturan arisan ada di arisan.py, file ini hanya tampilan."""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from arisan import Arisan
from utils import rupiah


class AplikasiKocokin(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Kocok.in - Sistem Arisan Digital")
        self.geometry("1150x620")

        self.arisan = Arisan()                     # semua data dan aturan ada di sini
        self.var_nominal = tk.StringVar(value=str(self.arisan.nominal))
        self.var_nama = tk.StringVar()
        self.var_jenis = tk.StringVar(value="Anggota Biasa")
        self.var_mode = tk.StringVar(value="acak")
        self.var_ronde = tk.StringVar()
        self.var_pot = tk.StringVar()

        self.buat_widget()
        self.refresh()

    # ---------- membuat tampilan ----------
    def buat_widget(self):
        # --- bagian atas: pengaturan dan info ronde ---
        atas = ttk.LabelFrame(self, text="Pengaturan Arisan")
        atas.pack(fill="x", padx=10, pady=(10, 5))
        ttk.Label(atas, text="Iuran per anggota (Rp):").grid(row=0, column=0, padx=6, pady=8)
        ttk.Entry(atas, textvariable=self.var_nominal, width=12).grid(row=0, column=1)
        ttk.Button(atas, text="Terapkan", command=self.aksi_atur_nominal).grid(row=0, column=2, padx=6)
        ttk.Label(atas, textvariable=self.var_ronde, font=("Arial", 11, "bold")).grid(row=0, column=3, padx=30)
        ttk.Label(atas, textvariable=self.var_pot, font=("Arial", 11)).grid(row=0, column=4)

        # --- badan: kiri (anggota), tengah (tabel), kanan (antrean dan riwayat) ---
        badan = ttk.Frame(self)
        badan.pack(fill="both", expand=True, padx=10, pady=5)
        badan.columnconfigure(1, weight=1)
        badan.rowconfigure(0, weight=1)

        kiri = ttk.LabelFrame(badan, text="Anggota")
        kiri.grid(row=0, column=0, sticky="ns", padx=(0, 8))
        ttk.Label(kiri, text="Nama:").pack(anchor="w", padx=8, pady=(8, 0))
        ttk.Entry(kiri, textvariable=self.var_nama, width=22).pack(padx=8)
        ttk.Label(kiri, text="Jenis:").pack(anchor="w", padx=8, pady=(8, 0))
        ttk.Combobox(kiri, textvariable=self.var_jenis, width=19, state="readonly",
                     values=["Anggota Biasa", "Pengurus"]).pack(padx=8)
        ttk.Button(kiri, text="Tambah Anggota", command=self.aksi_tambah).pack(fill="x", padx=8, pady=(10, 3))
        ttk.Button(kiri, text="Hapus Terpilih", command=self.aksi_hapus).pack(fill="x", padx=8, pady=3)
        ttk.Button(kiri, text="Isi Data Contoh", command=self.aksi_contoh).pack(fill="x", padx=8, pady=3)
        ttk.Label(kiri, text="Pengurus dapat potongan\niuran 10%.", foreground="gray").pack(padx=8, pady=12)

        tengah = ttk.LabelFrame(badan, text="Status Setoran Ronde Ini")
        tengah.grid(row=0, column=1, sticky="nsew")
        kolom = ("nama", "jenis", "iuran", "status", "menang")
        self.tabel = ttk.Treeview(tengah, columns=kolom, show="headings", height=12)
        judul = {"nama": "Nama", "jenis": "Jenis", "iuran": "Iuran",
                 "status": "Status", "menang": "Sudah Menang"}
        for k in kolom:
            self.tabel.heading(k, text=judul[k])
            self.tabel.column(k, width=100, anchor="center")
        self.tabel.tag_configure("lunas", background="#d9f2d9")
        self.tabel.pack(fill="both", expand=True, padx=8, pady=8)

        tombol = ttk.Frame(tengah)
        tombol.pack(fill="x", padx=8, pady=(0, 8))
        ttk.Button(tombol, text="Catat Setoran", command=self.aksi_setoran).pack(side="left")
        ttk.Button(tombol, text="KOCOK!", command=self.aksi_kocok).pack(side="left", padx=8)
        ttk.Button(tombol, text="Undo", command=self.aksi_undo).pack(side="left")
        ttk.Radiobutton(tombol, text="Acak", variable=self.var_mode, value="acak").pack(side="right")
        ttk.Radiobutton(tombol, text="Urut", variable=self.var_mode, value="urut").pack(side="right", padx=6)
        ttk.Label(tombol, text="Mode kocok:").pack(side="right")

        kanan = ttk.Frame(badan)
        kanan.grid(row=0, column=2, sticky="ns", padx=(8, 0))
        f_antrean = ttk.LabelFrame(kanan, text="Antrean Giliran (Queue)")
        f_antrean.pack(fill="both", expand=True)
        self.list_antrean = tk.Listbox(f_antrean, width=30, height=8)
        self.list_antrean.pack(padx=8, pady=8)
        f_riwayat = ttk.LabelFrame(kanan, text="Riwayat Transaksi (Stack)")
        f_riwayat.pack(fill="both", expand=True, pady=(8, 0))
        self.list_riwayat = tk.Listbox(f_riwayat, width=30, height=10)
        self.list_riwayat.pack(padx=8, pady=8)

    # ---------- menyegarkan tampilan: baca data dari Arisan, lalu gambar ulang ----------
    def refresh(self):
        a = self.arisan

        self.tabel.delete(*self.tabel.get_children())
        for ang in a.anggota:
            lunas = ang.id in a.lunas
            tag = ("lunas",) if lunas else ()
            self.tabel.insert("", "end", iid=str(ang.id), tags=tag, values=(
                ang.nama, ang.jenis(), rupiah(ang.hitung_iuran(a.nominal)),
                "Lunas" if lunas else "Belum", "Ya" if ang.sudah_menang else "-"))

        self.list_antrean.delete(0, "end")
        for nomor, ang in enumerate(a.antrean, start=1):
            self.list_antrean.insert("end", f"{nomor}. {ang.nama}")

        self.list_riwayat.delete(0, "end")
        for transaksi in reversed(a.riwayat):      # terbaru (ujung stack) di atas
            self.list_riwayat.insert("end", transaksi.deskripsi())

        if a.selesai:
            self.var_ronde.set("ARISAN SELESAI")
        else:
            self.var_ronde.set(f"Ronde ke-{a.ronde}")
        self.var_pot.set(f"Terkumpul: {rupiah(a.total_terkumpul())} / {rupiah(a.total_ronde())}")
        self.var_nominal.set(str(a.nominal))

    # ---------- aksi tombol ----------
    def anggota_terpilih(self):
        pilihan = self.tabel.selection()
        if not pilihan:
            return None
        id_dipilih = int(pilihan[0])
        for ang in self.arisan.anggota:
            if ang.id == id_dipilih:
                return ang
        return None

    def aksi_atur_nominal(self):
        try:
            self.arisan.atur_nominal(int(self.var_nominal.get()))
        except ValueError as e:
            messagebox.showwarning("Tidak bisa", str(e))
        self.refresh()

    def aksi_tambah(self):
        try:
            self.arisan.tambah_anggota(self.var_nama.get(), self.var_jenis.get())
            self.var_nama.set("")
        except ValueError as e:
            messagebox.showwarning("Tidak bisa", str(e))
        self.refresh()

    def aksi_hapus(self):
        ang = self.anggota_terpilih()
        if ang is None:
            messagebox.showinfo("Pilih anggota", "Pilih dulu anggota di tabel.")
            return
        try:
            self.arisan.hapus_anggota(ang)
        except ValueError as e:
            messagebox.showwarning("Tidak bisa", str(e))
        self.refresh()

    def aksi_contoh(self):
        daftar = [("Bimo", "Pengurus"), ("Siti", "Anggota Biasa"), ("Andi", "Anggota Biasa"),
                  ("Dewi", "Anggota Biasa"), ("Raka", "Anggota Biasa")]
        try:
            for nama, jenis in daftar:
                self.arisan.tambah_anggota(nama, jenis)
        except ValueError as e:
            messagebox.showwarning("Tidak bisa", str(e))
        self.refresh()

    def aksi_setoran(self):
        ang = self.anggota_terpilih()
        if ang is None:
            messagebox.showinfo("Pilih anggota", "Pilih dulu anggota di tabel.")
            return
        wajib = ang.hitung_iuran(self.arisan.nominal)
        nominal = simpledialog.askinteger(
            "Catat Setoran", f"Nominal setoran {ang.nama}:\n(iuran {rupiah(wajib)})",
            initialvalue=wajib, minvalue=0, parent=self)
        if nominal is None:      # dibatalkan
            return
        try:
            self.arisan.catat_setoran(ang, nominal)
        except ValueError as e:
            messagebox.showwarning("Setoran ditolak", str(e))
        self.refresh()

    def aksi_kocok(self):
        try:
            penerima, total = self.arisan.kocok(self.var_mode.get())
        except ValueError as e:
            messagebox.showwarning("Belum bisa dikocok", str(e))
            return
        self.refresh()
        pesan = f"Selamat {penerima.nama}!\nMendapat {rupiah(total)}."
        if self.arisan.selesai:
            pesan += "\n\nSemua anggota sudah mendapat giliran. Arisan selesai."
        messagebox.showinfo("Hasil Kocok", pesan)

    def aksi_undo(self):
        try:
            transaksi = self.arisan.undo()
        except ValueError as e:
            messagebox.showinfo("Undo", str(e))
            return
        self.refresh()
        messagebox.showinfo("Undo berhasil", "Dibatalkan:\n" + transaksi.deskripsi())
