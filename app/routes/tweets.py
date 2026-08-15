from flask import Blueprint, request, jsonify
from sqlalchemy import select, func
from app.models import Tweet, User, Media, likes, retweets, follows, db
from app.serializers import tweet_to_dict
import os
from datetime import datetime, timezone

tweets_bp = Blueprint("tweets", __name__)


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


@tweets_bp.route("/api/tweets", methods=["GET"])
def list_tweets():
    user = get_current_user()
    if user is None:
        return jsonify({
            "result": False,
            "error_type": "auth_error",
            "error_message": "api-key header is missing or invalid",
        }), 401

    limit = request.args.get("limit", 20, type=int)
    offset = request.args.get("offset", 0, type=int)
    limit = min(max(limit, 1), 100)

    stmt = (
        select(Tweet)
        .join(Tweet.author)
        .join(follows, follows.c.followee_id == Tweet.author_id)
        .where(follows.c.follower_id == user.id)
        .order_by(
            (
                db.session.query(func.count(likes.c.user_id))
                .filter(likes.c.tweet_id == Tweet.id)
                .correlate(Tweet)
                .scalar_subquery()
                +
                db.session.query(func.count(retweets.c.user_id))
                .filter(retweets.c.tweet_id == Tweet.id)
                .correlate(Tweet)
                .scalar_subquery()
            ).desc(),
            Tweet.created_at.desc(),
        )
        .offset(offset)
        .limit(limit)
    )

    tweets = db.session.execute(stmt).scalars().all()

    return jsonify({
        "result": True,
        "tweets": [tweet_to_dict(t) for t in tweets],
    }), 200


@tweets_bp.route("/api/tweets", methods=["POST"])
def create_tweet():
    user = get_current_user()
    if user is None:
        return jsonify({
            "result": False,
            "error_type": "auth_error",
            "error_message": "api-key header is missing or invalid",
        }), 401

    payload = request.get_json(silent=True) or {}
    tweet_data = payload.get("tweet_data")
    media_ids = payload.get("tweet_media_ids", [])

    if not tweet_data or not isinstance(tweet_data, str):
        return jsonify({
            "result": False,
            "error_type": "validation_error",
            "error_message": "tweet_data is required and must be a string",
        }), 400

    if not isinstance(media_ids, list):
        return jsonify({
            "result": False,
            "error_type": "validation_error",
            "error_message": "tweet_media_ids must be a list of integers",
        }), 400

    tweet = Tweet(content=tweet_data, author_id=user.id)
    db.session.add(tweet)
    db.session.flush()

    if media_ids:
        media_objects = Media.query.filter(Media.id.in_(media_ids)).all()
        for media in media_objects:
            tweet.media.append(media)

    db.session.commit()

    return jsonify({"result": True, "tweet_id": tweet.id}), 201


@tweets_bp.route("/api/tweets/<int:tweet_id>", methods=["GET"])
def get_tweet(tweet_id: int):
    tweet = Tweet.query.get(tweet_id)
    if tweet is None:
        return jsonify({
            "result": False,
            "error_type": "not_found",
            "error_message": "Tweet not found",
        }), 404

    return jsonify({
        "result": True,
        "tweet": tweet_to_dict(tweet),
    }), 200


@tweets_bp.route("/api/tweets/<int:tweet_id>", methods=["PATCH"])
def update_tweet(tweet_id: int):
    """Редактирование твита"""
    user = get_current_user()
    if user is None:
        return jsonify({
            "result": False,
            "error_type": "auth_error",
            "error_message": "api-key header is missing or invalid",
        }), 401

    tweet = Tweet.query.get(tweet_id)
    if tweet is None:
        return jsonify({
            "result": False,
            "error_type": "not_found",
            "error_message": "Tweet not found",
        }), 404

    if tweet.author_id != user.id:
        return jsonify({
            "result": False,
            "error_type": "permission_error",
            "error_message": "You can only edit your own tweets",
        }), 403

    payload = request.get_json(silent=True) or {}
    tweet_data = payload.get("tweet_data")

    if tweet_data is not None and isinstance(tweet_data, str):
        tweet.content = tweet_data
        tweet.created_at = datetime.now(timezone.utc)
        db.session.commit()

    return jsonify({"result": True, "tweet_id": tweet.id}), 200


@tweets_bp.route("/api/tweets/<int:tweet_id>", methods=["DELETE"])
def delete_tweet(tweet_id: int):
    user = get_current_user()
    if user is None:
        return jsonify({
            "result": False,
            "error_type": "auth_error",
            "error_message": "api-key header is missing or invalid",
        }), 401

    tweet = Tweet.query.get(tweet_id)
    if tweet is None:
        return jsonify({
            "result": False,
            "error_type": "not_found",
            "error_message": "Tweet not found",
        }), 404

    if tweet.author_id != user.id:
        return jsonify({
            "result": False,
            "error_type": "permission_error",
            "error_message": "You can only delete your own tweets",
        }), 403

    db.session.delete(tweet)
    db.session.commit()

    return jsonify({"result": True}), 200


