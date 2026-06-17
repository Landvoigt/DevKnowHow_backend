from rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response
from .models import Category
from .serializers import CategoryDetailSerializer, CategorySerializer
from category.services.category_service import CategoryService

class CategoryViewSet(ModelViewSet):
    queryset = Category.objects.none()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return CategoryDetailSerializer
        return CategorySerializer
    
    def list(self, request, *args, **kwargs):
            categories = CategoryService.get_all_active()

            serializer = self.get_serializer(
                categories,
                many=True
            )

            return Response(serializer.data)
    
    def retrieve(self, request, *args, **kwargs):
        category = CategoryService.get_active_by_id(
            kwargs["pk"]
        )

        serializer = self.get_serializer(category)

        return Response(serializer.data)