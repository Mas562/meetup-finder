from app.models.user import User


def find_matches(user, limit=10):
    """
    Находит пользователей с похожими интересами
    Возвращает список (user, match_score)
    """
    if not user.interests:
        return []

    user_interest_ids = {i.id for i in user.interests}

    all_users = User.query.filter(User.id != user.id).all()

    matches = []
    for other in all_users:
        other_interest_ids = {i.id for i in other.interests}

        if not other_interest_ids:
            continue

        # Вычисляем совпадение (коэффициент Жаккара)
        intersection = len(user_interest_ids & other_interest_ids)
        union = len(user_interest_ids | other_interest_ids)

        if union > 0:
            score = round((intersection / union) * 100)

            # Бонус за тот же город
            if user.city and other.city and user.city.lower() == other.city.lower():
                score = min(100, score + 15)

            if score > 0:
                matches.append({
                    'user': other,
                    'score': score,
                    'common_interests': [
                        i for i in user.interests if i in other.interests
                    ]
                })

    # Сортируем по совпадению
    matches.sort(key=lambda x: x['score'], reverse=True)

    return matches[:limit]