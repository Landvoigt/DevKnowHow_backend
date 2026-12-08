from django.contrib import admin
from modeltranslation.admin import TranslationAdmin
from .models import Category
from .services import CategoryService
from command.services import CommandService


def activate(modeladmin, request, queryset):
    updated_count = queryset.update(active=True)
    CategoryService.invalidate_all()
    CommandService.clear_cache()
    modeladmin.message_user(request, f"{updated_count} successfully activated categories.")

def deactivate(modeladmin, request, queryset):
    updated_count = queryset.update(active=False)
    CategoryService.invalidate_all()
    CommandService.clear_cache()
    modeladmin.message_user(request, f"{updated_count} successfully deactivated categories.")

activate.short_description = "Activate selected categories"
deactivate.short_description = "Deactivate selected categories"

class CategoryAdmin(TranslationAdmin):
    list_display = ('id', 'active', 'title', 'description', 'type', 'created_at',)
    list_filter = ('id', 'active', 'title', 'description', 'type', 'created_at',)
    list_display_links = ('title',)
    search_fields = ('title',)
    ordering = ('-created_at',)
    readonly_fields = ('id', 'created_at', 'updated_at',)
    date_hierarchy = 'created_at'
    fieldsets = (
        (None, {
            'fields': ('id', 'active',)
        }),
        ('Content', {
            'fields': ('title', 'description', 'type',)
        }),
        ('Creation', {
            'fields': ('created_at', 'updated_at',)
        }),
    )
    actions = [activate, deactivate, 'delete_selected']

admin.site.register(Category, CategoryAdmin)
