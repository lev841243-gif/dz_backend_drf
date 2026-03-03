from django.db.models import Q
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from advertisements.models import Advertisement
from advertisements.serializers import AdvertisementSerializer
from advertisements.filters import AdvertisementFilter


class AdvertisementViewSet(ModelViewSet):
    """ViewSet для объявлений."""

    queryset = Advertisement.objects.all()
    serializer_class = AdvertisementSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = AdvertisementFilter

    def get_queryset(self):
        """
        DRAFT объявления видит только автор.
        OPEN и CLOSED видят все.
        """
        queryset = super().get_queryset()
        user = self.request.user

        if user.is_authenticated:
            return queryset.filter(
                Q(status__in=[Advertisement.Status.OPEN, Advertisement.Status.CLOSED]) |
                Q(author=user)
            )
        else:
            return queryset.filter(
                status__in=[Advertisement.Status.OPEN, Advertisement.Status.CLOSED]
            )

    def get_permissions(self):
        """
        Создание, изменение, удаление и работа с избранным
        доступны только авторизованным.
        """
        if self.action in [
            "create",
            "update",
            "partial_update",
            "destroy",
            "add_to_favorites",
            "remove_from_favorites",
        ]:
            return [IsAuthenticated()]
        return []

    # 🔒 Универсальная проверка прав
    def _check_object_permission(self, request, obj):
        if obj.author != request.user and not request.user.is_staff:
            raise PermissionDenied("Вы не можете изменять или удалять чужое объявление.")

    def update(self, request, *args, **kwargs):
        advertisement = self.get_object()
        self._check_object_permission(request, advertisement)
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        advertisement = self.get_object()
        self._check_object_permission(request, advertisement)
        return super().partial_update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        advertisement = self.get_object()
        self._check_object_permission(request, advertisement)
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=["post"])
    def add_to_favorites(self, request, pk=None):
        advertisement = self.get_object()

        if advertisement.author == request.user:
            raise ValidationError("Нельзя добавить своё объявление в избранное.")

        advertisement.favorites.add(request.user)
        return Response({"status": "added to favorites"})

    @action(detail=True, methods=["post"])
    def remove_from_favorites(self, request, pk=None):
        advertisement = self.get_object()
        advertisement.favorites.remove(request.user)
        return Response({"status": "removed from favorites"})
