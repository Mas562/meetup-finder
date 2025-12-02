from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

user_interests = db.Table('user_interests',
                          db.Column('user_id', db.Integer, db.ForeignKey('users.id'), primary_key=True),
                          db.Column('category_id', db.Integer, db.ForeignKey('categories.id'), primary_key=True)
                          )


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    # Профиль
    full_name = db.Column(db.String(100))
    bio = db.Column(db.Text)
    avatar = db.Column(db.String(256), default='default.png')
    age = db.Column(db.Integer)
    city = db.Column(db.String(100))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)

    # Статистика
    rating = db.Column(db.Float, default=5.0)
    events_count = db.Column(db.Integer, default=0)

    # Даты
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    is_online = db.Column(db.Boolean, default=False)

    # Связи
    interests = db.relationship('Category', secondary=user_interests,
                                backref=db.backref('users', lazy='dynamic'))
    events_created = db.relationship('Event', backref='creator', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'full_name': self.full_name,
            'avatar': self.avatar,
            'bio': self.bio,
            'age': self.age,
            'city': self.city,
            'rating': self.rating,
            'interests': [i.name for i in self.interests],
            'is_online': self.is_online
        }


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))