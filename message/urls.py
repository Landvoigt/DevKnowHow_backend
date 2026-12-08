from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MessageViewSet


router = DefaultRouter()
# Aktuell nicht gebraucht. Vor dem Einkommentieren Berechtigungen setzen:
# GET würde sonst alle Nachrichten öffentlich ausliefern.
# router.register(r'message', MessageViewSet, basename='message')

urlpatterns = [
    path('', include(router.urls)),
]