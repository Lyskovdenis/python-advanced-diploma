from app.models import Tweet, User


def tweet_to_dict(tweet: Tweet) -> dict:
    attachments = [f"/media/{m.file_path}" for m in tweet.media]  # type: ignore[attr-defined]
    likes_list = [
        {"user_id": u.id, "name": u.name}
        for u in tweet.liked_by.limit(100).all()  # type: ignore[attr-defined]
    ]
    return {
        "id": tweet.id,
        "content": tweet.content,
        "attachments": attachments,
        "author": {
            "id": tweet.author.id,
            "name": tweet.author.name,
        },
        "likes": likes_list,
    }


def user_profile_to_dict(user: User) -> dict:
    followers = [
        {"id": f.id, "name": f.name}
        for f in user.followers.limit(100).all()  # type: ignore[attr-defined]
    ]
    following = [
        {"id": f.id, "name": f.name}
        for f in user.following.limit(100).all()  # type: ignore[attr-defined]
    ]
    return {
        "id": user.id,
        "name": user.name,
        "followers": followers,
        "following": following,
    }
