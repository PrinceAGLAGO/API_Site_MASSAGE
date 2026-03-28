from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MassageViewSet

router = DefaultRouter()
router.register('massages', MassageViewSet, basename='massage')

urlpatterns = [
    path('', include(router.urls)),
]
