from django.urls import path

from core.health.views import HealthView

urlpatterns = [
    path("", HealthView.as_view(), name="health"),
]