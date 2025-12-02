from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models.user import User
from app.models.event import Category

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = request.form.get('remember', False)

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user, remember=remember)
            user.is_online = True
            db.session.commit()

            next_page = request.args.get('next')
            flash('Добро пожаловать!', 'success')
            return redirect(next_page or url_for('main.index'))

        flash('Неверный email или пароль', 'error')

    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    categories = Category.query.all()

    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        password2 = request.form.get('password2')
        full_name = request.form.get('full_name')
        city = request.form.get('city')
        age = request.form.get('age')
        interests = request.form.getlist('interests')

        if password != password2:
            flash('Пароли не совпадают', 'error')
            return render_template('auth/register.html', categories=categories)

        if User.query.filter_by(email=email).first():
            flash('Email уже зарегистрирован', 'error')
            return render_template('auth/register.html', categories=categories)

        if User.query.filter_by(username=username).first():
            flash('Username уже занят', 'error')
            return render_template('auth/register.html', categories=categories)

        user = User(
            username=username,
            email=email,
            full_name=full_name,
            city=city,
            age=int(age) if age else None
        )
        user.set_password(password)

        # Добавляем интересы
        for cat_id in interests:
            category = Category.query.get(int(cat_id))
            if category:
                user.interests.append(category)

        db.session.add(user)
        db.session.commit()

        login_user(user)
        flash('Регистрация успешна!', 'success')
        return redirect(url_for('main.index'))

    return render_template('auth/register.html', categories=categories)


@auth_bp.route('/logout')
@login_required
def logout():
    current_user.is_online = False
    db.session.commit()
    logout_user()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('main.index'))