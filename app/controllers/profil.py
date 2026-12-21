from decimal import Decimal, InvalidOperation
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import ProfilPelanggan, Tag

profil_bp = Blueprint("profil", __name__)

MUSIM = ["Spring", "Summer", "Autumn", "Winter"]

HURAIAN = {
    "Spring": "Hangat dan cerah",
    "Summer": "Sejuk dan lembut",
    "Autumn": "Hangat dan pekat",
    "Winter": "Sejuk dan jelas",
}

PALET_VISUAL = {
    "Spring": [
        {"nama": "krim hangat", "hex": "#FFF5C2"},
        {"nama": "karamel", "hex": "#C98A42"},
        {"nama": "kuning cerah", "hex": "#F5D836"},
        {"nama": "koral", "hex": "#F27457"},
        {"nama": "hijau pucuk", "hex": "#84C144"},
        {"nama": "biru terang", "hex": "#2B7BBB"},
    ],
    "Summer": [
        {"nama": "krim lembut", "hex": "#F5F4E6"},
        {"nama": "merah jambu pastel", "hex": "#F0B9CC"},
        {"nama": "ros lembut", "hex": "#C9658B"},
        {"nama": "hijau pudina", "hex": "#8CC49E"},
        {"nama": "biru debu", "hex": "#5C85AC"},
        {"nama": "lavender", "hex": "#BDB2D8"},
    ],
    "Autumn": [
        {"nama": "krim pasir", "hex": "#EADBB2"},
        {"nama": "coklat gelap", "hex": "#4A2B18"},
        {"nama": "mustard", "hex": "#D4A024"},
        {"nama": "oren labu", "hex": "#E27225"},
        {"nama": "merah bata", "hex": "#B52B1E"},
        {"nama": "hijau zaitun", "hex": "#8B9E38"},
    ],
    "Winter": [
        {"nama": "putih bersih", "hex": "#FFFFFF"},
        {"nama": "hitam pekat", "hex": "#141414"},
        {"nama": "merah delima", "hex": "#C41422"},
        {"nama": "magenta", "hex": "#E6197B"},
        {"nama": "hijau zamrud", "hex": "#008A47"},
        {"nama": "biru diraja", "hex": "#0E3B9C"},
    ],
}


def baca_nombor(nama, minimum, maksimum, label):
    """Kosong = None (3a). Di luar julat/format salah = ValueError (5a)."""
    nilai = request.form.get(nama, "").strip()
    if nilai == "":
        return None
    try:
        n = Decimal(nilai)
    except InvalidOperation:
        raise ValueError(f"{label} mesti nombor.")
    if not n.is_finite() or n < minimum or n > maksimum:
        raise ValueError(f"{label} mesti antara {minimum} dan {maksimum}.")
    return n


@profil_bp.route("/profil", methods=["GET", "POST"])
@login_required
def urus_profil():
    if current_user.peranan != "Pelanggan":
        flash("Halaman profil untuk pelanggan sahaja.", "ralat")
        return redirect(url_for("main.index"))

    profil = current_user.profil

    if request.method == "POST":
        if not request.form.get("setuju"):  # 5b
            flash(
                "Persetujuan diperlukan. Tiada data peribadi baharu disimpan.", "ralat"
            )
            return render_template("profil.html", profil=profil)
        try:  # 5a
            ketinggian = baca_nombor("ketinggian", 100, 250, "Ketinggian (cm)")
            berat = baca_nombor("berat", 20, 300, "Berat (kg)")
            bajet = baca_nombor("bajet", 1, 100000, "Bajet (RM)")
        except ValueError as e:
            flash(str(e), "ralat")
            return render_template("profil.html", profil=profil)

        if profil is None:
            profil = ProfilPelanggan(idPengguna=current_user.idPengguna)
            db.session.add(profil)
        profil.ketinggian, profil.berat, profil.bajet = ketinggian, berat, bajet
        profil.persetujuan = True
        db.session.commit()
        flash("Profil berjaya disimpan.", "berjaya")
        return redirect(url_for("profil.urus_profil"))

    return render_template("profil.html", profil=profil)


@profil_bp.route("/profil/palet", methods=["GET", "POST"])
@login_required
def pilih_palet():
    if current_user.peranan != "Pelanggan":
        flash("Halaman ini untuk pelanggan sahaja.", "ralat")
        return redirect(url_for("main.index"))

    profil = current_user.profil
    if profil is None:
        flash("Sila simpan profil anda dahulu sebelum memilih palet warna.", "ralat")
        return redirect(url_for("profil.urus_profil"))

    if request.method == "POST":
        if request.form.get("tindakan") == "buang":  # 3b
            profil.paletMusim = None
            db.session.commit()
            flash("Pilihan palet dibuang daripada profil.", "berjaya")
            return redirect(url_for("profil.urus_profil"))

        pilihan = request.form.get("musim")
        if pilihan not in MUSIM:
            flash("Sila pilih satu palet.", "ralat")
        elif not request.form.get("setuju"):  # 5a
            flash("Persetujuan diperlukan. Pilihan palet tidak disimpan.", "ralat")
        else:
            profil.paletMusim = pilihan
            db.session.commit()
            flash("Palet disimpan.", "berjaya")
            return redirect(url_for("profil.urus_profil"))

    return render_template(
        "palet.html",
        palet=PALET_VISUAL,
        musim_list=MUSIM,
        huraian=HURAIAN,
        terpilih=profil.paletMusim,
    )
