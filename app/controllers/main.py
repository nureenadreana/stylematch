from flask import Blueprint, render_template
from app import db
from sqlalchemy import text

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/dbtest")
def dbtest():
    db.session.execute(text("SELECT 1"))
    return "Sambungan MySQL berjaya!"
