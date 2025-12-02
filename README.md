# 🎯 MeetUp Finder

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.3+-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![WebSocket](https://img.shields.io/badge/WebSocket-Real--time-010101?style=for-the-badge&logo=socketdotio&logoColor=white)

**Найди единомышленников для путешествий, мероприятий и приключений!**

[Демо](#-быстрый-старт) • [Возможности](#-возможности) • [Установка](#-установка) • [API](#-api)



</div>

---

## ✨ Возможности

### 🔍 Умный матчинг
- Алгоритм подбора попутчиков по интересам
- Фильтрация по возрасту, локации, увлечениям
- Рейтинг совместимости в процентах

### 🗺️ Интерактивная карта
- Просмотр событий рядом с вами
- Кластеризация маркеров
- Построение маршрутов

### 💬 Чат в реальном времени
- Мгновенные сообщения через WebSocket
- Групповые чаты для событий
- Уведомления о новых сообщениях

### 🎉 Управление событиями
- Создание публичных и приватных событий
- Категории: путешествия, спорт, концерты, настолки...
- Система заявок и подтверждений

### 👤 Профили пользователей
- Кастомизация интересов
- Галерея фото
- Отзывы и рейтинг

---

## 🚀 Быстрый старт

### Требования
- Python 3.11+
- pip

### Установка

```bash
# Клонируй репозиторий
git clone https://github.com/yourusername/meetup-finder.git
cd meetup-finder

# Создай виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Установи зависимости
pip install -r requirements.txt

# Настрой переменные окружения
cp .env.example .env
# Отредактируй .env файл

# Запусти приложение
python run.py
```

Открой http://localhost:5000 🎉

---

## 🛠️ Технологии

| Компонент | Технология |
|-----------|------------|
| Backend | Flask + Flask-SocketIO |
| Database | SQLAlchemy + SQLite |
| Frontend | Vanilla JS + CSS3 |
| Maps | Leaflet.js |
| Auth | Flask-Login + JWT |
| Real-time | WebSocket |

---

## 📡 API

### Аутентификация
```http
POST /api/auth/register
POST /api/auth/login
POST /api/auth/logout
```

### События
```http
GET    /api/events
POST   /api/events
GET    /api/events/:id
PUT    /api/events/:id
DELETE /api/events/:id
POST   /api/events/:id/join
```

### Пользователи
```http
GET    /api/users/:id
PUT    /api/users/:id
GET    /api/users/:id/matches
```

### Чат
```http
GET    /api/chats
GET    /api/chats/:id/messages
WS     /socket/chat
```

---

## 📁 Структура проекта

```
meetup-finder/
├── app/
│   ├── models/       # SQLAlchemy модели
│   ├── routes/       # API эндпоинты
│   ├── services/     # Бизнес-логика
│   ├── static/       # CSS, JS, изображения
│   └── templates/    # Jinja2 шаблоны
├── tests/            # Pytest тесты
└── migrations/       # Alembic миграции
```


---

## 🤝 Contributing

1. Fork репозитория
2. Создай ветку (`git checkout -b feature/awesome`)
3. Commit изменения (`git commit -m 'Add awesome feature'`)
4. Push в ветку (`git push origin feature/awesome`)
5. Открой Pull Request

---

## 📝 Лицензия

MIT License — делай что хочешь! 

---

<div align="center">

**Сделано с ❤️ и ☕**

⭐ Поставь звезду, если понравилось!

</div>
```

---
