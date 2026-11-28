from django.conf import settings
from django.db import models


class Course(models.Model):
    """Модель курса."""
    title = models.CharField('Название', max_length=255)
    preview = models.ImageField('Превью', upload_to='courses/', blank=True, null=True)
    description = models.TextField('Описание', blank=True, null=True)

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='courses',
        verbose_name='Владелец'
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'курс'
        verbose_name_plural = 'курсы'


class Lesson(models.Model):
    """Модель урока."""
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='lessons',
        verbose_name='Курс'
    )
    title = models.CharField('Название', max_length=255)
    description = models.TextField('Описание', blank=True, null=True)
    preview = models.ImageField('Превью', upload_to='lessons/', blank=True, null=True)
    video_link = models.URLField('Ссылка на видео', blank=True, null=True)

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='lessons',
        verbose_name='Владелец'
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'урок'
        verbose_name_plural = 'уроки'


class Subscription(models.Model):
    """Модель подписки пользователя на обновления курса."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='subscriptions',
        verbose_name='Пользователь'
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='subscriptions',
        verbose_name='Курс'
    )

    def __str__(self):
        return f'{self.user.email} - {self.course.title}'

    class Meta:
        verbose_name = 'подписка'
        verbose_name_plural = 'подписки'
        # Гарантируем, что пользователь может подписаться на курс только 1 раз
        unique_together = ('user', 'course')