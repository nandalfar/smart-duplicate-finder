import os, subprocess, sys # buat buka file 
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk
 
import scanner
import matcher_cleaner
 
ctk.set_appearance_mode("system")  # FR-25: mode gelap bawaan CustomTkinter
ctk.set_default_color_theme("blue")
 
KATEGORI = ["Semua", "Dokumen", "Gambar"]
TAB_ISI = "Isi 100% Sama"
TAB_MIRIP = "Nama Mirip"
 
 
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Smart Duplicate File Finder")
        self.geometry("960x720")
        self.minsize(820, 600)
 
        self.folder = None
        self.checks = []  # list of (BooleanVar, dict berkas)
        self.kontrol = []  # widget yang dikunci saat scanning
 
        self._build_kontrol()
        self._build_kartu()  
        self._build_tabs()  
        self._build_footer()  
        self._tampilkan_pesan_awal()

    # bikin control panel: button pilih folder, filter, slider, tombol scan
    def _build_kontrol(self):
        f = ctk.CTkFrame(self)
        f.pack(fill="x", padx=16, pady=(16, 8))
        f.grid_columnconfigure(1, weight=1)
 
        self.btn_folder = ctk.CTkButton(f, text="Pilih Folder", width=120,
                                        command=self.pilih_folder)
        self.btn_folder.grid(row=0, column=0, padx=10, pady=10)
        self.lbl_path = ctk.CTkLabel(f, text="Belum ada folder dipilih",
                                     anchor="w")
        self.lbl_path.grid(row=0, column=1, columnspan=3, sticky="ew", padx=10)
 
        self.seg_kategori = ctk.CTkSegmentedButton(f, values=KATEGORI)
        self.seg_kategori.set("Semua")
        self.seg_kategori.grid(row=1, column=0, columnspan=2, sticky="w",
                               padx=10, pady=(0, 10))
 
        self.lbl_slider = ctk.CTkLabel(f, text="Kemiripan nama: 75%")
        self.lbl_slider.grid(row=1, column=2, padx=(10, 5), pady=(0, 10))
        self.slider = ctk.CTkSlider(f, from_=50, to=100, number_of_steps=50,
                                    width=180, command=self._slider_berubah)
        self.slider.set(75)
        self.slider.grid(row=1, column=3, padx=5, pady=(0, 10))
 
        self.btn_scan = ctk.CTkButton(f, text="Mulai Scan", width=120,
                                      state="disabled", command=self.mulai_scan)
        self.btn_scan.grid(row=1, column=4, padx=10, pady=(0, 10))
 
        self.progress = ctk.CTkProgressBar(f, mode="indeterminate")
        self.progress.grid(row=2, column=0, columnspan=5, sticky="ew",
                           padx=10, pady=(0, 10))
        self.progress.grid_remove()
 
        self.kontrol = [self.btn_folder, self.seg_kategori, self.slider,
                        self.btn_scan]

    # perubahan slider
    def _slider_berubah(self, nilai):
        self.lbl_slider.configure(text=f"Kemiripan nama: {int(nilai)}%")

    # pilih folder
    def pilih_folder(self):
        path = filedialog.askdirectory(title="Pilih folder yang mau di-scan")
        if not path:
            return
        self.folder = path
        self.lbl_path.configure(text=path)
        self.btn_scan.configure(state="normal")  # state Siap
        

    # built summary card
    def _build_kartu(self):
        f = ctk.CTkFrame(self, fg_color="transparent")
        f.pack(fill="x", padx=16, pady=4)
        self.nilai = {}
        for i, judul in enumerate(["Total Di-scan", "Jumlah Duplikat",
                                   "Potensi Hemat"]):
            f.grid_columnconfigure(i, weight=1, uniform="kartu")
            kartu = ctk.CTkFrame(f)
            kartu.grid(row=0, column=i, sticky="ew", padx=4)
            ctk.CTkLabel(kartu, text=judul, text_color="gray").pack(
                pady=(10, 0))
            lbl = ctk.CTkLabel(kartu, text="-",
                               font=ctk.CTkFont(size=24, weight="bold"))
            lbl.pack(pady=(0, 10))
            self.nilai[judul] = lbl

    # built tab hasil: isi sama & nama mirip
    def _build_tabs(self):
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=16, pady=8)
        self.tabview.add(TAB_ISI)
        self.tabview.add(TAB_MIRIP)
        self.scroll = {}
        for nama in (TAB_ISI, TAB_MIRIP):
            sf = ctk.CTkScrollableFrame(self.tabview.tab(nama))
            sf.pack(fill="both", expand=True)
            self.scroll[nama] = sf

    # footer untuk hapus file
    def _build_footer(self):
        f = ctk.CTkFrame(self, fg_color="transparent")
        f.pack(fill="x", padx=16, pady=(0, 16))
        self.lbl_status = ctk.CTkLabel(f, text="", anchor="w")
        self.lbl_status.pack(side="left", fill="x", expand=True)
        self.btn_hapus = ctk.CTkButton(
            f, text="Hapus ke Recycle Bin", state="disabled",
            fg_color="#c0392b", hover_color="#962d22")
        self.btn_hapus.configure(command=self.hapus)
        self.btn_hapus.pack(side="right")

    # menampilkan pesan awal sebelum di scan
    def _tampilkan_pesan_awal(self):
        for tab in (TAB_ISI, TAB_MIRIP):
            ctk.CTkLabel(self.scroll[tab],
                         text="Pilih folder lalu klik Mulai Scan",
                         text_color="gray").pack(pady=30)

    # mulai scan di thread
    def mulai_scan(self):
        if not self.folder:
            return
        self._kunci(True)
        self.lbl_status.configure(text="Scanning...")
        kategori = self.seg_kategori.get()
        threshold = self.slider.get() / 100
        threading.Thread(target=self._worker,
                         args=(self.folder, kategori, threshold),
                         daemon=True).start()
 
    def _worker(self, folder, kategori, threshold):
        """Jalan di thread terpisah; hasil dikirim ke UI lewat after()."""
        try:
            semua = scanner.kumpulkan_file(folder, kategori)
            isi = scanner.cari_duplikat(semua)
            mirip = matcher_cleaner.cari_nama_mirip(semua, threshold)
            self.after(0, self._scan_selesai, semua, isi, mirip, None)
        except Exception as e:  # menghindari UI crash
            self.after(0, self._scan_selesai, [], [], [], e)

    # mengatur state button
    def _kunci(self, kunci):
        for w in self.kontrol:
            w.configure(state="disabled" if kunci else "normal")
        if kunci:
            self.btn_hapus.configure(state="disabled")
            self.progress.grid()
            self.progress.start()
        else:
            self.progress.stop()
            self.progress.grid_remove()

    # scan selesai ubah summary card dan tab dengan hasil scan
    def _scan_selesai(self, semua, isi, mirip, error):
        self._kunci(False) 
        if error:
            self.lbl_status.configure(text="Scan gagal.")
            messagebox.showerror("Error", f"Scan gagal:\n{error}")
            return
 
        # berkas paling lama = asli (urutan pertama, tidak tercentang)
        isi = [sorted(g, key=lambda x: x.get("waktu_ubah", "")) for g in (isi or [])]
        mirip = mirip or []
 
        stat = matcher_cleaner.hitung_statistik(isi)
        self.nilai["Total Di-scan"].configure(text=str(len(semua)))
        self.nilai["Jumlah Duplikat"].configure(text=str(stat["jumlah_duplikat"]))
        self.nilai["Potensi Hemat"].configure(
            text=matcher_cleaner.format_ukuran(stat["potensi_hemat_byte"]))
 
        self.checks = []
        self._render(TAB_ISI, isi, auto_centang=True)
        self._render(TAB_MIRIP, mirip, auto_centang=False)
 
        if not isi and not mirip:
            self.lbl_status.configure(text="Tidak ada duplikat ditemukan")
        else:
            self.lbl_status.configure(
                text=f"{len(isi)} kelompok isi sama, {len(mirip)} kelompok nama mirip")
        self._update_tombol_hapus()

    # render tab hasil
    def _render(self, tab, kelompok, auto_centang):
        sf = self.scroll[tab]
        for w in sf.winfo_children():
            w.destroy()
        if not kelompok:
            ctk.CTkLabel(sf, text="Tidak ada duplikat ditemukan",
                         text_color="gray").pack(pady=30)
            return
        for i, grup in enumerate(kelompok, 1):
            kotak = ctk.CTkFrame(sf)
            kotak.pack(fill="x", padx=4, pady=6)
            total = sum(f["ukuran_byte"] for f in grup)
            ctk.CTkLabel(
                kotak, anchor="w", font=ctk.CTkFont(weight="bold"),
                text=f"Kelompok {i} · {len(grup)} berkas · "
                     f"{matcher_cleaner.format_ukuran(total)}",
            ).pack(fill="x", padx=10, pady=(8, 2))
            for j, f in enumerate(grup):
                var = tk.BooleanVar(value=auto_centang and j > 0)
                label = (f"{f['nama']}  "
                         f"({matcher_cleaner.format_ukuran(f['ukuran_byte'])}, "
                         f"{f.get('waktu_ubah', '-')})\n{f['path']}")
                baris = ctk.CTkFrame(kotak, fg_color="transparent")
                baris.pack(fill="x", padx=14, pady=4)
                ctk.CTkCheckBox(baris, text=label, variable=var,
                                command=self._update_tombol_hapus).pack(side="left")
                ctk.CTkButton(baris, text="Buka", width=60,
                                command=lambda p=f["path"]: self.buka_file(p)).pack(side="right")
                # ctk.CTkCheckBox(kotak, text=label, variable=var,
                #                 command=self._update_tombol_hapus).pack(
                #     anchor="w", padx=14, pady=4)
                self.checks.append((var, f))

    # set button hapus
    def _update_tombol_hapus(self):
        ada = any(v.get() for v, _ in self.checks)
        self.btn_hapus.configure(state="normal" if ada else "disabled")

    # hapus yang dipilih ke recycle bin
    def hapus(self):
        paths = list(dict.fromkeys(f["path"] for v, f in self.checks if v.get()))
        if not paths:
            return
        ok = messagebox.askyesno(
            "Konfirmasi",
            f"{len(paths)} berkas akan dipindahkan ke Recycle Bin.\n\n"
            "Apakah Anda yakin?", icon="warning")
        if not ok:
            return
        try:
            lap = matcher_cleaner.pindahkan_ke_trash(paths)
        except Exception as e:  # noqa: BLE001
            messagebox.showerror("Error", f"Penghapusan gagal:\n{e}")
            return
        pesan = f"Berhasil: {lap['jumlah_sukses']}\nGagal: {lap['jumlah_gagal']}"
        for g in lap["daftar_gagal"][:10]:
            pesan += f"\n- {g['path']} ({g['alasan']})"
        messagebox.showinfo("Hasil penghapusan", pesan)
        self.mulai_scan()  # perbarui summary dan tab result

    # buka file
    def buka_file(self, path):
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception as e:
            messagebox.showerror("Error", f"Tidak bisa membuka berkas:\n{e}")
if __name__ == "__main__":
    App().mainloop()
 