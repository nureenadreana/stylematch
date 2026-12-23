from app import create_app, db
from app.models import Kategori, Produk, StokProduk, Tag

app = create_app()

# (namaKategori, jenisPakaian)
KATEGORI_DATA = [
    ("Blaus", "atasan"),
    ("Seluar", "bawahan"),
    ("Dress", "dress"),
    ("Skirt", "bawahan"),
    ("Outerwear", "luaran"),
    ("Kasut", "kasut"),
    ("Aksesori", "aksesori"),
]

TAG_DATA = [
    ("kasual", "gaya"),
    ("formal", "gaya"),
    ("elegan", "gaya"),
    ("makan malam", "majlis"),
    ("kerja", "majlis"),
    ("santai", "majlis"),
]

# (kategori, nama, harga, warnaUtama, lorong, tag_list, saiz_qty)
PRODUK_DATA = [
    # --- Kumpulan Biru ---
    (
        "Blaus",
        "Kemeja Linen Biru Muda",
        65,
        "biru muda",
        "A1",
        ["kasual", "santai"],
        [("S", 4), ("M", 6), ("L", 4)],
    ),
    (
        "Seluar",
        "Seluar Denim Wide-Leg",
        89,
        "biru gelap",
        "B1",
        ["kasual", "santai"],
        [("S", 5), ("M", 7), ("L", 4)],
    ),
    (
        "Outerwear",
        "Jaket Denim Vintage",
        119,
        "denim",
        "D1",
        ["kasual", "santai"],
        [("S", 3), ("M", 5), ("L", 3)],
    ),
    (
        "Dress",
        "Dress Midi Satin Navy",
        139,
        "navy",
        "E1",
        ["elegan", "makan malam"],
        [("S", 2), ("M", 4), ("L", 2)],
    ),
    # --- Kumpulan Coklat / Earth Tone ---
    (
        "Blaus",
        "Vest Knitwear Coklat Muda",
        55,
        "coklat muda",
        "A2",
        ["kasual", "santai"],
        [("S", 4), ("M", 6), ("L", 3)],
    ),
    (
        "Seluar",
        "Seluar Cargo Beige",
        79,
        "beige",
        "B2",
        ["kasual", "santai"],
        [("S", 3), ("M", 5), ("L", 0)],
    ),
    (
        "Outerwear",
        "Blazer Khaki Oversized",
        115,
        "khaki",
        "D2",
        ["formal", "kerja"],
        [("S", 3), ("M", 4), ("L", 3)],
    ),
    (
        "Kasut",
        "Sandals Bertali Coklat",
        69,
        "coklat",
        "F1",
        ["kasual", "santai"],
        [("37", 3), ("38", 5), ("39", 4)],
    ),
    # --- Kumpulan Putih / Cream ---
    (
        "Blaus",
        "Kemeja Putih Minimalis",
        59,
        "putih",
        "A3",
        ["formal", "kerja"],
        [("S", 5), ("M", 8), ("L", 4)],
    ),
    (
        "Blaus",
        "Sweater Knitwear Cream",
        75,
        "cream",
        "A4",
        ["kasual", "santai"],
        [("S", 4), ("M", 6), ("L", 3)],
    ),
    (
        "Skirt",
        "Skirt Midi Ivory",
        69,
        "ivory",
        "C1",
        ["elegan", "kerja"],
        [("S", 3), ("M", 5), ("L", 3)],
    ),
    (
        "Kasut",
        "Sneakers Kasual Putih",
        99,
        "putih",
        "F2",
        ["kasual", "santai"],
        [("37", 4), ("38", 6), ("39", 4)],
    ),
    # --- Kumpulan Hitam / Kelabu ---
    (
        "Blaus",
        "Blaus Ribbed Hitam",
        45,
        "hitam",
        "A5",
        ["kasual", "santai"],
        [("S", 6), ("M", 8), ("L", 5)],
    ),
    (
        "Seluar",
        "Seluar Wide-Leg Hitam",
        79,
        "hitam",
        "B3",
        ["formal", "kerja"],
        [("S", 4), ("M", 7), ("L", 4)],
    ),
    (
        "Skirt",
        "Skirt Pleated Hitam",
        65,
        "hitam",
        "C2",
        ["elegan", "makan malam"],
        [("S", 3), ("M", 5), ("L", 3)],
    ),
    (
        "Outerwear",
        "Cardigan Knit Kelabu",
        85,
        "kelabu",
        "D3",
        ["kasual", "santai"],
        [("S", 3), ("M", 5), ("L", 2)],
    ),
    # --- Kumpulan Merah / Burgundy / Maroon ---
    (
        "Blaus",
        "Blaus Satin Burgundy",
        69,
        "burgundy",
        "A6",
        ["elegan", "makan malam"],
        [("S", 4), ("M", 6), ("L", 3)],
    ),
    (
        "Skirt",
        "Skirt Satin Maroon",
        75,
        "maroon",
        "C3",
        ["elegan", "makan malam"],
        [("S", 3), ("M", 5), ("L", 2)],
    ),
    (
        "Dress",
        "Dress Pleated Merah Gelap",
        149,
        "merah gelap",
        "E2",
        ["formal", "makan malam"],
        [("S", 2), ("M", 3), ("L", 2)],
    ),
    # Sengaja set 0 untuk demo lencana "Habis stok"
    (
        "Aksesori",
        "Beg Tangan Mini Maroon",
        65,
        "maroon",
        "F3",
        ["elegan", "makan malam"],
        [("Free", 0)],
    ),
]

with app.app_context():
    # Ambil atau cipta Kategori
    kategori_map = {}
    for nama_kat, jenis in KATEGORI_DATA:
        kat = Kategori.query.filter_by(namaKategori=nama_kat).first()
        if not kat:
            kat = Kategori(namaKategori=nama_kat, jenisPakaian=jenis)
            db.session.add(kat)
            db.session.flush()
        kategori_map[nama_kat] = kat

    # Ambil atau cipta Tag
    tag_map = {}
    for nama_tag, jenis_tag in TAG_DATA:
        tag = Tag.query.filter_by(namaTag=nama_tag).first()
        if not tag:
            tag = Tag(namaTag=nama_tag, jenisTag=jenis_tag)
            db.session.add(tag)
            db.session.flush()
        tag_map[nama_tag] = tag

    ditambah = 0
    dilangkau = 0

    for nama_kat, nama, harga, warna, lorong, tag_list, saiz_qty in PRODUK_DATA:
        if Produk.query.filter_by(nama=nama).first():
            dilangkau += 1
            continue

        p = Produk(
            kategori=kategori_map[nama_kat],
            nama=nama,
            harga=harga,
            warnaUtama=warna,
            lorong=lorong,
            penerangan=f"{nama} warna {warna}, sesuai untuk gaya {tag_list[0]}.",
        )
        p.tag = [tag_map[t] for t in tag_list]
        p.stok = [StokProduk(saiz=s, warna=warna, kuantiti=q) for s, q in saiz_qty]
        db.session.add(p)
        ditambah += 1

    db.session.commit()
    print(
        f"Selesai: {ditambah} produk ditambah, {dilangkau} produk dilangkau (sudah wujud)."
    )
