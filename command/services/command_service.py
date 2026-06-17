from django.core.cache import cache
from django.db.models import Prefetch, F

from command.models import Command


class CommandService:
    CACHE_TIMEOUT = 60 * 15  # 15 Minuten

    CACHE_ALL = "commands:all"
    CACHE_DETAIL = "command:{id}"

    @classmethod
    def get_all_active(cls):
        key = cls.CACHE_ALL

        data = cache.get(key)
        if data is not None:
            return data

        data = list(
            Command.objects.filter(active=True).prefetch_related(
                "category",
                "tag",
                "option",
                Prefetch(
                    "alternative",
                    queryset=Command.objects.prefetch_related(
                        "category", "tag", "option"
                    ).order_by("title"),
                ),
                Prefetch(
                    "equivalent",
                    queryset=Command.objects.prefetch_related(
                        "category", "tag", "option"
                    ).order_by("title"),
                ),
            )
        )

        cache.set(key, data, cls.CACHE_TIMEOUT)
        return data

    @classmethod
    def get_by_id(cls, pk: int):
        key = cls.CACHE_DETAIL.format(id=pk)

        data = cache.get(key)
        if data is not None:
            return data

        data = (
            Command.objects.filter(active=True)
            .prefetch_related(
                "category",
                "tag",
                "option",
            )
            .get(pk=pk)
        )

        cache.set(key, data, cls.CACHE_TIMEOUT)
        return data

    @classmethod
    def increment_copy(cls, command_id: int):
        Command.objects.filter(pk=command_id).update(
            copy_count=F("copy_count") + 1
        )

        cache.delete(cls.CACHE_DETAIL.format(id=command_id))
        cache.delete(cls.CACHE_ALL)

        return Command.objects.get(pk=command_id)
    
    @classmethod
    def clear_cache(cls, command_id=None):
        cache.delete(cls.CACHE_ALL)

        if command_id:
            cache.delete(cls.CACHE_DETAIL.format(id=command_id))