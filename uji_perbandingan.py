from app import create_app, enjin

app = create_app()
PROFIL = [
    ("elegan", "makan malam", 150),
    ("kasual", "santai", 150),
    ("formal", "kerja", 150),
    ("elegan", "kerja", 200),
]

with app.app_context():
    for gaya, majlis, bajet in PROFIL:
        print(f"\n### {gaya} / {majlis} / RM{bajet}")
        for berat in (0.0, 0.4):
            enjin.BERAT_COMPAT = berat
            h = enjin.jana(160, 55, gaya, majlis, bajet)
            print(f"  BERAT_COMPAT={berat}  status={h['status']}")
            for g in h["gabungan"]:
                nama = " + ".join(p.nama for p in g["item"])
                print(
                    f"    {nama:38} RM{g['jumlah']:.0f} skor={g['skor']:.3f} ml={g['skor_ml']}"
                )
