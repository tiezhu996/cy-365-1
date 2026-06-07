from django.urls import path
from domain.views import (
    health,
    overview,
    point_account_balance,
    point_transactions,
    grant_points_view,
    spend_points_view,
    point_rules,
)

urlpatterns = [
    path("health", health),
    path("api/health", health),
    path("overview", overview),
    path("api/overview", overview),
    path("api/points/account/<str:employee_id>", point_account_balance, name="point_account_balance"),
    path("api/points/transactions/<str:employee_id>", point_transactions, name="point_transactions"),
    path("api/points/grant", grant_points_view, name="grant_points"),
    path("api/points/spend", spend_points_view, name="spend_points"),
    path("api/points/rules", point_rules, name="point_rules"),
]
