import re
from decimal import Decimal, InvalidOperation
from flask import (
    Blueprint,
    current_app,
    render_template,
    redirect,
    url_for,
    flash,
    request,
)
from app import db
from app.decorators import admin_diperlukan
from app.models import Produk, Kategori, StokProduk, Tag, Kegemaran, CartaSaiz
import os, uuid
from werkzeug.utils import secure_filename

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

# Andaian saya: format lorong ialah satu huruf + 1-2 digit (cth. A1, B12).
# Ubah mengikut susun atur kedai anda.
CORAK_LORONG = re.compile(r"^[A-Z][0-9]{1,2}$")
CORAK_BULAT = re.compile(r"^[0-9]+$")
JENIS_PAKAIAN = ("atasan", "bawahan", "dress")

SAMBUNGAN_IMEJ = {"png", "jpg", "jpeg", "webp"}


def simpan_imej(fail):
    """Simpan imej yang dimuat naik, pulangkan nama fail baharu."""
    sambungan = secure_filename(fail.filename).rsplit(".", 1)[-1].lower()
    if sambungan not in SAMBUNGAN_IMEJ:
        raise ValueError("Format imej mesti PNG, JPG atau WEBP.")
    nama = f"{uuid.uuid4().hex}.{sambungan}"
    folder = os.path.join(current_app.root_path, "static", "imej")
    os.makedirs(folder, exist_ok=True)
    fail.save(os.path.join(folder, nama))
    return nama


def data_kosong():
    return {
        "nama": "",
        "kategori": None,
        "penerangan": "",
        "harga": "",
        "warna": "",
        "imej": "",
        "lorong": "",
        "tag_ids": [],
        "stok": [],
    }


def data_dari_produk(p):
    return {
        "nama": p.nama,
        "kategori": p.idKategori,
        "penerangan": p.penerangan or "",
        "harga": p.harga,
        "warna": p.warnaUtama or "",
        "imej": p.imej or "",
        "lorong": p.lorong or "",
        "tag_ids": [t.idTag for t in p.tag],
        "stok": [(s.saiz, s.warna, s.kuantiti) for s in p.stok],
    }


def data_dari_form():
    f = request.form
    return {
        "nama": f.get("nama", "").strip(),
        "kategori": f.get("kategori", type=int),
        "penerangan": f.get("penerangan", "").strip(),
        "harga": f.get("harga", "").strip(),
        "warna": f.get("warna", "").strip().lower(),
        "imej": f.get("imej", "").strip(),
        "lorong": f.get("lorong", "").strip().upper(),
        "tag_ids": [int(x) for x in f.getlist("tag") if x.isdigit()],
        "stok": list(
            zip(f.getlist("saiz"), f.getlist("warna_stok"), f.getlist("kuantiti"))
        ),
    }


def sahkan(d):
    """Pulangkan (senarai ralat, harga, baris stok bersih)."""
    ralat = []
    if not d["nama"]:
        ralat.append("Nama produk diperlukan.")
    if d["kategori"] is None or db.session.get(Kategori, d["kategori"]) is None:
        ralat.append("Sila pilih kategori yang sah.")
    if not d["warna"]:
        ralat.append("Warna utama diperlukan.")

    try:
        harga = Decimal(str(d["harga"]))
        if not harga.is_finite() or harga <= 0 or harga > 100000:
            raise InvalidOperation
    except InvalidOperation:
        harga = None
        ralat.append("Harga mesti nombor lebih daripada 0 dan tidak melebihi 100000.")

    if not CORAK_LORONG.match(d["lorong"]):
        ralat.append("Lorong kosong atau tidak sah (contoh format: A1, B12).")

    baris, dilihat = [], set()
    for saiz, warna, qty in d["stok"]:
        saiz, warna, qty = (
            str(saiz).strip().upper(),
            str(warna).strip().lower(),
            str(qty).strip(),
        )
        if not saiz and not warna and not qty:
            continue
        if not saiz or not warna or not CORAK_BULAT.match(qty):
            ralat.append(
                f"Baris stok tidak sah ({saiz or '?'}/{warna or '?'}): "
                "kuantiti mesti nombor bulat 0 atau lebih."
            )
            continue
        if (saiz, warna) in dilihat:
            ralat.append(f"Saiz {saiz} warna {warna} diisi lebih sekali.")
            continue
        dilihat.add((saiz, warna))
        baris.append((saiz, warna, int(qty)))
    return ralat, harga, baris


def lengkapkan_baris_stok(d):
    d["stok"] = list(d["stok"]) + [("", "", "")] * 3
    return d


