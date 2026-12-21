from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from .models import Course


@shared_task
def send_course_update_email(course_id):
    """
    Асинхронная задача для отправки писем подписчикам курса.
    """
    try:
        course = Course.objects.get(id=course_id)
        # Получаем всех пользователей, подписанных на этот курс
        subscribers = course.subscriptions.all()

        # Собираем список email-адресов
        emails = [sub.user.email for sub in subscribers if sub.user.email]

        if emails:
            subject = f'Обновление курса: {course.title}'
            message = f'Здравствуйте! Материалы курса "{course.title}" были обновлены. Заходите посмотреть!'

            # Отправляем письма (благодаря настройкам в settings.py они выведутся в консоль)
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,  # Отправитель по умолчанию
                emails,  # Список получателей
                fail_silently=False,
            )
            return f"Письма отправлены {len(emails)} пользователям."
        return "Подписчиков нет."
    except Course.DoesNotExist:
        return "Курс не найден."