@tweets_bp.route("/api/tweets/<int:tweet_id>/likes", methods=["POST"])
def like_tweet(tweet_id: int):
    user = get_current_user()
    if user is None:
        return jsonify({
            "result": False,
            "error_type": "auth_error",
            "error_message": "api-key header is missing or invalid",
        }), 401

    tweet = Tweet.query.get(tweet_id)
    if tweet is None:
        return jsonify({
            "result": False,
            "error_type": "not_found",
            "error_message": "Tweet not found",
        }), 404

    stmt = select(likes.c.user_id).where(
        (likes.c.user_id == user.id) & (likes.c.tweet_id == tweet.id)
    )
    result = db.session.execute(stmt).scalar()
    already_liked = result is not None

    if not already_liked:
        rel = likes.insert().values(user_id=user.id, tweet_id=tweet.id)
        db.session.execute(rel)
        db.session.commit()

    return jsonify({"result": True}), 200


@tweets_bp.route("/api/tweets/<int:tweet_id>/likes", methods=["DELETE"])
def unlike_tweet(tweet_id: int):
    user = get_current_user()
    if user is None:
        return jsonify({
            "result": False,
            "error_type": "auth_error",
            "error_message": "api-key header is missing or invalid",
        }), 401

    tweet = Tweet.query.get(tweet_id)
    if tweet is None:
        return jsonify({
            "result": False,
            "error_type": "not_found",
            "error_message": "Tweet not found",
        }), 404

    rel = likes.delete().where(
        (likes.c.user_id == user.id) & (likes.c.tweet_id == tweet.id)
    )
    db.session.execute(rel)
    db.session.commit()

    return jsonify({"result": True}), 200


@tweets_bp.route("/api/tweets/<int:tweet_id>/retweet", methods=["POST"])
def retweet_tweet(tweet_id: int):
    user = get_current_user()
    if user is None:
        return jsonify({
            "result": False,
            "error_type": "auth_error",
            "error_message": "api-key header is missing or invalid",
        }), 401

    tweet = Tweet.query.get(tweet_id)
    if tweet is None:
        return jsonify({
            "result": False,
            "error_type": "not_found",
            "error_message": "Tweet not found",
        }), 404

    stmt = select(retweets.c.user_id).where(
        (retweets.c.user_id == user.id) & (retweets.c.tweet_id == tweet.id)
    )
    result = db.session.execute(stmt).scalar()
    already_retweeted = result is not None

    if not already_retweeted:
        rel = retweets.insert().values(user_id=user.id, tweet_id=tweet.id)
        db.session.execute(rel)
        db.session.commit()

    return jsonify({"result": True}), 200


@tweets_bp.route("/api/tweets/<int:tweet_id>/retweet", methods=["DELETE"])
def unretweet_tweet(tweet_id: int):
    user = get_current_user()
    if user is None:
        return jsonify({
            "result": False,
            "error_type": "auth_error",
            "error_message": "api-key header is missing or invalid",
        }), 401

    tweet = Tweet.query.get(tweet_id)
    if tweet is None:
        return jsonify({
            "result": False,
            "error_type": "not_found",
            "error_message": "Tweet not found",
        }), 404

    rel = retweets.delete().where(
        (retweets.c.user_id == user.id) & (retweets.c.tweet_id == tweet.id)
    )
    db.session.execute(rel)
    db.session.commit()

    return jsonify({"result": True}), 200


@tweets_bp.route("/api/trends", methods=["GET"])
def get_trends():
    """Заглушка для трендов"""
    trends = [
        {
            "name": "#GoLang",
            "tweetsCount": 155000,
            "hashtag": "#GoLang",
            "tweet_count": 155000,
        },
        {
            "name": "#Python",
            "tweetsCount": 121000,
            "hashtag": "#Python",
            "tweet_count": 121000,
        },
        {
            "name": "#DevConf2022",
            "tweetsCount": 90000,
            "hashtag": "#DevConf2022",
            "tweet_count": 90000,
        },
    ]

    return jsonify({
        "result": True,
        "trends": trends,
    }), 200


@tweets_bp.route("/api/medias", methods=["POST"])
def upload_media():
    user = get_current_user()
    if user is None:
        return jsonify({
            "result": False,
            "error_type": "auth_error",
            "error_message": "api-key header is missing or invalid",
        }), 401

    if 'file' not in request.files:
        return jsonify({
            "result": False,
            "error_type": "validation_error",
            "error_message": "No file part in the request",
        }), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({
            "result": False,
            "error_type": "validation_error",
            "error_message": "No selected file",
        }), 400

    from datetime import datetime
    import uuid

    original_filename = file.filename or "unnamed"
    ext = os.path.splitext(original_filename)[1].lower()
    unique_filename = f"{uuid.uuid4().hex}{ext}"

    media_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "media")
    os.makedirs(media_dir, exist_ok=True)

    file_path = os.path.join(media_dir, unique_filename)
    file.save(file_path)

    media_type = "image" if ext in [".jpg", ".jpeg", ".png", ".gif", ".webp"] else "file"

    media = Media(
        file_path=unique_filename,
        media_type=media_type,
        created_at=datetime.utcnow(),
    )
    db.session.add(media)
    db.session.commit()

    return jsonify({
        "result": True,
        "media_id": media.id
    }), 201
