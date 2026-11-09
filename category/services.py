from django.conf import settings
from django.core.cache import cache
from django.db.models import Prefetch
from django.utils.translation import get_language

from .models import Category
from command.services import CommandService


class CategoryService:
    CACHE_TIMEOUT = 60 * 15  # 15 Minuten

    VERSION_KEY = "categories:version"

    @classmethod
    def _key(cls, name: str):
        version = cache.get(cls.VERSION_KEY, 1)
        lang = get_language() or settings.LANGUAGE_CODE
        return f"categories:v{version}:{name}:{lang}"

    @classmethod
    def _detail_queryset(cls):
        return Category.objects.filter(active=True).prefetch_related(
            Prefetch("commands", queryset=CommandService._base_queryset())
        )
    
    @classmethod
    def get_all_active(cls):
        from category.serializers import CategorySerializer

        key = cls._key("all")
        data = cache.get(key)
        if data is not None:
            return data

        data = list(
            CategorySerializer(Category.objects.filter(active=True), many=True).data
        )
        cache.set(key, data, cls.CACHE_TIMEOUT)
        return data

    @classmethod
    def get_active_by_id(cls, category_id):
        from category.serializers import CategoryDetailSerializer

        key = cls._key(f"detail:{category_id}")
        data = cache.get(key)
        if data is not None:
            return data

        category = cls._detail_queryset().get(id=category_id)
        data = dict(CategoryDetailSerializer(category).data)
        cache.set(key, data, cls.CACHE_TIMEOUT)
        return data

    @classmethod
    def invalidate_all(cls):
        try:
            cache.incr(cls.VERSION_KEY)
        except ValueError:
            cache.set(cls.VERSION_KEY, 2, None)

    @classmethod
    def clear_cache(cls, category_id=None):
        cls.invalidate_all()
