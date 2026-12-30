from app import create_app, db
from app.models import PaletWarna

TAMBAH = {
    "Spring": ["cream", "ivory", "coklat muda", "biru muda"],
    "Summer": ["biru muda", "denim", "kelabu"],
    "Autumn": ["beige", "khaki", "coklat", "coklat muda", "maroon", "merah gelap"],
    "Winter": ["navy", "biru gelap", "burgundy"],
}

app = create_app()
with app.app_context():
    for musim, senarai in TAMBAH.items():
        for warna in senarai:
            if not PaletWarna.query.filter_by(musim=musim, warna=warna).first():
                db.session.add(PaletWarna(musim=musim, warna=warna))
    db.session.commit()
    print("Selesai.")
