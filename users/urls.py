from django.urls import path
from .views import ManagerProfileView

urlpatterns = [
    path('profile/', ManagerProfileView.as_view(), name='manager-profile'),
]
