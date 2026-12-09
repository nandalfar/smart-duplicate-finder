import os
import hashlib
from datetime import datetime

# FR-2: ekstensi berkas untuk tiap kategori
EKSTENSI_KATEGORI = {
    "Dokumen": [".pdf", ".doc", ".docx", ".ppt", ".pptx", ".xls", ".xlsx", ".txt", ".odt"],
    "Gambar": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"],
}


def hitung_jejak(path):
    jejak = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            potongan = f.read(1024 * 1024)
            if not potongan:
                break
            jejak.update(potongan)
    return jejak.hexdigest()


def kumpulkan_file(folder, kategori="Semua"):
    # Hasil: daftar dict berisi nama, path, ukuran_byte, dan waktu_ubah
    # kategori: "Semua", "Dokumen", atau "Gambar"
    if kategori != "Semua" and kategori not in EKSTENSI_KATEGORI:
        raise ValueError("Kategori tidak dikenal: " + str(kategori))

    daftar_file = []
    folder = os.path.abspath(folder)

    for lokasi, _, daftar_nama in os.walk(folder):
        for nama in daftar_nama:
            # Lewati berkas yang ekstensinya tidak termasuk kategori
            ekstensi = os.path.splitext(nama)[1].lower()
            if kategori != "Semua" and ekstensi not in EKSTENSI_KATEGORI[kategori]:
                continue

            path = os.path.join(lokasi, nama)
            try:
                ukuran = os.path.getsize(path)
                # FR-3: waktu terakhir diubah, formatnya "YYYY-MM-DD HH:MM"
                detik = os.path.getmtime(path)
                waktu_ubah = datetime.fromtimestamp(detik).strftime("%Y-%m-%d %H:%M")
            except (OSError, ValueError):  # ValueError kalau tanggal berkasnya rusak
                print("Tidak bisa dibaca:", path)
                continue

            daftar_file.append({
                "nama": nama,
                "path": path,
                "ukuran_byte": ukuran,
                "waktu_ubah": waktu_ubah,
            })

    return daftar_file


# Nama lama yang masih dipakai main.py.
# Boleh dihapus setelah main.py memanggil kumpulkan_file.
scan_folder = kumpulkan_file


def cari_duplikat(daftar_file):
    # Langkah 1: kelompokkan menurut ukuran
    per_ukuran = {}
    for berkas in daftar_file:
        ukuran = berkas["ukuran_byte"]
        if ukuran == 0:
            continue  # berkas kosong dilewati

        if ukuran in per_ukuran:
            per_ukuran[ukuran].append(berkas)
        else:
            per_ukuran[ukuran] = [berkas]

    # Langkah 2: baca isi berkas  yang ukurannya kembar
    sudah_ada = {}
    for berkas_seukuran in per_ukuran.values():
        if len(berkas_seukuran) == 1:
            continue

        for berkas in berkas_seukuran:
            try:
                jejak_file = hitung_jejak(berkas["path"])
            except OSError:
                print("Tidak bisa dibaca:", berkas["path"])
                continue

            if jejak_file in sudah_ada:
                sudah_ada[jejak_file].append(berkas)
            else:
                sudah_ada[jejak_file] = [berkas]

    # Langkah 3: ambil yang isinya benar-benar memiliki kembaran
    kelompok = []
    for grup in sudah_ada.values():
        if len(grup) >= 2:
            # waktu_ubah paling lama di depan karena dianggap asli (PRD 15.2).
            # Kalau waktunya sama, nama terpendek yang di depan.
            grup.sort(key=lambda berkas: (berkas["waktu_ubah"], len(berkas["nama"])))
            kelompok.append(grup)

    return kelompok

#Testing di Vscode
if __name__ == "__main__":
    folder = input("Folder yang mau dicek: ").strip().strip('"')
    kategori = input("Kategori Semua/Dokumen/Gambar (Enter = Semua): ")
    kategori = kategori.strip().capitalize() or "Semua"

    if not os.path.isdir(folder):
        print("Folder tidak ditemukan.")
    elif kategori != "Semua" and kategori not in EKSTENSI_KATEGORI:
        print("Kategori harus Semua, Dokumen, atau Gambar.")
    else:
        daftar_file = kumpulkan_file(folder, kategori)
        kelompok = cari_duplikat(daftar_file)
        jumlah = 0

        for grup in kelompok:
            for berkas in grup[1:]:
                print("\nDUPLIKAT:", berkas["path"], "|", berkas["waktu_ubah"])
                print("sama dengan:", grup[0]["path"], "|", grup[0]["waktu_ubah"])
                jumlah += 1

        print("\nTotal duplikat:", jumlah)
