from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token

from .ai_views import SecurityEventAIAnalysisView
from .auth_views import CurrentUserView, LogoutView
from .views import SecurityEventHistoryView, SecurityEventListCreateView, SecurityEventReviewView

urlpatterns = [
    path("auth/token/", obtain_auth_token, name="auth-token"),
    path("auth/me/", CurrentUserView.as_view(), name="auth-me"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("events/", SecurityEventListCreateView.as_view(), name="security-events"),
    path("events/<uuid:event_id>/review/", SecurityEventReviewView.as_view(), name="security-event-review"),
    path("events/<uuid:event_id>/history/", SecurityEventHistoryView.as_view(), name="security-event-history"),
    path("events/<uuid:event_id>/ai-analysis/", SecurityEventAIAnalysisView.as_view(), name="security-event-ai-analysis"),
]
