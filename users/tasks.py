from celery import shared_task
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


@shared_task
def block_inactive_users():
    """
    Блокирует пользователей, которые не заходили более месяца.
    Обновление происходит батчем (в один SQL-запрос).
    """
    one_month_ago = timezone.now() - timedelta(days=30)

    # Ищем пользователей, которые не заходили 30 дней и еще активны
    inactive_users = User.objects.filter(
        last_login__lt=one_month_ago,
        is_active=True
    )

    # Батчевое обновление (одним запросом)
    count = inactive_users.update(is_active=False)
    return f"Заблокировано пользователей: {count}"
