from rest_framework.test import APITestCase
from rest_framework import status
from users.models import User
from lms.models import Course, Lesson, Subscription


class LessonTestCase(APITestCase):
    """Тесты для CRUD операций с уроками."""

    def setUp(self):
        # Создаем пользователя и авторизуем его
        self.user = User.objects.create(email='test@test.com')
        self.user.set_password('password123')
        self.user.save()
        self.client.force_authenticate(user=self.user)

        # Создаем тестовый курс и урок
        self.course = Course.objects.create(title='Test Course', owner=self.user)
        self.lesson = Lesson.objects.create(
            title='Test Lesson',
            course=self.course,
            owner=self.user,
            video_link='https://youtube.com/test'
        )

    def test_create_lesson_success(self):
        """Тест создания урока с валидной ссылкой (youtube)."""
        data = {
            'title': 'New Lesson',
            'course': self.course.id,
            'video_link': 'https://youtube.com/new'
        }
        response = self.client.post('/api/lessons/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'New Lesson')

    def test_create_lesson_invalid_link(self):
        """Тест ошибки при создании урока с невалидной ссылкой (не youtube)."""
        data = {
            'title': 'New Lesson',
            'course': self.course.id,
            'video_link': 'https://rutube.ru/test'
        }
        response = self.client.post('/api/lessons/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        # Так как валидатор в Meta, ошибка попадает в non_field_errors
        self.assertIn('non_field_errors', response.data)
        self.assertIn('youtube.com', str(response.data['non_field_errors']))

    def test_delete_lesson(self):
        """Тест удаления урока."""
        response = self.client.delete(f'/api/lessons/{self.lesson.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Lesson.objects.filter(id=self.lesson.id).exists())


class SubscriptionTestCase(APITestCase):
    """Тесты для работы подписок на курсы."""

    def setUp(self):
        self.user = User.objects.create(email='sub@test.com')
        self.user.set_password('password123')
        self.user.save()
        self.client.force_authenticate(user=self.user)

        self.course = Course.objects.create(title='Sub Course', owner=self.user)
        self.url = '/api/subscriptions/'

    def test_create_subscription(self):
        """Тест добавления подписки."""
        data = {'course': self.course.id}
        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], 'подписка добавлена')
        self.assertTrue(Subscription.objects.filter(user=self.user, course=self.course).exists())

    def test_delete_subscription(self):
        """Тест удаления подписки (повторный вызов эндпоинта)."""
        Subscription.objects.create(user=self.user, course=self.course)

        data = {'course': self.course.id}
        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], 'подписка удалена')
        self.assertFalse(Subscription.objects.filter(user=self.user, course=self.course).exists())
