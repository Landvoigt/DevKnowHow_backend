from django.db.models.signals import post_save, post_delete, m2m_changed
from django.dispatch import receiver

from command.services import CommandService

from .models import Option


@receiver(post_save, sender=Option)
@receiver(post_delete, sender=Option)
def clear_command_cache_on_option_change(sender, instance, **kwargs):
    CommandService.clear_cache(instance.command_id)


@receiver(m2m_changed, sender=Option.category.through)
def clear_command_cache_on_option_category_change(sender, instance, action, **kwargs):
    if action not in ("post_add", "post_remove", "post_clear"):
        return

    command_id = instance.command_id if isinstance(instance, Option) else None
    CommandService.clear_cache(command_id)
