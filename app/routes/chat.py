from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from flask_socketio import emit, join_room, leave_room
from app import db, socketio
from app.models.message import Chat, Message, ChatParticipant
from datetime import datetime

chat_bp = Blueprint('chat', __name__)


@chat_bp.route('/')
@login_required
def list():
    participations = ChatParticipant.query.filter_by(user_id=current_user.id).all()
    chats = [p.chat for p in participations]
    return render_template('chat/list.html', chats=chats)


@chat_bp.route('/<int:id>')
@login_required
def room(id):
    chat = Chat.query.get_or_404(id)

    # Проверяем доступ
    participant = ChatParticipant.query.filter_by(
        chat_id=id, user_id=current_user.id
    ).first()

    if not participant:
        return "Доступ запрещён", 403

    messages = Message.query.filter_by(chat_id=id) \
        .order_by(Message.created_at).all()

    return render_template('chat/room.html', chat=chat, messages=messages)


@chat_bp.route('/api/<int:id>/messages')
@login_required
def get_messages(id):
    messages = Message.query.filter_by(chat_id=id) \
        .order_by(Message.created_at).all()
    return jsonify([m.to_dict() for m in messages])


# WebSocket события
@socketio.on('join')
def on_join(data):
    room = data['room']
    join_room(room)
    emit('status', {'msg': f'{current_user.username} присоединился'}, room=room)


@socketio.on('leave')
def on_leave(data):
    room = data['room']
    leave_room(room)
    emit('status', {'msg': f'{current_user.username} покинул чат'}, room=room)


@socketio.on('message')
def handle_message(data):
    room = data['room']
    content = data['message']

    message = Message(
        chat_id=int(room),
        sender_id=current_user.id,
        content=content
    )
    db.session.add(message)
    db.session.commit()

    emit('message', message.to_dict(), room=room)


@socketio.on('connect')
def on_connect():
    if current_user.is_authenticated:
        current_user.is_online = True
        current_user.last_seen = datetime.utcnow()
        db.session.commit()


@socketio.on('disconnect')
def on_disconnect():
    if current_user.is_authenticated:
        current_user.is_online = False
        current_user.last_seen = datetime.utcnow()
        db.session.commit()