from flask import Blueprint, jsonify, request
from sqlalchemy import select
from app.models import User, db, follows
from app.serializers import user_profile_to_dict

users_bp = Blueprint('users', __name__, url_prefix='/api/users')


def get_current_user() -> User | None:
    api_key = (
        request.headers.get('api-key')
        or request.headers.get('Api-Key')
        or request.headers.get('X-Api-Key')
        or request.headers.get('Authorization')
    )
    if not api_key:
        return None
    return User.query.filter_by(api_key=api_key).first()


@users_bp.route('/me', methods=['GET'])
def get_current_user_route():
    """
    GET /api/users/me
    """
    user = get_current_user()
    if not user:
        return jsonify({
            "result": False,
            "error_type": "not_found",
            "error_message": "No users in database"
        }), 404

    return jsonify({
        "result": True,
        "user": user_profile_to_dict(user)
    }), 200


@users_bp.route('/me', methods=['POST'])
def post_current_user_route():
    """
    POST /api/users/me — дублирует GET (для фронтенда)
    """
    return get_current_user_route()


@users_bp.route('/me', methods=['PUT'])
def put_current_user_route():
    """
    PUT /api/users/me — сохранить профиль
    """
    user = get_current_user()
    if not user:
        return jsonify({
            "result": False,
            "error_type": "auth_error",
            "error_message": "api-key header is missing or invalid"
        }), 401

    data = request.get_json() or {}
    name = (
        data.get("name")
        or data.get("username")
        or data.get("profile", {}).get("name")
    )

    if name:
        user.name = name

    db.session.commit()

    return jsonify({
        "result": True,
        "user": user_profile_to_dict(user)
    }), 200


@users_bp.route('/<int:user_id>', methods=['GET'])
def get_user(user_id: int):
    """
    GET /api/users/<id>
    """
    user = User.query.get(user_id)
    if not user:
        return jsonify({
            "result": False,
            "error_type": "not_found",
            "error_message": "User not found"
        }), 404

    return jsonify({
        "result": True,
        "user": user_profile_to_dict(user)
    }), 200


@users_bp.route('/<int:user_id>/follow', methods=['POST'])
def follow_user(user_id: int):
    """
    POST /api/users/<id>/follow
    Подписаться на пользователя.
    """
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

    # Проверка, не подписан ли уже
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


@users_bp.route('/<int:user_id>/follow', methods=['DELETE'])
def unfollow_user(user_id: int):
    """
    DELETE /api/users/<id>/follow
    Отписаться от пользователя.
    """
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


@users_bp.route('/', methods=['GET'])
def get_users():
    """
    Вспомогательный эндпоинт: список всех пользователей.
    """
    users = User.query.all()
    return jsonify([
        {
            "id": u.id,
            "name": u.name,
        }
        for u in users
    ]), 200


@users_bp.route('/', methods=['POST'])
def create_user():
    """
    Вспомогательный эндпоинт для создания пользователей.
    """
    data = request.get_json()
    name = data.get('name')
    api_key = data.get('api_key')

    if not name or not api_key:
        return jsonify({
            "result": False,
            "error_type": "validation_error",
            "error_message": "name and api_key are required"
        }), 400

    user = User(name=name, api_key=api_key)
    db.session.add(user)
    db.session.commit()

    return jsonify({
        "result": True,
        "user": user_profile_to_dict(user)
    }), 201


@users_bp.route('/<int:user_id>', methods=['PUT'])
def update_user(user_id: int):
    """
    Вспомогательный эндпоинт для обновления пользователя.
    """
    user = User.query.get(user_id)
    if not user:
        return jsonify({
            "result": False,
            "error_type": "not_found",
            "error_message": "User not found"
        }), 404

    data = request.get_json() or {}
    if 'name' in data:
        user.name = data['name']
    if 'api_key' in data:
        user.api_key = data['api_key']

    db.session.commit()

    return jsonify({
        "result": True,
        "user": user_profile_to_dict(user)
    }), 200


@users_bp.route('/<int:user_id>', methods=['DELETE'])
def delete_user(user_id: int):
    """
    Вспомогательный эндпоинт для удаления пользователя.
    """
    user = User.query.get(user_id)
    if not user:
        return jsonify({
            "result": False,
            "error_type": "not_found",
            "error_message": "User not found"
        }), 404

    db.session.delete(user)
    db.session.commit()

    return jsonify({
        "result": True
    }), 200
