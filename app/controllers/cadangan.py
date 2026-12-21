from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import Tag
from app import enjin

cadangan_bp = Blueprint("cadangan", __name__)


def nombor(nilai):
    return float(nilai) if nilai is not None else None


@cadangan_bp.route("/cadangan", methods=["GET", "POST"])
@login_required
def cadangan():
    if current_user.peranan != "Pelanggan":
        flash("Cadangan pakaian untuk pelanggan sahaja.", "ralat")
        return redirect(url_for("main.index"))

    profil = current_user.profil
    if profil is None:  # 2a
        flash("Sila lengkapkan profil dahulu sebelum mendapatkan cadangan.", "ralat")
        return redirect(url_for("profil.urus_profil"))

    majlis_list = Tag.query.filter_by(jenisTag="majlis").all()
    gaya_list = Tag.query.filter_by(jenisTag="gaya").all()
    nilai = {
        "gaya": "",
        "majlis": "",
        "bajet": nombor(profil.bajet) if profil.bajet is not None else "",
    }
    hasil = None

    if request.method == "POST":
        gaya = request.form.get("gaya", "")
        majlis = request.form.get("majlis", "")
        nilai.update(
            gaya=gaya, majlis=majlis, bajet=request.form.get("bajet", "").strip()
        )
        try:
            bajet = float(nilai["bajet"])
            if bajet <= 0 or bajet > 100000:
                raise ValueError
        except ValueError:
            flash(
                "Bajet mesti nombor lebih daripada 0 dan tidak melebihi 100000.",
                "ralat",
            )
            return render_template(
                "cadangan.html",
                profil=profil,
                majlis_list=majlis_list,
                gaya_list=gaya_list,
                nilai=nilai,
                hasil=None,
            )
        hasil = enjin.jana(
            nombor(profil.ketinggian),
            nombor(profil.berat),
            gaya or None,
            majlis or None,
            bajet,
            profil.paletMusim or None,
        )
        hasil["bajet"] = bajet

    return render_template(
        "cadangan.html",
        profil=profil,
        majlis_list=majlis_list,
        gaya_list=gaya_list,
        nilai=nilai,
        hasil=hasil,
    )
