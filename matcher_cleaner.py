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