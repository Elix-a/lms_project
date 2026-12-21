from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model

User = get_user_model()


class UserRegistrationTestCase(APITestCase):
    """Тесты регистрации пользователей."""

    def test_user_registration(self):
        """Тест успешной регистрации пользователя."""
        data = {
            "username": "newuser",
            "email": "new@example.com",
            "password": "newpassword123"
        }
        response = self.client.post('/api/users/register/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)

    def test_user_registration_duplicate_email(self):
        """Тест ошибки регистрации с существующим email."""
        User.objects.create_user(
            email='dup@example.com',
            password='pwd'
        )
        data = {
            "username": "newuser",
            "email": "dup@example.com",
            "password": "pwd"
        }
        response = self.client.post('/api/users/register/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
