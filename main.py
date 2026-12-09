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
                                      state="disabled")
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


    # ===== PART 2: kartu ringkasan, tab hasil, footer (tombol hapus) =====
    # built statistik card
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

    # built tab: isi sama & nama mirip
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
        self.btn_hapus.pack(side="right")

    # menampilkan pesan awal sebelum di scan
    def _tampilkan_pesan_awal(self):
        for tab in (TAB_ISI, TAB_MIRIP):
            ctk.CTkLabel(self.scroll[tab],
                         text="Pilih folder lalu klik Mulai Scan",
                         text_color="gray").pack(pady=30)


if __name__ == "__main__":
    App().mainloop()
 