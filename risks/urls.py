
from django.urls import path
from .views import RiskListCreateView

urlpatterns = [
    path(
        "risks/",
        RiskListCreateView.as_view(),
        name="risk-list-create"
    ),
]
