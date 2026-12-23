import re
from flask import Blueprint, render_template, request, flash
from flask_login import login_required, current_user
from sqlalchemy import and_
from app import db
from app.models import Produk, Kategori, StokProduk, Tag

katalog_bp = Blueprint("katalog", __name__)

# Kumpulan rona warna (sokong BM & BI)
KUMPULAN_WARNA = {
    "merah": {
        "merah",
        "maroon",
        "burgundy",
        "merah gelap",
        "red",
        "crimson",
        "wine",
        "karat",
        "rust",
    },
    "pink": {
        "pink",
        "merah jambu",
        "rose",
        "dusty pink",
        "blush",
        "coral",
        "peach",
        "salmon",
        "magenta",
        "fuchsia",
    },
    "oren": {
        "oren",
        "jingga",
        "orange",
        "terracotta",
        "rust",
        "peach",
        "coral",
        "apricot",
        "mustard",
    },
    "kuning": {"kuning", "yellow", "mustard", "emas", "gold", "lemon", "cream", "krim"},
    "hijau": {
        "hijau",
        "green",
        "sage",
        "olive",
        "zaitun",
        "emerald",
        "zamrud",
        "mint",
        "teal",
        "khaki",
        "army",
        "forest",
    },
    "biru": {
        "biru",
        "blue",
        "navy",
        "biru gelap",
        "biru muda",
        "biru tua",
        "baby blue",
        "sky blue",
        "royal blue",
        "denim",
        "indigo",
        "cobalt",
        "teal",
        "cyan",
        "turquoise",
    },
    "ungu": {
        "ungu",
        "purple",
        "lavender",
        "lilac",
        "plum",
        "violet",
        "mauve",
        "magenta",
    },
    "coklat": {
        "coklat",
        "brown",
        "tan",
        "camel",
        "beige",
        "khaki",
        "nude",
        "mocca",
        "mocha",
        "espresso",
        "taupe",
        "caramel",
        "coklat gelap",
        "coklat muda",
    },
    "putih": {
        "putih",
        "white",
        "cream",
        "krim",
        "ivory",
        "off-white",
        "broken white",
        "beige",
        "nude",
    },
    "kelabu": {
        "kelabu",
        "grey",
        "gray",
        "charcoal",
        "silver",
        "perak",
        "ash",
        "slate",
        "hitam",
    },
    "hitam": {"hitam", "black", "charcoal", "kelabu gelap", "dark grey"},
}


def _semua_kumpulan(teks):
    if not teks:
        return set()
    bersih = teks.strip().lower()
    token = set(re.split(r"[\s\-_/]+", bersih))
    kumpulan = set()
    for nama_kump, ahli in KUMPULAN_WARNA.items():
        if bersih in ahli or (token & ahli):
            kumpulan.add(nama_kump)
    return kumpulan


def cari_warna_serupa(produk, had=12):
    sasaran = (produk.warnaUtama or "").strip().lower()
    if not sasaran:
        sasaran = next(
            ((s.warna or "").strip().lower() for s in produk.stok if s.warna),
            "",
        )

    kumpulan_sasaran = _semua_kumpulan(sasaran)
    calon_list = Produk.query.filter(Produk.idProduk != produk.idProduk).all()
    hasil = []

    if sasaran:
        for lain in calon_list:
            utama_lain = (lain.warnaUtama or "").strip().lower()
            stok_lain = {(s.warna or "").strip().lower() for s in lain.stok if s.warna}

            if utama_lain and utama_lain == sasaran:
                skor = 0  # Warna utama tepat sama
            elif sasaran in stok_lain:
                skor = 1  # Ada varian stok warna tepat sama
            elif kumpulan_sasaran and (_semua_kumpulan(utama_lain) & kumpulan_sasaran):
                skor = 2  # Tona warna utama serumpun
            elif kumpulan_sasaran and any(
                _semua_kumpulan(w) & kumpulan_sasaran for w in stok_lain
            ):
                skor = 3  # Ada varian stok warna serumpun
            else:
                continue

            # Utamakan skor paling dekat, ada stok, dan produk terkini
            hasil.append((skor, lain.jumlah_stok <= 0, -lain.idProduk, lain))

    if hasil:
        hasil.sort(key=lambda x: (x[0], x[1], x[2]))
        return [x[3] for x in hasil[:had]], True

    # Fallback jika tiada produk lain yang warna serupa
    calon_list.sort(key=lambda x: (x.jumlah_stok <= 0, -x.idProduk))
    return calon_list[:had], False


def id_kegemaran():
    if current_user.is_authenticated and current_user.peranan == "Pelanggan":
        return {k.idProduk for k in current_user.kegemaran}
    return set()


@katalog_bp.route("/katalog")
@login_required
def katalog():
    q = request.args.get("q", "").strip()
    id_kat = request.args.get("kategori", type=int)
    saiz = request.args.get("saiz", "")
    warna = request.args.get("warna", "")
    id_gaya = request.args.get("gaya", type=int)
    harga_min = request.args.get("harga_min", type=float)
    harga_max = request.args.get("harga_max", type=float)

    # 7a: julat harga tidak sah
    if harga_min is not None and harga_max is not None and harga_min > harga_max:
        flash("Julat harga tidak sah: harga minimum melebihi harga maksimum.", "ralat")
        harga_min = harga_max = None

    query = Produk.query
    if q:
        query = query.filter(Produk.nama.ilike(f"%{q}%"))
    if id_kat:
        query = query.filter(Produk.idKategori == id_kat)
    if saiz or warna:
        syarat = [StokProduk.kuantiti > 0]
        if saiz:
            syarat.append(StokProduk.saiz == saiz)
        if warna:
            syarat.append(StokProduk.warna == warna)
        query = query.filter(Produk.stok.any(and_(*syarat)))
    if id_gaya:
        query = query.filter(Produk.tag.any(Tag.idTag == id_gaya))
    if harga_min is not None:
        query = query.filter(Produk.harga >= harga_min)
    if harga_max is not None:
        query = query.filter(Produk.harga <= harga_max)

    senarai = query.order_by(Produk.nama).all()

    return render_template(
        "katalog.html",
        produk=senarai,
        q=q,
        id_kat=id_kat,
        saiz=saiz,
        warna=warna,
        id_gaya=id_gaya,
        harga_min=harga_min,
        harga_max=harga_max,
        kategori_list=Kategori.query.all(),
        gaya_list=Tag.query.filter_by(jenisTag="gaya").all(),
        saiz_list=[r[0] for r in db.session.query(StokProduk.saiz).distinct().all()],
        warna_list=[r[0] for r in db.session.query(StokProduk.warna).distinct().all()],
        fav_ids=id_kegemaran(),
    )


@katalog_bp.route("/produk/<int:id_produk>")
@login_required
def butiran(id_produk):
    produk = db.get_or_404(Produk, id_produk)
    serupa, ikut_warna = cari_warna_serupa(produk, had=12)
    return render_template(
        "butiran.html",
        p=produk,
        fav_ids=id_kegemaran(),
        produk_serupa=serupa,
        ikut_warna=ikut_warna,
    )