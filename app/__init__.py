import os
from flask import Flask, render_template

from app.config import Config
from app.extensions import db, login_manager
from app.utils.seed import seed_admin


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)

    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    with app.app_context():
        from app.models import User, StudentProfile, CompanyProfile, Drive, Application  # noqa: F401
        db.create_all()
        seed_admin()

    from app.auth import auth_bp
    from app.admin import admin_bp
    from app.company import company_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(company_bp)

    @app.route("/")
    def home():
        return render_template("base.html")

    @app.route("/student/dashboard")
    def student_dashboard_placeholder():
        return "Student dashboard placeholder"

    @app.errorhandler(403)
    def forbidden(_error):
        return "403 Forbidden", 403

    @app.errorhandler(404)
    def not_found(_error):
        return "404 Not Found", 404

    return app