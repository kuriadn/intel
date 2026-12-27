from django.urls import path

from apps.intelligence.views import IntelligenceExecuteView, IntelligenceExecutionDetailView

urlpatterns = [
    path("execute/", IntelligenceExecuteView.as_view(), name="intelligence-execute"),
    path(
        "executions/<uuid:execution_id>/",
        IntelligenceExecutionDetailView.as_view(),
        name="intelligence-execution-detail",
    ),
]