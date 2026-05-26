from django.urls import path
from .views import RegisterUser, LoginView, LogOutView
from rest_framework_simplejwt.views import TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

 
    

urlpatterns = [
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),


    path('register/', RegisterUser.as_view(), name='register'),

    path('login/', LoginView.as_view(), name='login'),

    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    path('logout/', LogOutView.as_view(), name='logout'),
]