from django.db.models.signals import post_save, post_delete, m2m_changed
from django.dispatch import receiver

from .models import Command
from .services import CommandService


@receiver(post_save, sender=Command)
def clear_command_cache_on_save(sender, instance, **kwargs):
    CommandService.clear_cache(instance.id)


@receiver(post_delete, sender=Command)
def clear_command_cache_on_delete(sender, instance, **kwargs):
    CommandService.clear_cache(instance.id)

def clear_command_cache_on_m2m_change(sender, instance, action, model, pk_set, **kwargs):
    if action not in ("post_add", "post_remove", "post_clear"):
        return

    CommandService.clear_cache(instance.pk if isinstance(instance, Command) else None)

    if model is Command:
        for pk in pk_set or []:
            CommandService.clear_cache(pk)


for relation in (Command.category, Command.tag, Command.alternative, Command.equivalent):
    m2m_changed.connect(
        clear_command_cache_on_m2m_change,
        sender=relation.through,
        dispatch_uid=f"command_m2m_{relation.field.name}",
    )
