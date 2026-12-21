from django.test import TestCase


class PipelineDemoTest(TestCase):
    """Демонстрация: падающий тест должен остановить pipeline."""

    def test_demo_fail(self):
        self.assertEqual(1, 2)
