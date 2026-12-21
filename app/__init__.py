from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.log_masuk"
login_manager.login_message = "Sila log masuk dahulu."


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    login_manager.init_app(app)

    with app.app_context():
        from app import models

        db.create_all()

    from app.controllers.main import main_bp
    from app.controllers.auth import auth_bp
    from app.controllers.profil import profil_bp
    from app.controllers.katalog import katalog_bp
    from app.controllers.admin import admin_bp
    from app.controllers.kegemaran import kegemaran_bp
    from app.controllers.cadangan import cadangan_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(profil_bp)
    app.register_blueprint(katalog_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(kegemaran_bp)
    app.register_blueprint(cadangan_bp)

    return app
