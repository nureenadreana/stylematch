from itertools import product as pasang
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

from app.models import Produk, Tag, PaletWarna, KeserasianWarna, CartaSaiz
from ml.mappings import bina_ciri_pasangan, norm_color_bm, norm_gaya_bm

# Pemalar reka bentuk (D4: nilai N ditetapkan semasa pembangunan)
N_TERATAS = 10  # bilangan produk teratas setiap jenis untuk dipadankan oleh ML
BERAT_ITEM = 0.60  # berat purata skor kesesuaian profil (cosine similarity)
BERAT_COMPAT = 0.40  # berat kebarangkalian keserasian pasangan (compat_model.pkl)
BONUS_WARNA = (
    0.05  # nilai tambahan jika pasangan warna ada dalam jadual admin KeserasianWarna
)
MAKS_GABUNGAN = 3  # bilangan gabungan yang dipaparkan
URUTAN_SAIZ = ["XS", "S", "M", "L", "XL", "XXL"]

PAIR_COLS = [
    "warna_pair",
    "gaya_pair",
    "warna_sama",
    "ada_neutral",
    "keduanya_neutral",
    "gaya_sama",
]

MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "compat_model.pkl"
_COMPAT_MODEL = None


def _muat_model_keserasian():
    """Muat compat_model.pkl sekali sahaja ke memori (lazy load)."""
    global _COMPAT_MODEL
    if _COMPAT_MODEL is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Model keserasian tidak dijumpai di {MODEL_PATH}. "
                "Sila jalankan 'python ml/train_compat_model.py' dahulu."
            )
        _COMPAT_MODEL = joblib.load(MODEL_PATH)
    return _COMPAT_MODEL


def senarai_fitur():
    """Semua tag gaya dan majlis sebagai ciri (lajur vektor)."""
    return [
        t.namaTag
        for t in Tag.query.filter(Tag.jenisTag.in_(["gaya", "majlis"]))
        .order_by(Tag.idTag)
        .all()
    ]


def warna_palet(musim):
    if not musim:
        return set()
    return {
        (p.warna or "").strip().lower()
        for p in PaletWarna.query.filter_by(musim=musim).all()
    }


def cari_calon(bajet):
    """4.3.1 langkah 1: produk yang ada stok dan harga tidak melebihi bajet."""
    return [
        p for p in Produk.query.all() if p.jumlah_stok > 0 and float(p.harga) <= bajet
    ]


def bina_vektor(calon, gaya, majlis, musim, fitur=None):
    """4.3.1 langkah 2: wakilkan produk dan profil sebagai vektor ciri."""
    if fitur is None:
        fitur = senarai_fitur()
    guna_palet = bool(musim)
    lajur = fitur + (["palet"] if guna_palet else [])
    palet = warna_palet(musim)

    baris = {}
    for p in calon:
        nama_tag = {t.namaTag for t in p.tag}
        v = [1.0 if f in nama_tag else 0.0 for f in fitur]
        if guna_palet:
            warna_norm = (p.warnaUtama or "").strip().lower()
            v.append(1.0 if warna_norm in palet else 0.0)
        baris[p.idProduk] = v
    jadual = pd.DataFrame.from_dict(baris, orient="index", columns=lajur)

    profil = [1.0 if f in (gaya, majlis) else 0.0 for f in fitur]
    if guna_palet:
        profil.append(1.0)
    return jadual, pd.Series(profil, index=lajur)


def kedudukan(calon, gaya, majlis, musim):
    """4.3.1 langkah 3: skor kosinus, disusun daripada tertinggi.
    Produk tanpa tag gaya/majlis yang sepadan mendapat skor sifar (D4)."""
    if not calon:
        return []
    fitur = senarai_fitur()
    if not fitur:
        return []
    jadual, profil = bina_vektor(calon, gaya, majlis, musim, fitur=fitur)
    skor = cosine_similarity(profil.values.reshape(1, -1), jadual.values)[0]

    padan_tag = jadual[fitur].values @ profil[fitur].values

    ikut_id = {p.idProduk: p for p in calon}
    hasil = [
        (ikut_id[i], float(s))
        for i, s, m in zip(jadual.index, skor, padan_tag)
        if s > 0 and m > 0
    ]
    hasil.sort(key=lambda x: x[1], reverse=True)
    return hasil


def pasangan_serasi():
    s = set()
    for k in KeserasianWarna.query.all():
        w1 = (k.warna1 or "").strip().lower()
        w2 = (k.warna2 or "").strip().lower()
        s.add((w1, w2))
        s.add((w2, w1))
    return s


def _gaya_kanonik(produk):
    """Ambil satu tag gaya kanonik EN daripada tag jenis 'gaya' produk sahaja."""
    for t in produk.tag:
        if t.jenisTag == "gaya":
            g = norm_gaya_bm(t.namaTag)
            if g != "general":
                return g
    return "general"


