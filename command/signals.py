from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import Command
from .services.command_service import CommandService


@receiver(post_save, sender=Command)
def clear_command_cache_on_save(sender, instance, **kwargs):
    CommandService.clear_cache(instance.id)


@receiver(post_delete, sender=Command)
def clear_command_cache_on_delete(sender, instance, **kwargs):
    CommandService.clear_cache(instance.id)