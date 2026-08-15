from datetime import timezone

from app.models import Tweet, User


def _iso_utc(value) -> str | None:
    if value is None:
        return None

    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc).isoformat()


def user_profile_to_dict(user: User) -> dict:
    followers = [
        {
            "id": follower.id,
            "name": follower.name,
            "username": follower.name,
        }
        for follower in user.followers.limit(100).all()
    ]

    following = [
        {
            "id": followed.id,
            "name": followed.name,
            "username": followed.name,
        }
        for followed in user.following.limit(100).all()
    ]

    return {
        "id": user.id,
        "name": user.name,
        "username": user.name,

        # Формат, который использует текущий фронтенд
        "profile": {
            "name": user.name,
            "nickname": user.name,
            "pic": "/media/13f2cd66e26640a385c82011b66bf05f.png",
        },

        "followers": followers,
        "following": following,
    }


def tweet_to_dict(tweet: Tweet) -> dict:
    attachments = [
        f"/media/{media.file_path}"
        for media in tweet.media
    ]

    likes_list = [
        {
            "user_id": user.id,
            "name": user.name,
        }
        for user in tweet.liked_by.limit(100).all()
    ]

    author = {
        "id": tweet.author.id,
        "name": tweet.author.name,
        "username": tweet.author.name,
    }

    stamp = _iso_utc(tweet.created_at)

    return {
        "id": tweet.id,

        # Текущий формат бэкенда
        "content": tweet.content,

        # Форматы, которые могут использовать разные компоненты фронтенда
        "text": tweet.content,
        "tweet_data": tweet.content,

        "attachments": attachments,
        "author": author,
        "user": author,
        "likes": likes_list,
        "stamp": stamp,
    }