def bentuk_gabungan(berskor, bajet):
    """4.3.2: atasan + bawahan (skor ML Polyvore + bonus admin) atau dress, dalam bajet."""

    serasi = pasangan_serasi()
    ikut_jenis = {"atasan": [], "bawahan": [], "dress": []}
    for p, s in berskor:
        jenis = p.kategori.jenisPakaian
        if jenis in ikut_jenis:
            ikut_jenis[jenis].append((p, s))

    gabungan = []
    atasan = ikut_jenis["atasan"][:N_TERATAS]
    bawahan = ikut_jenis["bawahan"][:N_TERATAS]

    calon_pasangan = []
    pair_rows = []
    for (a, sa), (b, sb) in pasang(atasan, bawahan):
        jumlah = float(a.harga) + float(b.harga)
        if jumlah > bajet:
            continue
        pair_rows.append(
            bina_ciri_pasangan(
                norm_color_bm(a.warnaUtama or ""),
                norm_color_bm(b.warnaUtama or ""),
                _gaya_kanonik(a),
                _gaya_kanonik(b),
            )
        )
        calon_pasangan.append((a, sa, b, sb, jumlah))

    if calon_pasangan:
        model = _muat_model_keserasian()
        X_pair = pd.DataFrame(pair_rows)[PAIR_COLS]
        compat_probs = (
            model.predict_proba(X_pair)[:, 1]
            if model is not None
            else [0.5] * len(pair_rows)
        )

        for (a, sa, b, sb, jumlah), c_prob in zip(calon_pasangan, compat_probs):
            wa = (a.warnaUtama or "").strip().lower()
            wb = (b.warnaUtama or "").strip().lower()
            serasi_warna = (wa, wb) in serasi
            purata_item = (sa + sb) / 2
            skor = purata_item + BERAT_COMPAT * (float(c_prob) - 0.5)
            if serasi_warna:
                skor += BONUS_WARNA
            gabungan.append(
                {
                    "item": [a, b],
                    "jumlah": jumlah,
                    "skor": min(skor, 1.0),
                    "skor_ml": round(float(c_prob), 4),
                    "warna_serasi": serasi_warna,
                }
            )

    for d, sd in ikut_jenis["dress"][:N_TERATAS]:
        gabungan.append(
            {
                "item": [d],
                "jumlah": float(d.harga),
                "skor": sd,
                "skor_ml": None,
                "warna_serasi": False,
            }
        )

    gabungan.sort(key=lambda g: g["skor"], reverse=True)
    return gabungan[:MAKS_GABUNGAN]


def cadang_saiz(produk, tinggi, berat):
    """4.3.3: pulangkan (saiz, ada_stok) atau None jika tiada data profil/carta."""
    if tinggi is None or berat is None:
        return None
    carta = [
        c
        for c in CartaSaiz.query.filter_by(idKategori=produk.idKategori).all()
        if None not in (c.tinggiMin, c.tinggiMax, c.beratMin, c.beratMax)
    ]
    if not carta:
        return None

    tinggi, berat = float(tinggi), float(berat)
    sepadan = [
        c
        for c in carta
        if float(c.tinggiMin) <= tinggi <= float(c.tinggiMax)
        and float(c.beratMin) <= berat <= float(c.beratMax)
    ]

    if sepadan:
        sepadan.sort(
            key=lambda c: URUTAN_SAIZ.index(c.saiz) if c.saiz in URUTAN_SAIZ else 99
        )
    else:
        # Fallback: pilih saiz paling hampir (setiap 10 cm ≈ setiap 5 kg)
        def _jarak(c):
            dt = (
                max(float(c.tinggiMin) - tinggi, 0.0, tinggi - float(c.tinggiMax))
                / 10.0
            )
            db = max(float(c.beratMin) - berat, 0.0, berat - float(c.beratMax)) / 5.0
            urut = URUTAN_SAIZ.index(c.saiz) if c.saiz in URUTAN_SAIZ else 99
            return (dt**2 + db**2, urut)

        sepadan = [min(carta, key=_jarak)]

    ada_stok = {s.saiz for s in produk.stok if s.kuantiti > 0}
    for c in sepadan:
        if c.saiz in ada_stok:
            return (c.saiz, True)
    return (sepadan[0].saiz, False)


def jana(tinggi, berat, gaya, majlis, bajet, musim=None):
    """Fungsi utama. Pulangkan kamus dengan 'status', 'produk' dan 'gabungan'."""
    if bajet is None or not (gaya or majlis):
        return {"status": "profil_kurang", "produk": [], "gabungan": []}  # 2a
    calon = cari_calon(bajet)
    berskor = kedudukan(calon, gaya, majlis, musim)
    if not berskor:
        return {"status": "tiada_produk", "produk": [], "gabungan": []}  # 5a
    produk = [
        {"produk": p, "skor": s, "saiz": cadang_saiz(p, tinggi, berat)}
        for p, s in berskor
    ]
    gabungan = bentuk_gabungan(berskor, bajet)
    return {
        "status": "ok" if gabungan else "tiada_gabungan",  # 7a
        "produk": produk,
        "gabungan": gabungan,
    }


def _muat_model_keserasian():
    global _COMPAT_MODEL
    if _COMPAT_MODEL is None and MODEL_PATH.exists():
        _COMPAT_MODEL = joblib.load(MODEL_PATH)
    return _COMPAT_MODEL
