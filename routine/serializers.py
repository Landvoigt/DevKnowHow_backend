from rest_framework import serializers
from category.models import Category
from .models import Routine


class RoutineSerializer(serializers.ModelSerializer):
    category = serializers.SlugRelatedField(
        many=True,
        slug_field='title',
        queryset=Category.objects.all(),
    )

    class Meta:
        model = Routine
        fields = ['id', 'title', 'routine', 'category', 'example', 'tooltip', 'alternative', 'copy_count', 'active', 'created_at', 'updated_at',]
        read_only_fields = ['active', 'created_at', 'updated_at']
