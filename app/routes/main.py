from flask import Blueprint, render_template
from flask_login import current_user
from app.models.event import Event, Category
from app.database import init_db

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    init_db()  # Инициализация категорий при первом запуске

    events = Event.query.order_by(Event.date_start).limit(6).all()
    categories = Category.query.all()

    return render_template('index.html',
                           events=events,
                           categories=categories)