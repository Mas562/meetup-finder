from app import db
from datetime import datetime


class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    icon = db.Column(db.String(10))
    color = db.Column(db.String(7))

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'icon': self.icon,
            'color': self.color
        }


class Event(db.Model):
    __tablename__ = 'events'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    image = db.Column(db.String(256))

    # Место
    location_name = db.Column(db.String(200))
    address = db.Column(db.String(300))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)

    # Время
    date_start = db.Column(db.DateTime, nullable=False)
    date_end = db.Column(db.DateTime)

    # Настройки
    max_participants = db.Column(db.Integer, default=10)
    is_private = db.Column(db.Boolean, default=False)
    min_age = db.Column(db.Integer)
    max_age = db.Column(db.Integer)

    # Связи
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    creator_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    category = db.relationship('Category', backref='events')
    participants = db.relationship('EventParticipant', backref='event',
                                   cascade='all, delete-orphan')

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def participants_count(self):
        return EventParticipant.query.filter_by(
            event_id=self.id, status='accepted'
        ).count()

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'image': self.image,
            'location_name': self.location_name,
            'address': self.address,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'date_start': self.date_start.isoformat() if self.date_start else None,
            'date_end': self.date_end.isoformat() if self.date_end else None,
            'max_participants': self.max_participants,
            'participants_count': self.participants_count,
            'category': self.category.to_dict() if self.category else None,
            'creator': self.creator.to_dict() if self.creator else None,
            'is_private': self.is_private
        }


class EventParticipant(db.Model):
    __tablename__ = 'event_participants'

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, accepted, rejected
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='participations')