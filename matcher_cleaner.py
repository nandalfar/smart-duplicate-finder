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
            # Misalnya berkas sedang dibuka aplikasi lain atau sudah tidak ada
            gagal.append({"path": path, "alasan": str(error)})

    return {
        "jumlah_sukses": sukses,
        "jumlah_gagal": len(gagal),
        "daftar_gagal": gagal,
    }