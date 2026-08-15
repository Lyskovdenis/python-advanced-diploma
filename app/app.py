import os
from flask import Flask, render_template, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flasgger import Swagger

db = SQLAlchemy()


def create_app() -> Flask:
    app = Flask(
        __name__,
        static_folder="../static",
        template_folder="../templates",
    )

    # Swagger
    app.config["SWAGGER"] = {
        "title": "Twitter Clone API",
        "uiversion": 3,
        "openapi": "3.0.0",
    }
    Swagger(app)

    # UI
    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/favicon.ico")
    def favicon():
        return send_from_directory(app.static_folder, "favicon.ico")

    @app.route("/css/<path:filename>")
    def css(filename: str):
        return send_from_directory(app.static_folder, f"css/{filename}")

    @app.route("/js/<path:filename>")
    def js(filename: str):
        return send_from_directory(app.static_folder, f"js/{filename}")

    # Медиа
    @app.route("/media/<path:filename>")
    def media(filename: str):
        media_dir = os.path.join(os.path.dirname(__file__), "media")
        return send_from_directory(media_dir, filename)

    # БД
    db_uri = os.getenv(
        "SQLALCHEMY_DATABASE_URI",
        "postgresql://postgres:postgres@db:5432/twitter_clone",
    )
    app.config["SQLALCHEMY_DATABASE_URI"] = db_uri
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

    db.init_app(app)

    # Регистрируем blueprint'ы
    from app.routes import tweets_bp, users_bp, media_bp  # noqa: E402
    app.register_blueprint(tweets_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(media_bp)

    # Catch-all для Vue Router (SPA) — должен быть ПОСЛЕ всех статических роутов
    @app.route("/<path:path>")
    def catch_all(path: str):
        return render_template("index.html")

    return app
