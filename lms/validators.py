from rest_framework import serializers


class YouTubeValidator:
    """
    Валидатор, проверяющий, что ссылка ведет только на youtube.com.
    """

    def __init__(self, field):
        self.field = field

    def __call__(self, value):
        # Когда валидатор указан в Meta, DRF передает сюда словарь (dict) со всеми полями
        link = value.get(self.field) if isinstance(value, dict) else value

        if link and "youtube.com" not in link:
            raise serializers.ValidationError("Ссылка должна вести только на youtube.com")
