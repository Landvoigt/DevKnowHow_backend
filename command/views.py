from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet, ReadOnlyModelViewSet
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny

from .services import CommandService
from .models import Command
from .serializers import CommandSerializer

from devknowhow.profiling import timed_view, measure


class CommandViewSet(ReadOnlyModelViewSet):
    serializer_class = CommandSerializer
    queryset = Command.objects.none()

    @timed_view
    def list(self, request, *args, **kwargs):
        with measure("service", request.timings):
            data = CommandService.get_all_active()

        return Response(data)

    def retrieve(self, request, *args, **kwargs):
        try:
            command = CommandService.get_by_id(kwargs["pk"])
        except Command.DoesNotExist:
            raise NotFound()
        serializer = self.get_serializer(command)
        return Response(serializer.data)
    
class CommandCopyIncrementViewSet(ViewSet):
    permission_classes = [AllowAny]

    @action(detail=True, methods=['post'])
    def increment_copy(self, request, pk=None):
        try:
            command = CommandService.increment_copy(pk)
        except Command.DoesNotExist:
            return Response({"error": f"Command with id {pk} not found."}, status=status.HTTP_404_NOT_FOUND)
        
        return Response({"status": "copy count incremented", "copy_count": command.copy_count}, status=status.HTTP_200_OK)
