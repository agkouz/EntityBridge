from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"source-systems", views.SourceSystemViewSet, basename="sourcesystem")
router.register(r"entity-records", views.EntityRecordViewSet, basename="entityrecord")
router.register(r"canonical-customers", views.CanonicalCustomerViewSet, basename="canonicalcustomer")
router.register(r"mapping-links", views.MappingLinkViewSet, basename="mappinglink")
router.register(r"match-suggestions", views.MatchSuggestionViewSet, basename="matchsuggestion")
router.register(r"audit-events", views.AuditEventViewSet, basename="auditevent")

urlpatterns = [
    path("auth/login/", views.login_view, name="login"),
    path("auth/logout/", views.logout_view, name="logout"),
    path("auth/me/", views.me_view, name="me"),
    path("dashboard/stats/", views.dashboard_stats, name="dashboard-stats"),
    path("", include(router.urls)),
]
