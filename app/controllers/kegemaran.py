from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Kegemaran, Produk

kegemaran_bp = Blueprint("kegemaran", __name__)


def balik_ke(lalai):
    """Redirect ke halaman asal, hanya jika ia laluan dalaman (elak open redirect)."""
    sasaran = request.form.get("balik", "")
    if sasaran.startswith("/") and not sasaran.startswith("//"):
        return redirect(sasaran)
    return redirect(url_for(lalai))


def semak_pelanggan():
    if current_user.peranan != "Pelanggan":
        flash("Fungsi kegemaran untuk pelanggan sahaja.", "ralat")
        return False
    return True


@kegemaran_bp.route("/kegemaran")
@login_required
def senarai():
    if not semak_pelanggan():
        return redirect(url_for("main.index"))
    baris = (
        db.session.query(Kegemaran, Produk)
        .join(Produk, Kegemaran.idProduk == Produk.idProduk)
        .filter(Kegemaran.idPengguna == current_user.idPengguna)
        .order_by(Kegemaran.tarikhTambah.desc())
        .all()
    )
    return render_template("kegemaran.html", senarai=baris)


@kegemaran_bp.route("/kegemaran/tambah/<int:id_produk>", methods=["POST"])
@login_required
def tambah(id_produk):
    if not semak_pelanggan():
        return redirect(url_for("main.index"))
    produk = db.get_or_404(Produk, id_produk)
    sedia_ada = Kegemaran.query.filter_by(
        idPengguna=current_user.idPengguna, idProduk=produk.idProduk
    ).first()
    if sedia_ada:  # 2a
        flash("Produk ini sudah ada dalam senarai kegemaran.", "ralat")
    else:
        db.session.add(
            Kegemaran(idPengguna=current_user.idPengguna, idProduk=produk.idProduk)
        )
        db.session.commit()
        flash("Produk ditambah ke kegemaran.", "berjaya")
    return balik_ke("katalog.katalog")


@kegemaran_bp.route("/kegemaran/buang/<int:id_produk>", methods=["POST"])
@login_required
def buang(id_produk):
    if not semak_pelanggan():
        return redirect(url_for("main.index"))
    Kegemaran.query.filter_by(
        idPengguna=current_user.idPengguna, idProduk=id_produk
    ).delete()
    db.session.commit()
    flash("Produk dibuang daripada kegemaran.", "berjaya")
    return balik_ke("kegemaran.senarai")
