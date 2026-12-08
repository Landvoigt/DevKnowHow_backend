from django.core.cache import cache
from django.db.models import Prefetch, F
from django.conf import settings
from django.utils.translation import get_language

from command.models import Command
from option.models import Option


class CommandService:
    CACHE_TIMEOUT = 60 * 15  # 15 Minuten

    CACHE_ALL = "commands:all"
    CACHE_DETAIL = "command:{id}"

    @classmethod
    def _base_queryset(cls):
        active_commands = Command.objects.filter(active=True).order_by("title")
        active_options = Option.objects.filter(active=True).prefetch_related("category")

        return Command.objects.filter(active=True).prefetch_related(
            "category",
            "tag",
            Prefetch("option", queryset=active_options),
            Prefetch("alternative", queryset=active_commands),
            Prefetch("equivalent", queryset=active_commands),
        )

    @classmethod
    def get_by_id(cls, pk: int):
        key = cls.CACHE_DETAIL.format(id=pk)

        data = cache.get(key)
        if data is not None:
            return data

        data = cls._base_queryset().get(pk=pk)
        cache.set(key, data, cls.CACHE_TIMEOUT)
        return data

    @classmethod
    def increment_copy(cls, command_id: int):
        updated = Command.objects.filter(pk=command_id).update(
            copy_count=F("copy_count") + 1
        )

        if not updated:
            raise Command.DoesNotExist

        return Command.objects.only("id", "copy_count").get(pk=command_id)
    
    @classmethod
    def _current_lang(cls):
        return get_language() or settings.LANGUAGE_CODE

    @classmethod
    def _json_key(cls, lang: str):
        return f"{cls.CACHE_ALL}:json:{lang}"

    @classmethod
    def get_all_active(cls):
        from command.serializers import CommandSerializer

        key = cls._json_key(cls._current_lang())

        data = cache.get(key)
        if data is not None:
            return data

        data = list(CommandSerializer(cls._base_queryset(), many=True).data)

        cache.set(key, data, cls.CACHE_TIMEOUT)
        return data

    @classmethod
    def clear_cache(cls, command_id=None):
        cache.delete(cls.CACHE_ALL)

        langs = {code for code, _ in settings.LANGUAGES} | {settings.LANGUAGE_CODE}
        for lang in langs:
            cache.delete(cls._json_key(lang))

        if command_id:
            cache.delete(cls.CACHE_DETAIL.format(id=command_id))

        from category.services import CategoryService
        CategoryService.invalidate_all()

    @classmethod
    def clear_cache_many(cls, command_ids):
        cls.clear_cache()
        cache.delete_many([cls.CACHE_DETAIL.format(id=pk) for pk in command_ids])
