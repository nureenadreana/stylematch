from flask import Blueprint, render_template, request
from flask_login import current_user
from sqlalchemy import text
from app import db
from app.models import Produk, Kategori, Kegemaran

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    id_kat = request.args.get("kategori", type=int)

    kategori_list = Kategori.query.order_by(Kategori.idKategori.asc()).all()
    kategori_map = {k.idKategori: k.namaKategori for k in kategori_list}

    query = Produk.query
    if id_kat in kategori_map:
        query = query.filter_by(idKategori=id_kat)
    else:
        id_kat = None

    # 4 baris x 4 kolum = 16 produk terkini
    produk = query.order_by(Produk.idProduk.desc()).limit(16).all()

    # Status ikon hati (samakan nama kolum dengan route katalog kamu jika berbeza)
    fav_ids = set()
    if (
        current_user.is_authenticated
        and getattr(current_user, "peranan", None) == "Pelanggan"
    ):
        fav_ids = {
            k.idProduk
            for k in Kegemaran.query.filter_by(idPengguna=current_user.idPengguna).all()
        }

    return render_template(
        "index.html",
        produk=produk,
        kategori_list=kategori_list,
        kategori_map=kategori_map,
        id_kat=id_kat,
        fav_ids=fav_ids,
    )


@main_bp.route("/dbtest")
def dbtest():
    db.session.execute(text("SELECT 1"))
    return "Sambungan MySQL berjaya!"
