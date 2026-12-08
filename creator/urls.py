from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CreatorViewSet


router = DefaultRouter()
# Aktuell nicht gebraucht. Vor dem Einkommentieren Berechtigungen setzen:
# GET würde sonst alle E-Mail-Adressen öffentlich ausliefern.
# router.register(r'creator', CreatorViewSet, basename='creator')

urlpatterns = [
    path('', include(router.urls)),
]