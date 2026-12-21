from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models import Pengguna
import re

auth_bp = Blueprint("auth", __name__)


def semak_kata_laluan(kata):
    """Pulangkan senarai syarat yang belum dipenuhi (kosong = sah)."""
    kurang = []
    if len(kata) < 8:
        kurang.append("minimum 8 aksara")
    if not re.search(r"[A-Z]", kata):
        kurang.append("satu huruf besar")
    if not re.search(r"[a-z]", kata):
        kurang.append("satu huruf kecil")
    if not re.search(r"[0-9]", kata):
        kurang.append("satu nombor")
    if not re.search(r"[^A-Za-z0-9]", kata):
        kurang.append("satu simbol (contoh: ! @ # $ %)")
    return kurang


@auth_bp.route("/daftar", methods=["GET", "POST"])
def daftar():
    adalah_admin = current_user.is_authenticated and current_user.peranan == "Pentadbir"

    if request.method == "POST":
        nama = request.form.get("nama", "").strip()
        emel = request.form.get("emel", "").strip().lower()
        kata = request.form.get("kata_laluan", "")
        setuju = request.form.get("setuju")
        peranan = request.form.get("peranan", "Pelanggan")

        # 5b: input tidak lengkap atau persetujuan tidak diberi
        if not nama or "@" not in emel or not setuju:
            flash("Sila isi semua medan dan setuju dengan notis privasi.", "ralat")
            return render_template("daftar.html", adalah_admin=adalah_admin)

        # Kata laluan kuat
        kurang = semak_kata_laluan(kata)
        if kurang:
            flash("Kata laluan mesti mengandungi: " + ", ".join(kurang) + ".", "ralat")
            return render_template("daftar.html", adalah_admin=adalah_admin)

        # 5a: e-mel telah digunakan
        if Pengguna.query.filter_by(emel=emel).first():
            flash("E-mel ini telah digunakan.", "ralat")
            return render_template("daftar.html", adalah_admin=adalah_admin)

        # 5c: hanya pentadbir boleh pilih peranan; selain itu kekal Pelanggan
        if not adalah_admin or peranan not in ("Pelanggan", "Pentadbir"):
            peranan = "Pelanggan"

        db.session.add(
            Pengguna(
                nama=nama,
                emel=emel,
                kataLaluan=generate_password_hash(kata),
                peranan=peranan,
            )
        )
        db.session.commit()
        flash("Akaun berjaya didaftarkan.", "berjaya")
        return redirect(
            url_for("main.index") if adalah_admin else url_for("auth.log_masuk")
        )

    return render_template("daftar.html", adalah_admin=adalah_admin)


@auth_bp.route("/log-masuk", methods=["GET", "POST"])
def log_masuk():
    if request.method == "POST":
        emel = request.form.get("emel", "").strip().lower()
        kata = request.form.get("kata_laluan", "")
        pengguna = Pengguna.query.filter_by(emel=emel).first()

        # 4a: e-mel atau kata laluan salah
        if not pengguna or not check_password_hash(pengguna.kataLaluan, kata):
            flash("E-mel atau kata laluan salah.", "ralat")
            return render_template("log_masuk.html")

        # 4b: akaun dinyahaktifkan
        if pengguna.status != "aktif":
            flash(
                "Akaun ini telah dinyahaktifkan. Sila hubungi kakitangan kedai.",
                "ralat",
            )
            return render_template("log_masuk.html")

        login_user(pengguna)
        return redirect(url_for("main.index"))

    return render_template("log_masuk.html")


@auth_bp.route("/log-keluar", methods=["POST"])
@login_required
def log_keluar():
    logout_user()
    flash("Anda telah log keluar.", "berjaya")
    return redirect(url_for("auth.log_masuk"))
