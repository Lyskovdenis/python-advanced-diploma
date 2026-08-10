from flask import Blueprint, request, jsonify
from sqlalchemy import select
from app.models import User, follows
from app.app import db
from app.serializers import user_profile_to_dict

users_bp = Blueprint("users", __name__)


def get_current_user() -> User | None:
    api_key = request.headers.get("api-key")
    if not api_key:
        return None
    return User.query.filter_by(api_key=api_key).first()


@users_bp.route("/api/users/me", methods=["GET"])
def get_me():
    user = get_current_user()
    if user is None:
        return jsonify({
            "result": False,
            "error_type": "auth_error",
            "error_message": "api-key header is missing or invalid",
        }), 401

    return jsonify({
        "result": "true",
        "user": user_profile_to_dict(user),
    }), 200


@users_bp.route("/api/users/<int:user_id>", methods=["GET"])
def get_user(user_id: int):
    user = User.query.get(user_id)
    if user is None:
        return jsonify({
            "result": False,
            "error_type": "not_found",
            "error_message": "User not found",
        }), 404

    return jsonify({
        "result": "true",
        "user": user_profile_to_dict(user),
    }), 200


@users_bp.route("/api/users/<int:user_id>/follow", methods=["POST"])
def follow_user(user_id: int):
    current = get_current_user()
    if current is None:
        return jsonify({
            "result": False,
            "error_type": "auth_error",
            "error_message": "api-key header is missing or invalid",
        }), 401

    target = User.query.get(user_id)
    if target is None:
        return jsonify({
            "result": False,
            "error_type": "not_found",
            "error_message": "User not found",
        }), 404

    if target.id == current.id:
        return jsonify({
            "result": False,
            "error_type": "validation_error",
            "error_message": "Cannot follow yourself",
        }), 400

    stmt = select(follows.c.follower_id).where(
        (follows.c.follower_id == current.id) & (follows.c.followee_id == target.id)
    )
    result = db.session.execute(stmt).scalar()
    already_following = result is not None

    if not already_following:
        rel = follows.insert().values(follower_id=current.id, followee_id=target.id)
        db.session.execute(rel)
        db.session.commit()

    return jsonify({"result": True}), 200


@users_bp.route("/api/users/<int:user_id>/follow", methods=["DELETE"])
def unfollow_user(user_id: int):
    current = get_current_user()
    if current is None:
        return jsonify({
            "result": False,
            "error_type": "auth_error",
            "error_message": "api-key header is missing or invalid",
        }), 401

    target = User.query.get(user_id)
    if target is None:
        return jsonify({
            "result": False,
            "error_type": "not_found",
            "error_message": "User not found",
        }), 404

    rel = follows.delete().where(
        (follows.c.follower_id == current.id) & (follows.c.followee_id == target.id)
    )
    db.session.execute(rel)
    db.session.commit()

    return jsonify({"result": True}), 200
