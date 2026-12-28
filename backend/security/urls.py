from django.urls import path

from .views import (
    SecurityEventHistoryView,
    SecurityEventListCreateView,
    SecurityEventReviewView,
)

urlpatterns = [
    path("events/", SecurityEventListCreateView.as_view(), name="security-events"),
    path(
        "events/<uuid:event_id>/review/",
        SecurityEventReviewView.as_view(),
        name="security-event-review",
    ),
    path(
        "events/<uuid:event_id>/history/",
        SecurityEventHistoryView.as_view(),
        name="security-event-history",
    ),
]
