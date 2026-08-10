# app/app.py
import os
from flask import Flask, render_template, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flasgger import Swagger

db = SQLAlchemy()


def create_app() -> Flask:
    app = Flask(
        __name__,
        static_folder="static",
        template_folder="templates",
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
        return send_from_directory("static", "favicon.ico")

    @app.route("/css/<path:filename>")
    def css(filename: str):
        return send_from_directory("static/css", filename)

    @app.route("/js/<path:filename>")
    def js(filename: str):
        return send_from_directory("static/js", filename)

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

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=8000, debug=True)
