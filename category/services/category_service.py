from django.core.cache import cache
from django.db.models import Prefetch

from category.models import Category
from command.models import Command


class CategoryService:
    CACHE_TIMEOUT = 60 * 15  # 15 Minuten

    @classmethod
    def get_all_active(cls):
        cache_key = "categories:all"

        categories = cache.get(cache_key)

        if categories is None:
            categories = list(
                Category.objects.filter(active=True).prefetch_related(
                    Prefetch(
                        "commands",
                        queryset=Command.objects.filter(active=True)
                    )
                )
            )

            cache.set(cache_key, categories, cls.CACHE_TIMEOUT)

        return categories

    @classmethod
    def get_active_by_id(cls, category_id):
        cache_key = f"category:{category_id}"

        category = cache.get(cache_key)

        if category is None:
            category = (
                Category.objects.filter(active=True)
                .prefetch_related(
                    Prefetch(
                        "commands",
                        queryset=Command.objects.filter(active=True)
                    )
                )
                .get(id=category_id)
            )

            cache.set(cache_key, category, cls.CACHE_TIMEOUT)

        return category
    
    @classmethod
    def clear_cache(cls, category_id=None):
        cache.delete("categories:all")

        if category_id:
            cache.delete(f"category:{category_id}")