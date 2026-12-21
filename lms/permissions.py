from rest_framework import permissions


class IsModerator(permissions.BasePermission):
    """
    Разрешение для модераторов.
    Проверяет, состоит ли пользователь в группе 'Модераторы'.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.groups.filter(name='Модераторы').exists()

    def has_object_permission(self, request, view, obj):
        # Обязательно для корректной работы инверсии ~IsModerator на уровне объектов
        return request.user.is_authenticated and request.user.groups.filter(name='Модераторы').exists()


class IsOwner(permissions.BasePermission):
    """
    Разрешение для владельцев объектов.
    Разрешает доступ только если пользователь является владельцем объекта.
    """
    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'owner'):
            return obj.owner == request.user
        return False
