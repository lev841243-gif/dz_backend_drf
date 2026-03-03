from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError


class Advertisement(models.Model):

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        OPEN = "OPEN", "Open"
        CLOSED = "CLOSED", "Closed"

    title = models.CharField(max_length=255)
    description = models.TextField()

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.DRAFT,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="advertisements",
    )

    favorites = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="favorite_ads",
        blank=True,
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.status})"

    def clean(self):
        """
        Проверка: у пользователя не может быть больше 10 объявлений со статусом OPEN
        """
        if self.status == self.Status.OPEN:
            open_ads_count = Advertisement.objects.filter(
                author=self.author,
                status=self.Status.OPEN
            ).exclude(pk=self.pk).count()

            if open_ads_count >= 10:
                raise ValidationError(
                    "У пользователя не может быть больше 10 открытых объявлений."
                )