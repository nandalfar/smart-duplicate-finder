# Smart Duplicate File Finder

Aplikasi desktop Python untuk menemukan **file kembar** (isi identik, dicek dengan SHA-256) dan **file bernama mirip** (fuzzy matching), lalu menghapusnya dengan aman ke **Recycle Bin/Trash**.

Dibuat untuk mahasiswa yang folder Downloads dan materi kuliahnya penuh file terunduh berulang seperti (`Modul1.pdf`, `Modul1 (1).pdf`) atau revisi dokumen (`Makalah_v1.docx`, `Makalah_FINAL.docx`).

## Fitur

- Scan folder beserta subfolder, dengan filter **Semua / Dokumen / Gambar**
- **Isi 100% Sama**: dikelompokkan per ukuran, menggunakan SHA-256 hanya dihitung untuk file berukuran sama (cepat dan hemat RAM, dibaca per blok)
- **Nama Mirip**: slider untuk mengatur tingkat kemiripan, hanya membandingkan file berekstensi sama
- Ringkasan: total file di-scan, jumlah duplikat, dan potensi ruang yang dihemat
- Scan berjalan di thread terpisah, jadi jendela tidak hang
- Bisa membuka file untuk memeriksa isinya sebelum dihapus
- Hapus **hanya** lewat `send2trash` (bisa dipulihkan dari Recycle Bin/Trash)

## Instalasi

Butuh **Python 3.9+** dan Tkinter.

```bash
git clone https://github.com/nandalfar/smart-duplicate-finder.git
cd smart-duplicate-finder

# disarankan: virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

Linux (Debian/Ubuntu/Kubuntu): jika muncul `No module named tkinter`, jalankan `sudo apt install python3-tk`.

## Cara Menjalankan

```bash
python main.py
```

1. Klik **Pilih Folder**, lalu pilih folder yang mau diperiksa
2. Atur kategori file dan tingkat kemiripan nama
3. Klik **Mulai Scan**
4. Tinjau dua tab hasil, sesuaikan centang bila perlu
5. Klik **Hapus ke Recycle Bin** dan konfirmasi

Untuk mencoba percobaan, dapat scan folder `test_folder/` yang sudah berisi file tiruan.

## Dependensi

Hanya dua paket di luar standard library (lihat `requirements.txt`):

| Paket           | Kegunaan                              |
| --------------- | ------------------------------------- |
| `customtkinter` | Antarmuka desktop, mode gelap         |
| `send2trash`    | Memindahkan file ke Recycle Bin/Trash |

Selebihnya memakai standard library: `os`, `hashlib`, `difflib`, `datetime`, `threading`, `tkinter`.

## Struktur Folder

```
smart-duplicate-finder/
├── main.py              # UI CustomTkinter dan alur aplikasi
├── scanner.py           # Scan rekursif, filter kategori, SHA-256
├── matcher_cleaner.py   # Fuzzy name, statistik, hapus ke Trash
├── test_folder/         # File tiruan untuk uji dan demo
├── requirements.txt     # customtkinter, send2trash
└── README.md
```

## Kategori File

- **Dokumen**: `.pdf .doc .docx .ppt .pptx .xls .xlsx .txt .odt`
- **Gambar**: `.jpg .jpeg .png .gif .bmp .webp`

## Batasan

- Kemiripan hanya dari **nama** file, bukan isi (gambar yang mirip secara visual tidak dideteksi)
- Pemindaian dilakukan manual, tidak terjadwal
- Symlink tidak diikuti

## Tim

- Muhammad Nanda Alfarizi
- Muhammad Tsaqib Munir
- Muhammad Ikram Pasaribu
