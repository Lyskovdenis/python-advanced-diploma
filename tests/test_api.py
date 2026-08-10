import io
from app.models import Tweet, Media


def test_create_tweet(client):
    response = client.post(
        "/api/tweets",
        headers={"api-key": "test-key-1"},
        json={"tweet_data": "Hello from test", "tweet_media_ids": []},
    )
    assert response.status_code == 201
    data = response.get_json()
    assert data["result"] is True
    assert "tweet_id" in data

    # Проверяем, что твит действительно в БД
    with client.application.app_context():
        tweet = Tweet.query.get(data["tweet_id"])
        assert tweet is not None
        assert tweet.content == "Hello from test"
        assert tweet.author_id == 1


def test_get_tweets_empty(client):
    response = client.get(
        "/api/tweets",
        headers={"api-key": "test-key-1"},
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["result"] is True
    # Пока нет твитов от user2, лента пустая
    assert data["tweets"] == []


def test_like_and_unlike(client):
    # Создаём твит от user2
    with client.application.app_context():
        tweet = Tweet(content="Test tweet", author_id=2)
        from app.app import db
        db.session.add(tweet)
        db.session.commit()
        tweet_id = tweet.id

    # Лайк от user1
    response = client.post(
        f"/api/tweets/{tweet_id}/likes",
        headers={"api-key": "test-key-1"},
    )
    assert response.status_code == 200
    assert response.get_json()["result"] is True

    # Анлайк
    response = client.delete(
        f"/api/tweets/{tweet_id}/likes",
        headers={"api-key": "test-key-1"},
    )
    assert response.status_code == 200
    assert response.get_json()["result"] is True


def test_follow_and_unfollow(client):
    # user1 уже подписан на user2 в conftest, проверим, что повторная подписка не ломает
    response = client.post(
        "/api/users/2/follow",
        headers={"api-key": "test-key-1"},
    )
    assert response.status_code == 200
    assert response.get_json()["result"] is True

    # Отписка
    response = client.delete(
        "/api/users/2/follow",
        headers={"api-key": "test-key-1"},
    )
    assert response.status_code == 200
    assert response.get_json()["result"] is True

    # Проверяем профиль user2
    response = client.get(
        "/api/users/2",
        headers={"api-key": "test-key-1"},
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["result"] == "true"
    assert "user" in data


def test_feed_with_tweets(client):
    # Создаём твит от user2
    with client.application.app_context():
        tweet = Tweet(content="Feed tweet", author_id=2)
        from app.app import db
        db.session.add(tweet)
        db.session.commit()

    response = client.get(
        "/api/tweets",
        headers={"api-key": "test-key-1"},
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["result"] is True
    tweets = data["tweets"]
    # Должен быть хотя бы один твит от user2
    assert len(tweets) >= 1
    assert tweets[0]["author"]["id"] == 2


def test_delete_tweet(client):
    # Создаём твит от user1
    with client.application.app_context():
        tweet = Tweet(content="To delete", author_id=1)
        from app.app import db
        db.session.add(tweet)
        db.session.commit()
        tweet_id = tweet.id

    # Удаляем твит
    response = client.delete(
        f"/api/tweets/{tweet_id}",
        headers={"api-key": "test-key-1"},
    )
    assert response.status_code == 200
    assert response.get_json()["result"] is True

    # Проверяем, что твит удалён
    with client.application.app_context():
        deleted = Tweet.query.get(tweet_id)
        assert deleted is None


def test_upload_media(client):
    data = {
        "file": (io.BytesIO(b"fake image data"), "test.png")
    }
    response = client.post(
        "/api/medias",
        headers={"api-key": "test-key-1"},
        content_type="multipart/form-data",
        data=data,
    )
    assert response.status_code == 201
    json_data = response.get_json()
    assert json_data["result"] is True
    assert "media_id" in json_data

    with client.application.app_context():
        media = Media.query.get(json_data["media_id"])
        assert media is not None
        assert media.media_type.startswith("image/")
