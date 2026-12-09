import os
import re
from difflib import SequenceMatcher
from send2trash import send2trash

def format_ukuran(total_byte):
    """Mengubah ukuran dalam byte menjadi teks yang mudah dibaca (B/KB/MB/GB)."""
    satuan = ["B", "KB", "MB", "GB"]
    ukuran = float(total_byte)
    indeks = 0

    
    while ukuran >= 1024 and indeks < len(satuan) - 1:
        ukuran = ukuran / 1024
        indeks = indeks + 1

    if indeks == 0:
        return f"{int(ukuran)} {satuan[indeks]}"
    return f"{ukuran:.2f} {satuan[indeks]}"


def hitung_statistik(kelompok):
    """Menghitung jumlah berkas duplikat dan potensi ruang yang bisa dihemat.

    Di tiap kelompok, berkas pertama dianggap asli,
    jadi berkas ke-2 dan seterusnya dihitung sebagai duplikat.
    """
    jumlah_duplikat = 0
    potensi_hemat = 0

    for grup in kelompok:
        duplikat = grup[1:]  
        jumlah_duplikat = jumlah_duplikat + len(duplikat)
        for berkas in duplikat:
            potensi_hemat = potensi_hemat + berkas["ukuran_byte"]

    return {
        "jumlah_duplikat": jumlah_duplikat,
        "potensi_hemat_byte": potensi_hemat,
    }

def pindahkan_ke_trash(daftar_path):
    """Memindahkan berkas ke Recycle Bin/Trash dengan aman.

    Mengembalikan laporan jumlah sukses, jumlah gagal,
    dan daftar berkas yang gagal beserta alasannya.
    """
    sukses = 0
    gagal = []

    for path in daftar_path:
        try:
            send2trash(path)
            sukses = sukses + 1
        except Exception as error:
            
            gagal.append({"path": path, "alasan": str(error)})

    return {
        "jumlah_sukses": sukses,
        "jumlah_gagal": len(gagal),
        "daftar_gagal": gagal,
    }

KATA_PENANDA = ["final", "fix", "rev", "revisi", "copy", "salinan", "baru", "new"]


def bersihkan_nama(nama):
    """Menyederhanakan nama berkas agar perbandingan lebih adil.

    Contoh: "Makalah_FINAL" -> "makalah", "Modul1 (1)" -> "modul1"
    """
    nama = nama.lower()
    nama = re.sub(r"\(\d+\)", " ", nama)      
    nama = re.sub(r"[_\-\.]+", " ", nama)      
    kata_kata = []
    for kata in nama.split():
        if kata in KATA_PENANDA:
            continue                           
        if re.fullmatch(r"v\d+", kata):
            continue                           
        kata_kata.append(kata)
    return " ".join(kata_kata)


def hitung_kemiripan(nama_a, nama_b):
    """Skor kemiripan 0.0 - 1.0 antara dua nama (tanpa ekstensi)."""
    skor_asli = SequenceMatcher(None, nama_a.lower(), nama_b.lower()).ratio()

    bersih_a = bersihkan_nama(nama_a)
    bersih_b = bersihkan_nama(nama_b)
    if bersih_a == "" or bersih_b == "":
        return skor_asli

    skor_bersih = SequenceMatcher(None, bersih_a, bersih_b).ratio()
    return max(skor_asli, skor_bersih)


def cari_nama_mirip(daftar_file, threshold=0.75):
    """Mengelompokkan berkas yang namanya mirip (tanpa melihat isi).

    - Hanya berkas berekstensi sama yang dibandingkan (.pdf dengan .pdf, dst).
    - Berkas masuk ke sebuah kelompok jika kemiripannya dengan salah satu
      anggota kelompok >= threshold (0.0 - 1.0, default 0.75).
    - Hanya kelompok dengan minimal 2 anggota yang dikembalikan.
    """
    kelompok_list = []

    for berkas in daftar_file:
        nama, ekstensi = os.path.splitext(berkas["nama"])
        sudah_masuk = False

        for kelompok in kelompok_list:
            nama_pertama, ekstensi_kelompok = os.path.splitext(kelompok[0]["nama"])
            if ekstensi_kelompok.lower() != ekstensi.lower():
                continue  

            for anggota in kelompok:
                nama_anggota = os.path.splitext(anggota["nama"])[0]
                if hitung_kemiripan(nama, nama_anggota) >= threshold:
                    kelompok.append(berkas)
                    sudah_masuk = True
                    break

            if sudah_masuk:
                break

        if not sudah_masuk:
            kelompok_list.append([berkas])  

    return [kelompok for kelompok in kelompok_list if len(kelompok) >= 2]