def render_borang(d, produk=None):
    return render_template(
        "admin_borang.html",
        d=lengkapkan_baris_stok(d),
        produk=produk,
        kategori_list=Kategori.query.all(),
        tag_list=Tag.query.order_by(Tag.jenisTag, Tag.namaTag).all(),
    )


def simpan(p, d, harga, baris):
    p.nama, p.idKategori, p.penerangan = d["nama"], d["kategori"], d["penerangan"]
    p.harga, p.warnaUtama, p.imej, p.lorong = (
        harga,
        d["warna"],
        d["imej"] or None,
        d["lorong"],
    )
    p.tag = Tag.query.filter(Tag.idTag.in_(d["tag_ids"])).all() if d["tag_ids"] else []
    p.stok = [StokProduk(saiz=s, warna=w, kuantiti=q) for s, w, q in baris]
    db.session.add(p)
    db.session.commit()


@admin_bp.route("/produk")
@admin_diperlukan
def senarai_produk():
    return render_template(
        "admin_produk.html", produk=Produk.query.order_by(Produk.nama).all()
    )


@admin_bp.route("/produk/baru", methods=["GET", "POST"])
@admin_diperlukan
def produk_baru():
    if request.method == "POST":
        d = data_dari_form()
        ralat = []
        fail = request.files.get("fail_imej")
        if fail and fail.filename:
            try:
                d["imej"] = simpan_imej(fail)
            except ValueError as e:
                ralat.append(str(e))
        ralat_form, harga, baris = sahkan(d)
        ralat.extend(ralat_form)
        if ralat:  # 5a
            for r in ralat:
                flash(r, "ralat")
            return render_borang(d)
        simpan(Produk(), d, harga, baris)
        flash("Produk berjaya ditambah.", "berjaya")
        return redirect(url_for("admin.senarai_produk"))
    return render_borang(data_kosong())


@admin_bp.route("/produk/<int:id_produk>/edit", methods=["GET", "POST"])
@admin_diperlukan
def produk_edit(id_produk):
    p = db.get_or_404(Produk, id_produk)
    if request.method == "POST":
        d = data_dari_form()
        ralat = []
        fail = request.files.get("fail_imej")
        if fail and fail.filename:
            try:
                d["imej"] = simpan_imej(fail)
            except ValueError as e:
                ralat.append(str(e))
        ralat_form, harga, baris = sahkan(d)
        ralat.extend(ralat_form)
        if ralat:  # 5a
            for r in ralat:
                flash(r, "ralat")
            return render_borang(d, p)
        simpan(p, d, harga, baris)
        flash("Produk berjaya dikemas kini.", "berjaya")
        return redirect(url_for("admin.senarai_produk"))
    return render_borang(data_dari_produk(p), p)


@admin_bp.route("/produk/<int:id_produk>/padam", methods=["POST"])
@admin_diperlukan
def produk_padam(id_produk):
    p = db.get_or_404(Produk, id_produk)
    Kegemaran.query.filter_by(idProduk=p.idProduk).delete()
    db.session.delete(p)
    db.session.commit()
    flash("Produk berjaya dipadam.", "berjaya")
    return redirect(url_for("admin.senarai_produk"))


@admin_bp.route("/kategori", methods=["GET", "POST"])
@admin_diperlukan
def urus_kategori():
    if request.method == "POST":
        nama = request.form.get("nama", "").strip()
        jenis = request.form.get("jenis", "")
        if not nama or jenis not in JENIS_PAKAIAN:
            flash("Nama kategori dan jenis pakaian yang sah diperlukan.", "ralat")
        else:
            db.session.add(Kategori(namaKategori=nama, jenisPakaian=jenis))
            db.session.commit()
            flash("Kategori berjaya ditambah.", "berjaya")
        return redirect(url_for("admin.urus_kategori"))
    return render_template(
        "admin_kategori.html",
        kategori_list=Kategori.query.all(),
        jenis_list=JENIS_PAKAIAN,
    )


@admin_bp.route("/kategori/<int:id_kat>/padam", methods=["POST"])
@admin_diperlukan
def kategori_padam(id_kat):
    k = db.get_or_404(Kategori, id_kat)
    if k.produk:  # 5b
        flash("Kategori ini masih mempunyai produk, jadi tidak boleh dipadam.", "ralat")
    else:
        CartaSaiz.query.filter_by(idKategori=k.idKategori).delete()
        db.session.delete(k)
        db.session.commit()
        flash("Kategori berjaya dipadam.", "berjaya")
    return redirect(url_for("admin.urus_kategori"))
