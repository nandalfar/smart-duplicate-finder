def format_ukuran(total_byte):
    """Mengubah ukuran dalam byte menjadi teks yang mudah dibaca (B/KB/MB/GB)."""
    satuan = ["B", "KB", "MB", "GB"]
    ukuran = float(total_byte)
    indeks = 0

    # Bagi 1024 terus selama ukurannya masih >= 1024 dan satuan belum mentok di GB
    while ukuran >= 1024 and indeks < len(satuan) - 1:
        ukuran = ukuran / 1024
        indeks = indeks + 1

    if indeks == 0:
        return f"{int(ukuran)} {satuan[indeks]}"
    return f"{ukuran:.2f} {satuan[indeks]}"