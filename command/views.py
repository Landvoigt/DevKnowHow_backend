from django.db.models import Q
from django.db.models import F
from django.db.models import Prefetch
from django.utils.translation import activate
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet, ModelViewSet
from rest_framework.decorators import action

from command.services.command_service import CommandService
from .models import Command
from .serializers import CommandSerializer


class CommandViewSet(ModelViewSet):
    serializer_class = CommandSerializer
    queryset = Command.objects.none()

    def list(self, request, *args, **kwargs):
        lang = request.headers.get("Accept-Language", "en")
        activate(lang)

        commands = CommandService.get_all_active()
        serializer = self.get_serializer(commands, many=True)
        return Response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        command = CommandService.get_by_id(kwargs["pk"])
        serializer = self.get_serializer(command)
        return Response(serializer.data)
    

class CommandCopyIncrementViewSet(ViewSet):
    @action(detail=True, methods=['post'])
    def increment_copy(self, request, pk=None):
        try:
            command = CommandService.increment_copy(pk)
        except Command.DoesNotExist:
            return Response({"error": f"Command with id {pk} not found."}, status=status.HTTP_404_NOT_FOUND)
        
        return Response({"status": "copy count incremented", "copy_count": command.copy_count}, status=status.HTTP_200_OK)