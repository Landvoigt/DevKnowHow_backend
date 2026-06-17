from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import Category
from .services.category_service import CategoryService


@receiver(post_save, sender=Category)
def clear_category_cache_on_save(sender, instance, **kwargs):
    CategoryService.clear_cache(instance.id)


@receiver(post_delete, sender=Category)
def clear_category_cache_on_delete(sender, instance, **kwargs):
    CategoryService.clear_cache(instance.id)