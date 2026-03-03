from django.contrib.auth.models import User
from rest_framework import serializers

from advertisements.models import Advertisement


class UserSerializer(serializers.ModelSerializer):
    """Serializer для пользователя."""

    class Meta:
        model = User
        fields = ("id", "username", "first_name", "last_name")


class AdvertisementSerializer(serializers.ModelSerializer):
    """Serializer для объявления."""

    author = UserSerializer(read_only=True)

    class Meta:
        model = Advertisement
        fields = ("id", "title", "description", "author", "status", "created_at")
        read_only_fields = ("id", "author", "created_at")

    def create(self, validated_data):
        """Создание объявления. Автор проставляется автоматически."""
        request = self.context.get("request")
        validated_data["author"] = request.user
        return super().create(validated_data)

    def validate(self, attrs):
        """
        Проверка:
        - у пользователя не может быть больше 10 объявлений со статусом OPEN
        """
        request = self.context.get("request")
        user = request.user

        # Определяем итоговый статус
        if self.instance:
            # Если обновление — берем либо новый статус, либо текущий
            status = attrs.get("status", self.instance.status)
        else:
            # Если создание
            status = attrs.get("status", Advertisement.Status.DRAFT)

        # Проверяем только если статус OPEN
        if status == Advertisement.Status.OPEN:
            open_ads = Advertisement.objects.filter(
                author=user,
                status=Advertisement.Status.OPEN
            )

            # При обновлении исключаем текущий объект
            if self.instance:
                open_ads = open_ads.exclude(pk=self.instance.pk)

            if open_ads.count() >= 10:
                raise serializers.ValidationError(
                    "У пользователя не может быть больше 10 открытых объявлений."
                )

        return attrs