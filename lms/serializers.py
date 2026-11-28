from rest_framework import serializers
from .models import Course, Lesson
from .validators import YouTubeValidator


class LessonSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Lesson."""
    class Meta:
        model = Lesson
        fields = ['id', 'title', 'description', 'preview', 'video_link', 'course', 'owner']
        validators = [
            YouTubeValidator(field='video_link')
        ]


class CourseSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Course.
    - lesson_count: количество уроков.
    - lessons: вложенный список уроков.
    - is_subscribed: подписан ли текущий пользователь на курс.
    """
    lesson_count = serializers.SerializerMethodField()
    lessons = LessonSerializer(many=True, read_only=True)
    is_subscribed = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = '__all__'

    def get_lesson_count(self, obj):
        return obj.lessons.count()

    def get_is_subscribed(self, obj):
        """Возвращает True, если текущий пользователь подписан на курс."""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.subscriptions.filter(user=request.user).exists()
        return False