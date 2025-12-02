from app import db
from datetime import datetime


def init_db():
    """Инициализация базы данных с тестовыми данными"""
    from app.models.user import User
    from app.models.event import Event, Category

    # Создаём категории
    categories = [
        Category(name='Путешествия', icon='✈️', color='#6366f1'),
        Category(name='Спорт', icon='⚽', color='#22c55e'),
        Category(name='Музыка', icon='🎵', color='#ec4899'),
        Category(name='Настольные игры', icon='🎲', color='#f59e0b'),
        Category(name='Кино', icon='🎬', color='#ef4444'),
        Category(name='Еда', icon='🍕', color='#14b8a6'),
        Category(name='Искусство', icon='🎨', color='#8b5cf6'),
        Category(name='Технологии', icon='💻', color='#3b82f6'),
    ]

    for cat in categories:
        existing = Category.query.filter_by(name=cat.name).first()
        if not existing:
            db.session.add(cat)

    db.session.commit()