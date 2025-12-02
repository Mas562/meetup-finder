import pytest
from app import create_app, db
from app.models.user import User


@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_register(client):
    response = client.post('/auth/register', data={
        'username': 'testuser',
        'email': 'test@test.com',
        'password': 'password123',
        'password2': 'password123'
    }, follow_redirects=True)

    assert response.status_code == 200


def test_login(client, app):
    # Создаём пользователя
    with app.app_context():
        user = User(username='testuser', email='test@test.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()

    # Логинимся
    response = client.post('/auth/login', data={
        'email': 'test@test.com',
        'password': 'password123'
    }, follow_redirects=True)

    assert response.status_code == 200