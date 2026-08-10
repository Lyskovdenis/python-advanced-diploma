import os
import uuid
from flask import Blueprint, request, jsonify, send_from_directory
from app.models import Media, User
from app.app import db

media_bp = Blueprint("media", __name__)


def get_current_user() -> User | None:
    api_key = request.headers.get("api-key")
    if not api_key:
        return None
    return User.query.filter_by(api_key=api_key).first()


@media_bp.route("/api/medias", methods=["POST"])
def upload_media():
    user = get_current_user()
    if user is None:
        return jsonify({
            "result": False,
            "error_type": "auth_error",
            "error_message": "api-key header is missing or invalid",
        }), 401

    if "file" not in request.files:
        return jsonify({
            "result": False,
            "error_type": "validation_error",
            "error_message": "No file provided",
        }), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({
            "result": False,
            "error_type": "validation_error",
            "error_message": "Empty filename",
        }), 400

    allowed_extensions = {"png", "jpg", "jpeg", "gif", "webp"}
    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in allowed_extensions:
        return jsonify({
            "result": False,
            "error_type": "validation_error",
            "error_message": "File type not allowed",
        }), 400

    media_dir = os.path.join("static", "media")
    os.makedirs(media_dir, exist_ok=True)

    unique_name = f"{uuid.uuid4().hex}.{ext}"
    file_path = os.path.join(media_dir, unique_name)
    file.save(file_path)

    media = Media(
        file_path=unique_name,
        media_type=f"image/{ext}",
    )
    db.session.add(media)
    db.session.commit()

    return jsonify({"result": True, "media_id": media.id}), 201


@media_bp.route("/media/<path:filename>")
def serve_media(filename: str):
    return send_from_directory("static/media", filename)
