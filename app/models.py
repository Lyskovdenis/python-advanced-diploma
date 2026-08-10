from datetime import datetime
from app.app import db

# many-to-many таблицы
tweet_media = db.Table(
    "tweet_media",
    db.Column("tweet_id", db.Integer, db.ForeignKey("tweets.id"), primary_key=True),
    db.Column("media_id", db.Integer, db.ForeignKey("medias.id"), primary_key=True),
)

follows = db.Table(
    "follows",
    db.Column("follower_id", db.Integer, db.ForeignKey("users.id"), primary_key=True),
    db.Column("followee_id", db.Integer, db.ForeignKey("users.id"), primary_key=True),
)

likes = db.Table(
    "likes",
    db.Column("user_id", db.Integer, db.ForeignKey("users.id"), primary_key=True),
    db.Column("tweet_id", db.Integer, db.ForeignKey("tweets.id"), primary_key=True),
)

retweets = db.Table(
    "retweets",
    db.Column("user_id", db.Integer, db.ForeignKey("users.id"), primary_key=True),
    db.Column("tweet_id", db.Integer, db.ForeignKey("tweets.id"), primary_key=True),
)

bookmarks = db.Table(
    "bookmarks",
    db.Column("user_id", db.Integer, db.ForeignKey("users.id"), primary_key=True),
    db.Column("tweet_id", db.Integer, db.ForeignKey("tweets.id"), primary_key=True),
)


class User(db.Model):  # type: ignore[name-defined]
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    api_key = db.Column(db.String(255), nullable=False, unique=True, index=True)
    name = db.Column(db.String(255), nullable=False)

    following = db.relationship(
        "User",
        secondary=follows,
        primaryjoin=(follows.c.follower_id == id),
        secondaryjoin=(follows.c.followee_id == id),
        backref=db.backref("followers", lazy="dynamic"),
        lazy="dynamic",
    )

    liked_tweets = db.relationship(
        "Tweet",
        secondary=likes,
        backref=db.backref("liked_by", lazy="dynamic"),
        lazy="dynamic",
    )

    retweeted_tweets = db.relationship(
        "Tweet",
        secondary=retweets,
        backref=db.backref("retweeted_by", lazy="dynamic"),
        lazy="dynamic",
    )

    bookmarked_tweets = db.relationship(
        "Tweet",
        secondary=bookmarks,
        backref=db.backref("bookmarked_by", lazy="dynamic"),
        lazy="dynamic",
    )

    def __repr__(self):
        return f"<User {self.id} {self.name!r}>"


class Media(db.Model):  # type: ignore[name-defined]
    __tablename__ = "medias"

    id = db.Column(db.Integer, primary_key=True)
    file_path = db.Column(db.String(256), nullable=False)
    media_type = db.Column(db.String(32), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Media {self.id} {self.media_type}>"


class Tweet(db.Model):  # type: ignore[name-defined]
    __tablename__ = "tweets"

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(1024), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    in_reply_to_id = db.Column(db.Integer, db.ForeignKey("tweets.id"), nullable=True)
    in_reply_to = db.relationship(
        "Tweet",
        remote_side=[id],
        backref=db.backref("replies", lazy="dynamic"),
        foreign_keys=[in_reply_to_id],
    )

    quoted_tweet_id = db.Column(db.Integer, db.ForeignKey("tweets.id"), nullable=True)
    quoted_tweet = db.relationship(
        "Tweet",
        remote_side=[id],
        backref=db.backref("quoted_by", lazy="dynamic"),
        foreign_keys=[quoted_tweet_id],
    )

    author = db.relationship(
        "User",
        backref=db.backref("tweets", lazy="dynamic"),
    )

    media = db.relationship(
        "Media",
        secondary=tweet_media,
        backref=db.backref("tweets", lazy="dynamic"),
    )

    def __repr__(self):
        return f"<Tweet {self.id}>"


class Comment(db.Model):  # type: ignore[name-defined]
    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(1024), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    tweet_id = db.Column(db.Integer, db.ForeignKey("tweets.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    author = db.relationship(
        "User",
        backref=db.backref("comments", lazy="dynamic"),
    )

    tweet = db.relationship(
        "Tweet",
        backref=db.backref("comments", lazy="dynamic"),
    )

    def __repr__(self):
        return f"<Comment {self.id}>"


class Notification(db.Model):  # type: ignore[name-defined]
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    type = db.Column(db.String(32), nullable=False)
    actor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    tweet_id = db.Column(db.Integer, db.ForeignKey("tweets.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False)

    user = db.relationship(
        "User",
        foreign_keys=[user_id],
        backref=db.backref("notifications", lazy="dynamic"),
    )

    actor = db.relationship(
        "User",
        foreign_keys=[actor_id],
    )

    tweet = db.relationship("Tweet")

    def __repr__(self):
        return f"<Notification {self.id} {self.type}>"
