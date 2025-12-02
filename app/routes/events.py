from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.event import Event, Category, EventParticipant
from app.models.message import Chat, ChatParticipant
from datetime import datetime

events_bp = Blueprint('events', __name__)


@events_bp.route('/')
def list():
    category_id = request.args.get('category')
    search = request.args.get('search', '')

    query = Event.query.filter(Event.date_start >= datetime.utcnow())

    if category_id:
        query = query.filter(Event.category_id == int(category_id))

    if search:
        query = query.filter(Event.title.ilike(f'%{search}%'))

    events = query.order_by(Event.date_start).all()
    categories = Category.query.all()

    return render_template('events/list.html',
                           events=events,
                           categories=categories,
                           selected_category=category_id)


@events_bp.route('/<int:id>')
def detail(id):
    event = Event.query.get_or_404(id)
    is_participant = False
    participation = None

    if current_user.is_authenticated:
        participation = EventParticipant.query.filter_by(
            event_id=id, user_id=current_user.id
        ).first()
        is_participant = participation and participation.status == 'accepted'

    participants = EventParticipant.query.filter_by(
        event_id=id, status='accepted'
    ).all()

    return render_template('events/detail.html',
                           event=event,
                           is_participant=is_participant,
                           participation=participation,
                           participants=participants)


@events_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    categories = Category.query.all()

    if request.method == 'POST':
        event = Event(
            title=request.form.get('title'),
            description=request.form.get('description'),
            location_name=request.form.get('location_name'),
            address=request.form.get('address'),
            latitude=float(request.form.get('latitude', 0)) or None,
            longitude=float(request.form.get('longitude', 0)) or None,
            date_start=datetime.fromisoformat(request.form.get('date_start')),
            date_end=datetime.fromisoformat(request.form.get('date_end')) if request.form.get('date_end') else None,
            max_participants=int(request.form.get('max_participants', 10)),
            category_id=int(request.form.get('category_id')),
            creator_id=current_user.id,
            is_private=bool(request.form.get('is_private'))
        )

        db.session.add(event)
        db.session.commit()

        # Создаём чат для события
        chat = Chat(
            name=event.title,
            is_group=True,
            event_id=event.id
        )
        db.session.add(chat)
        db.session.commit()

        # Создатель автоматически участник
        participant = EventParticipant(
            event_id=event.id,
            user_id=current_user.id,
            status='accepted'
        )
        db.session.add(participant)

        chat_participant = ChatParticipant(
            chat_id=chat.id,
            user_id=current_user.id
        )
        db.session.add(chat_participant)

        db.session.commit()

        flash('Событие создано!', 'success')
        return redirect(url_for('events.detail', id=event.id))

    return render_template('events/create.html', categories=categories)


@events_bp.route('/<int:id>/join', methods=['POST'])
@login_required
def join(id):
    event = Event.query.get_or_404(id)

    existing = EventParticipant.query.filter_by(
        event_id=id, user_id=current_user.id
    ).first()

    if existing:
        flash('Вы уже подали заявку', 'warning')
        return redirect(url_for('events.detail', id=id))

    if event.participants_count >= event.max_participants:
        flash('Все места заняты', 'error')
        return redirect(url_for('events.detail', id=id))

    participant = EventParticipant(
        event_id=id,
        user_id=current_user.id,
        status='pending' if event.is_private else 'accepted'
    )
    db.session.add(participant)

    # Добавляем в чат если событие открытое
    if not event.is_private:
        chat = Chat.query.filter_by(event_id=id).first()
        if chat:
            chat_participant = ChatParticipant(
                chat_id=chat.id,
                user_id=current_user.id
            )
            db.session.add(chat_participant)

    db.session.commit()

    if event.is_private:
        flash('Заявка отправлена!', 'success')
    else:
        flash('Вы присоединились!', 'success')

    return redirect(url_for('events.detail', id=id))


@events_bp.route('/<int:id>/leave', methods=['POST'])
@login_required
def leave(id):
    participant = EventParticipant.query.filter_by(
        event_id=id, user_id=current_user.id
    ).first()

    if participant:
        db.session.delete(participant)

        # Удаляем из чата
        chat = Chat.query.filter_by(event_id=id).first()
        if chat:
            chat_participant = ChatParticipant.query.filter_by(
                chat_id=chat.id, user_id=current_user.id
            ).first()
            if chat_participant:
                db.session.delete(chat_participant)

        db.session.commit()
        flash('Вы покинули событие', 'info')

    return redirect(url_for('events.detail', id=id))


@events_bp.route('/api/list')
def api_list():
    events = Event.query.filter(Event.date_start >= datetime.utcnow()).all()
    return jsonify([e.to_dict() for e in events])