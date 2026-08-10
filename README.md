# Twitter Clone — Backend

Бэкенд корпоративного сервиса микроблогов (аналог Twitter) для итогового проекта курса «Python Advanced».

## Функциональность

- Создание и удаление твитов.
- Лайки и ретвиты.
- Подписки на пользователей (follow/unfollow).
- Лента твитов от пользователей, на которых подписан текущий пользователь.
- Загрузка и прикрепление изображений к твитам.
- Профили пользователей.

## Требования

- Docker и Docker Compose.
- Python 3.12 (внутри контейнера).

## Быстрый старт

1. Склонируйте репозиторий и перейдите в папку проекта:

   ```bash
   cd python_advanced_diploma
   ```

2. Запустите приложение:

   ```bash
   docker-compose up -d
   ```

   Это создаст и запустит два сервиса:
   - `web` — Flask‑приложение (доступно по `http://localhost:8000`);
   - `db` — PostgreSQL (порт `5432`).

3. Инициализируйте базу данных (создание таблиц и тестового пользователя):

   ```bash
   docker-compose exec web python init_db.py
   ```

4. Откройте в браузере:

   - UI: `http://localhost:8000/`
   - Swagger‑документация API: `http://localhost:8000/apidocs`

## API

Все endpoint’ы требуют заголовок `api-key` с ключом пользователя. Примеры запросов:

### Загрузка медиа

```http
POST /api/medias
Headers:
  api-key: test-key
Content-Type: multipart/form-data

Body:
  file: <image.jpg>
```

Ответ:

```json
{
  "result": true,
  "media_id": 1
}
```

### Создание твита

```http
POST /api/tweets
Headers:
  api-key: test-key
  Content-Type: application/json

Body:
{
  "tweet_data": "Текст твита",
  "tweet_media_ids":[1][2]
}
```

Ответ:

```json
{
  "result": true,
  "tweet_id": 3
}
```

### Лента твитов

```http
GET /api/tweets
Headers:
  api-key: test-key
```

Ответ:

```json
{
  "result": true,
  "tweets": [
    {
      "id": 4,
      "content": "Твит от User 2",
      "attachments": [],
      "author": {
        "id": 2,
        "name": "User 2"
      },
      "likes": []
    }
  ]
}
```

### Лайк / анлайк

```http
POST /api/tweets/<id>/likes
Headers:
  api-key: test-key
```

```http
DELETE /api/tweets/<id>/likes
Headers:
  api-key: test-key
```

### Подписка / отписка

```http
POST /api/users/<id>/follow
Headers:
  api-key: test-key
```

```http
DELETE /api/users/<id>/follow
Headers:
  api-key: test-key
```

### Профиль пользователя

```http
GET /api/users/me
Headers:
  api-key: test-key
```

```http
GET /api/users/<id>
Headers:
  api-key: test-key
```

Полное описание всех endpoint’ов доступно в Swagger UI: `http://localhost:8000/apidocs`.

## Структура проекта

```text
.
├── app
│   ├── app.py          # Создание Flask, регистрация blueprint'ов
│   ├── models.py       # Модели SQLAlchemy (User, Tweet, Media, …)
│   ├── serializers.py  # Функции сериализации (tweet_to_dict, user_profile_to_dict)
│   └── routes
│       ├── __init__.py
│       ├── tweets.py   # Роуты /api/tweets, /likes, /retweet
│       ├── users.py    # Роуты /api/users/me, /api/users/<id>, /follow
│       └── media.py    # Роуты /api/medias, /media/<filename>
├── static
│   ├── css
│   ├── js
│   └── media           # Загруженные изображения
├── templates
│   └── index.html      # Фронтенд‑шаблон
├── tests
│   ├── conftest.py
│   └── test_api.py
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── init_db.py          # Скрипт инициализации БД (создание таблиц и тестового пользователя)
├── mypy.ini            # Конфигурация mypy
├── wsgi.py             # Точка входа для WSGI‑серверов
└── README.md
```

## Тестирование и линтеры

Для запуска тестов и проверок внутри контейнера:

```bash
docker-compose exec web pytest --cov=app
docker-compose exec web flake8 app tests --max-line-length=120
docker-compose exec web mypy -p app
```

## Примечания

- Пользователи и их `api-key` хранятся в таблице `users` в PostgreSQL.
- Лента формируется из твитов тех пользователей, на которых подписан текущий пользователь, и сортируется по популярности (сумма лайков и ретвитов), затем по времени.
- Для демонстрации в базе уже созданы пользователи:
  - `id = 1`, `name = "Cool Dev"`, `api_key = "test-key"`
  - `id = 2`, `name = "User 2"`, `api_key = "test-key-2"`

## Развёртывание

Проект разворачивается одной командой:

```bash
docker-compose up -d
```

Данные сохраняются в volume `postgres_data` и не теряются между перезапусками.