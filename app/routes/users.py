from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models.user import User
from app.models.event import Category
from app.services.matching import find_matches

users_bp = Blueprint('users', __name__)


@users_bp.route('/profile')
@login_required
def profile():
    return render_template('profile/view.html', user=current_user)


@users_bp.route('/profile/<int:id>')
def view_profile(id):
    user = User.query.get_or_404(id)
    return render_template('profile/view.html', user=user)


@users_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    categories = Category.query.all()

    if request.method == 'POST':
        current_user.full_name = request.form.get('full_name')
        current_user.bio = request.form.get('bio')
        current_user.city = request.form.get('city')
        current_user.age = int(request.form.get('age')) if request.form.get('age') else None

        # Обновляем интересы
        current_user.interests = []
        for cat_id in request.form.getlist('interests'):
            category = Category.query.get(int(cat_id))
            if category:
                current_user.interests.append(category)

        db.session.commit()
        flash('Профиль обновлён!', 'success')
        return redirect(url_for('users.profile'))

    return render_template('profile/edit.html',
                           user=current_user,
                           categories=categories)


@users_bp.route('/matches')
@login_required
def matches():
    matched_users = find_matches(current_user)
    return render_template('matches/list.html', matches=matched_users)