from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAuthorOrAdmin(BasePermission):
    """
    Разрешает изменять и удалять объявление
    только автору или администратору.
    """

    def has_object_permission(self, request, view, obj):
        # Безопасные методы (GET, HEAD, OPTIONS) доступны всем
        if request.method in SAFE_METHODS:
            return True

        return obj.author == request.user or request.user.is_staff