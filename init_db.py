from app.app import create_app, db
from app.models import User, Tweet, Media  # при необходимости добавь остальные

app = create_app()
with app.app_context():
    db.create_all()
    u = User.query.filter_by(api_key="test-key").first()
    if not u:
        u = User(api_key="test-key", name="Cool Dev")
        db.session.add(u)
        db.session.commit()
        print("Created user id:", u.id)
    else:
        print("User exists, id:", u.id)