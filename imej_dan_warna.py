from app import create_app, db
from app.models import Produk, StokProduk, Kategori, Tag

app = create_app()

# nama produk: (fail imej, warna baharu atau None kalau kekal)
PADANAN = {
    "Blaus Hitam": ("blaus.png", None),
    "Blaus Putih": ("kemeja.png", None),
    "Seluar Kaki Lebar": ("seluar.png", "perang muda"),
    "Dress Bunga": ("dress.png", "hijau"),
}

with app.app_context():
    for nama, (fail, warna) in PADANAN.items():
        p = Produk.query.filter_by(nama=nama).first()
        if not p:
            print("Tiada produk:", nama)
            continue
        p.imej = fail
        if warna:
            p.warnaUtama = warna
            for s in p.stok:
                s.warna = warna

    # Dua produk baharu daripada prototaip
    tags = {t.namaTag: t for t in Tag.query.all()}
    atasan = Kategori.query.filter_by(jenisPakaian="atasan").first()
    bawahan = Kategori.query.filter_by(jenisPakaian="bawahan").first()

    def baru(kat, nama, harga, warna, lorong, imej, tag_list, saiz_qty):
        if Produk.query.filter_by(nama=nama).first():
            return
        p = Produk(
            kategori=kat,
            nama=nama,
            harga=harga,
            warnaUtama=warna,
            lorong=lorong,
            imej=imej,
            penerangan=f"{nama} (data sampel)",
        )
        p.tag = [tags[t] for t in tag_list if t in tags]
        p.stok = [StokProduk(saiz=s, warna=warna, kuantiti=q) for s, q in saiz_qty]
        db.session.add(p)

    baru(
        atasan,
        "Blaus Biru",
        59,
        "biru",
        "A2",
        "blausbiru.png",
        ["kasual", "santai"],
        [("S", 4), ("M", 6), ("L", 3)],
    )
    baru(
        bawahan,
        "Skirt Midi",
        75,
        "merah jambu",
        "B4",
        "skirt.png",
        ["elegan", "kerja"],
        [("S", 3), ("M", 5), ("L", 2)],
    )

    db.session.commit()
    print("Imej dan warna dikemas kini.")
