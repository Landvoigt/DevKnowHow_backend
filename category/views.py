from rest_framework.viewsets import ReadOnlyModelViewSet
from rest_framework.response import Response
from rest_framework.exceptions import NotFound

from .services import CategoryService
from .models import Category
from .serializers import CategoryDetailSerializer, CategorySerializer

from devknowhow.profiling import timed_view, measure


class CategoryViewSet(ReadOnlyModelViewSet):
    queryset = Category.objects.none()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return CategoryDetailSerializer
        return CategorySerializer

    @timed_view
    def list(self, request, *args, **kwargs):
        with measure("service", request.timings):
            data = CategoryService.get_all_active()
        return Response(data)

    @timed_view
    def retrieve(self, request, *args, **kwargs):
        try:
            with measure("service", request.timings):
                data = CategoryService.get_active_by_id(kwargs["pk"])
        except Category.DoesNotExist:
            raise NotFound()
        return Response(data)
