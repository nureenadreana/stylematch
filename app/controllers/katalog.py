from flask import Blueprint, render_template, request, flash
from flask_login import login_required, current_user
from sqlalchemy import and_
from app import db
from app.models import Produk, Kategori, StokProduk, Tag

katalog_bp = Blueprint("katalog", __name__)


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
    return render_template("butiran.html", p=produk, fav_ids=id_kegemaran())
