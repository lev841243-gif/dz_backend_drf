from django_filters import rest_framework as filters, DateFromToRangeFilter, BooleanFilter

from advertisements.models import Advertisement


class AdvertisementFilter(filters.FilterSet):
    """Фильтры для объявлений."""

    created_at = DateFromToRangeFilter()
    is_favorite = BooleanFilter(method='filter_favorites')

    class Meta:
        model = Advertisement
        fields = ['author', 'status', 'created_at']

    def filter_favorites(self, queryset, name, value):
        """Фильтр по избранным объявлениям текущего пользователя."""
        user = self.request.user
        if value and user.is_authenticated:
            return queryset.filter(favorites=user)
        return queryset
