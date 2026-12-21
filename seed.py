from werkzeug.security import generate_password_hash
from app import create_app, db
from app.models import *

app = create_app()

with app.app_context():
    if Pengguna.query.first():
        print("Data sudah ada. Berhenti.")
        raise SystemExit

    # Pengguna (tukar kata laluan admin selepas ini)
    db.session.add(
        Pengguna(
            nama="Pentadbir",
            emel="admin@stylematch.my",
            kataLaluan=generate_password_hash("Admin1234"),
            peranan="Pentadbir",
        )
    )
    db.session.add(
        Pengguna(
            nama="Pelanggan Ujian",
            emel="pelanggan@stylematch.my",
            kataLaluan=generate_password_hash("Pelanggan1234"),
            peranan="Pelanggan",
        )
    )

    # Kategori
    atasan = Kategori(namaKategori="Blaus", jenisPakaian="atasan")
    bawahan = Kategori(namaKategori="Seluar", jenisPakaian="bawahan")
    dress = Kategori(namaKategori="Dress", jenisPakaian="dress")
    db.session.add_all([atasan, bawahan, dress])

    # Tag
    tags = {
        n: Tag(namaTag=n, jenisTag=j)
        for n, j in [
            ("kasual", "gaya"),
            ("formal", "gaya"),
            ("elegan", "gaya"),
            ("makan malam", "majlis"),
            ("kerja", "majlis"),
            ("santai", "majlis"),
        ]
    }
    db.session.add_all(tags.values())
    db.session.flush()

    def tambah(kat, nama, harga, warna, lorong, tag_list, saiz_qty):
        p = Produk(
            kategori=kat,
            nama=nama,
            harga=harga,
            warnaUtama=warna,
            lorong=lorong,
            penerangan=f"{nama} (data sampel)",
        )
        p.tag = [tags[t] for t in tag_list]
        p.stok = [StokProduk(saiz=s, warna=warna, kuantiti=q) for s, q in saiz_qty]
        db.session.add(p)

    tambah(
        atasan,
        "Blaus Hitam",
        79,
        "hitam",
        "A1",
        ["elegan", "makan malam"],
        [("S", 5), ("M", 8), ("L", 3)],
    )
    tambah(
        atasan,
        "Blaus Putih",
        59,
        "putih",
        "A1",
        ["formal", "kerja"],
        [("S", 4), ("M", 6), ("L", 0)],
    )
    tambah(
        bawahan,
        "Seluar Kaki Lebar",
        65,
        "hitam",
        "B2",
        ["elegan", "makan malam", "kerja"],
        [("S", 5), ("M", 7), ("L", 4)],
    )
    tambah(
        bawahan,
        "Seluar Jeans",
        89,
        "biru",
        "B3",
        ["kasual", "santai"],
        [("S", 3), ("M", 5), ("L", 5)],
    )
    tambah(
        dress,
        "Dress Bunga",
        120,
        "merah jambu",
        "C1",
        ["elegan", "makan malam"],
        [("S", 2), ("M", 4), ("L", 2)],
    )

    db.session.commit()
    print("Data sampel berjaya dimasukkan.")
