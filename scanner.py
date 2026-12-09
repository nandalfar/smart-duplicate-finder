import os
import hashlib


def hitung_jejak(path):
    jejak = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            potongan = f.read(1024 * 1024)
            if not potongan:
                break
            jejak.update(potongan)
    return jejak.hexdigest()


def scan_folder(folder):
    # Hasil: daftar dict berisi nama, path, dan ukuran_byte
    daftar_file = []
    folder = os.path.abspath(folder)  

    for lokasi, _, daftar_nama in os.walk(folder):
        for nama in daftar_nama:
            path = os.path.join(lokasi, nama)
            try:
                ukuran = os.path.getsize(path)
            except OSError:
                print("Tidak bisa dibaca:", path)
                continue

            daftar_file.append({"nama": nama, "path": path, "ukuran_byte": ukuran})

    return daftar_file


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
            grup.sort(key=lambda berkas: len(berkas["nama"]))
            kelompok.append(grup)

    return kelompok

#Testing di Vscode
if __name__ == "__main__":
    folder = input("Folder yang mau dicek: ").strip().strip('"')

    if not os.path.isdir(folder):
        print("Folder tidak ditemukan.")
    else:
        daftar_file = scan_folder(folder)
        kelompok = cari_duplikat(daftar_file)
        jumlah = 0

        for grup in kelompok:
            for berkas in grup[1:]:
                print("\nDUPLIKAT:", berkas["path"])
                print("sama dengan:", grup[0]["path"])
                jumlah += 1

        print("\nTotal duplikat:", jumlah)
