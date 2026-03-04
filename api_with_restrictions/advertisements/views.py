from django.db.models import Q
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from advertisements.models import Advertisement
from advertisements.serializers import AdvertisementSerializer
from advertisements.filters import AdvertisementFilter
from advertisements.permissions import IsAuthorOrAdmin

class AdvertisementViewSet(ModelViewSet):
    """ViewSet для объявлений."""

    queryset = Advertisement.objects.all()
    serializer_class = AdvertisementSerializer
    filterset_class = AdvertisementFilter

    # Разрешаем сортировку
    ordering_fields = ["created_at", "title", "status"]
    ordering = ["-created_at"]

    # Ограничение видимости DRAFT
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        if user.is_authenticated:
            return queryset.filter(
                Q(status__in=[Advertisement.Status.OPEN, Advertisement.Status.CLOSED]) |
                Q(author=user)
            )

        return queryset.filter(
            status__in=[Advertisement.Status.OPEN, Advertisement.Status.CLOSED]
        )

    # Права доступа
    def get_permissions(self):
        if self.action == "create":
            return [IsAuthenticated()]

        if self.action in ["update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsAuthorOrAdmin()]

        if self.action == "favorites":
            return [IsAuthenticated()]

        return []

    # Работа с избранным (REST-style)
    @action(detail=True, methods=["post", "delete"])
    def favorites(self, request, pk=None):
        advertisement = self.get_object()

        if advertisement.author == request.user:
            raise ValidationError("Нельзя добавить своё объявление в избранное.")

        if request.method == "POST":
            advertisement.favorites.add(request.user)
            return Response({"status": "added to favorites"})

        advertisement.favorites.remove(request.user)
        return Response({"status": "removed from favorites"})
