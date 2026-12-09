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

    # bikin button pilih folder, filter, slider, tombol scan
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


if __name__ == "__main__":
    App().mainloop()
 