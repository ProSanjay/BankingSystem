from django.urls import path

from .views import (
    AccountCreatedView,
    AccountDetailAPIView
)

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)


urlpatterns = [
    path("",AccountCreatedView.as_view()),
    path(
        "<uuid:account_id>/",
        AccountDetailAPIView.as_view()
    ),
    path(
        "api/token/",
        TokenObtainPairView.as_view()
    ),

    path(
        "api/token/refresh/",
        TokenRefreshView.as_view()
    ),
]
