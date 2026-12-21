from app import create_app
from app.enjin import jana

app = create_app()
with app.app_context():
    for musim in (None, "Winter"):
        print(f"\n=== Palet: {musim} ===")
        h = jana(
            tinggi=160,
            berat=55,
            gaya="elegan",
            majlis="makan malam",
            bajet=150,
            musim=musim,
        )
        print("Status:", h["status"])
        for r in h["produk"]:
            print(f"  {r['produk'].nama:22} skor={r['skor']:.3f} saiz={r['saiz']}")
        for g in h["gabungan"]:
            nama = " + ".join(p.nama for p in g["item"])
            print(f"  GABUNGAN: {nama} | RM{g['jumlah']:.0f} | skor={g['skor']:.3f}")
    print("\n=== Bajet RM50 (terlalu rendah) ===")
    print(jana(160, 55, "elegan", "makan malam", 50)["status"])
    print("=== Profil kosong ===")
    print(jana(None, None, None, None, None)["status"])
