from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_socketio import SocketIO
from app.config import Config

db = SQLAlchemy()
login_manager = LoginManager()
socketio = SocketIO()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    socketio.init_app(app, cors_allowed_origins="*")

    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Войдите, чтобы продолжить'
    login_manager.login_message_category = 'info'

    from app.routes.auth import auth_bp
    from app.routes.events import events_bp
    from app.routes.users import users_bp
    from app.routes.chat import chat_bp
    from app.routes.main import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(events_bp, url_prefix='/events')
    app.register_blueprint(users_bp, url_prefix='/users')
    app.register_blueprint(chat_bp, url_prefix='/chat')

    with app.app_context():
        db.create_all()

    return app

