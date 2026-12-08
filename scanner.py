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
    sudah_ada = {}

    for lokasi, _, daftar_file in os.walk(folder):
        for nama in daftar_file:
            path = os.path.join(lokasi, nama)
            try:
                jejak_file = hitung_jejak(path)
            except OSError:
                print("Tidak bisa dibaca:", path)
                continue

            if jejak_file in sudah_ada:
                sudah_ada[jejak_file].append(path)
            else:
                sudah_ada[jejak_file] = [path]

    return sudah_ada



if __name__ == "__main__":
    folder = input("Folder yang mau dicek: ").strip().strip('"')

    if not os.path.isdir(folder):
        print("Folder tidak ditemukan.")
    else:
        hasil = scan_folder(folder)
        jumlah = 0

        for daftar_path in hasil.values():
            for path in daftar_path[1:]:
                print("\nDUPLIKAT:", path)
                print("sama dengan:", daftar_path[0])
                jumlah += 1

        print("\nTotal duplikat:", jumlah)
