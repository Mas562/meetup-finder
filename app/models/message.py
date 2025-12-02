from app import db
from datetime import datetime


class Chat(db.Model):
    __tablename__ = 'chats'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    is_group = db.Column(db.Boolean, default=False)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    messages = db.relationship('Message', backref='chat',
                               cascade='all, delete-orphan',
                               order_by='Message.created_at')
    participants = db.relationship('ChatParticipant', backref='chat',
                                   cascade='all, delete-orphan')
    event = db.relationship('Event', backref='chat')

    def to_dict(self):
        last_message = Message.query.filter_by(chat_id=self.id) \
            .order_by(Message.created_at.desc()).first()
        return {
            'id': self.id,
            'name': self.name,
            'is_group': self.is_group,
            'last_message': last_message.to_dict() if last_message else None,
            'participants': [p.user.to_dict() for p in self.participants]
        }


class ChatParticipant(db.Model):
    __tablename__ = 'chat_participants'

    id = db.Column(db.Integer, primary_key=True)
    chat_id = db.Column(db.Integer, db.ForeignKey('chats.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_read_at = db.Column(db.DateTime)

    user = db.relationship('User', backref='chat_participations')


class Message(db.Model):
    __tablename__ = 'messages'

    id = db.Column(db.Integer, primary_key=True)
    chat_id = db.Column(db.Integer, db.ForeignKey('chats.id'), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_read = db.Column(db.Boolean, default=False)

    sender = db.relationship('User', backref='messages')

    def to_dict(self):
        return {
            'id': self.id,
            'content': self.content,
            'sender': self.sender.to_dict(),
            'created_at': self.created_at.isoformat(),
            'is_read': self.is_read
        }