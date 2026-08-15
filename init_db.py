from app.app import create_app, db
from app.models import User, Tweet, Media

app = create_app()
with app.app_context():
    # Создаём все таблицы
    db.create_all()

    # Первый пользователь: test-key
    u1 = User.query.filter_by(api_key="test-key").first()
    if not u1:
        u1 = User(api_key="test-key", name="Cool Dev")
        db.session.add(u1)
        db.session.commit()
        print("Created user 1, id:", u1.id)
    else:
        print("User 1 exists, id:", u1.id)

    # Второй пользователь: test-key-2
    u2 = User.query.filter_by(api_key="test-key-2").first()
    if not u2:
        u2 = User(api_key="test-key-2", name="User 2")
        db.session.add(u2)
        db.session.commit()
        print("Created user 2, id:", u2.id)
    else:
        print("User 2 exists, id:", u2.id)