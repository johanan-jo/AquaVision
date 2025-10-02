from models import db, User
from app import create_app

app = create_app()

with app.app_context():
    users = User.query.all()
    print(f'Found {len(users)} users:')
    for u in users:
        print(f'Username: {u.username}, Email: {u.email}, Role: {u.role}')