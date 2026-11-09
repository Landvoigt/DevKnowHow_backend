from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from command.services import CommandService

from .models import Category
from .services import CategoryService


@receiver(post_save, sender=Category)
@receiver(post_delete, sender=Category)
def clear_caches_on_category_change(sender, instance, **kwargs):
    CategoryService.clear_cache(instance.id)
    CommandService.clear_cache()