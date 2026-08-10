import os
import pytest

# Переопределяем URI до создания приложения
os.environ["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"

from app.app import create_app, db  # noqa: E402
from app.models import User, follows  # noqa: E402, F401


@pytest.fixture
def app():
    app = create_app()
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False

    with app.app_context():
        db.create_all()

        # Создаём тестовых пользователей
        user1 = User(id=1, api_key="test-key-1", name="User One")
        user2 = User(id=2, api_key="test-key-2", name="User Two")
        db.session.add_all([user1, user2])

        # user1 подписан на user2 (с проверкой, чтобы не дублировать)
        from sqlalchemy import select  # noqa: E402
        stmt = select(follows.c.follower_id).where(
            (follows.c.follower_id == 1) & (follows.c.followee_id == 2)
        )
        exists = db.session.execute(stmt).scalar() is not None

        if not exists:
            rel = follows.insert().values(follower_id=1, followee_id=2)
            db.session.execute(rel)

        db.session.commit()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()
