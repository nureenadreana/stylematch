from app import create_app, db
from app.models import Kategori, CartaSaiz, KeserasianWarna, PaletWarna

app = create_app()

# Saiz: (saiz, tinggiMin, tinggiMax, beratMin, beratMax)
# Julat sengaja bertindih sedikit supaya tiada jurang antara saiz.
SAIZ = [("S", 140, 160, 35, 52), ("M", 155, 168, 50, 65), ("L", 165, 180, 62, 85)]

# Pasangan warna serasi (disemak dua hala oleh enjin).
SERASI = [
    ("hitam", "putih"),
    ("hitam", "perang muda"),
    ("hitam", "merah jambu"),
    ("putih", "perang muda"),
    ("putih", "biru"),
    ("putih", "merah jambu"),
    ("putih", "hijau"),
    ("biru", "perang muda"),
    ("biru", "merah jambu"),
]

# Warna produk yang tergolong dalam setiap palet musim (data sampel).
PALET = {
    "Spring": ["putih", "perang muda", "merah jambu"],
    "Summer": ["biru", "merah jambu"],
    "Autumn": ["perang muda", "hijau"],
    "Winter": ["hitam", "putih", "biru"],
}

with app.app_context():
    if (
        CartaSaiz.query.first()
        or KeserasianWarna.query.first()
        or PaletWarna.query.first()
    ):
        print("Data pengesyoran sudah ada. Berhenti.")
        raise SystemExit

    for jenis in ("atasan", "bawahan", "dress"):
        kat = Kategori.query.filter_by(jenisPakaian=jenis).all()
        for k in kat:
            for saiz, tmin, tmax, bmin, bmax in SAIZ:
                db.session.add(
                    CartaSaiz(
                        idKategori=k.idKategori,
                        saiz=saiz,
                        tinggiMin=tmin,
                        tinggiMax=tmax,
                        beratMin=bmin,
                        beratMax=bmax,
                    )
                )

    for w1, w2 in SERASI:
        db.session.add(KeserasianWarna(warna1=w1, warna2=w2))

    for musim, senarai in PALET.items():
        for warna in senarai:
            db.session.add(PaletWarna(musim=musim, warna=warna))

    db.session.commit()
    print("Data pengesyoran berjaya dimasukkan.")
