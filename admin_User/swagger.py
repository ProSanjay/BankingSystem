from rest_framework import serializers
from drf_spectacular.utils import extend_schema , OpenApiExample , OpenApiParameter , OpenApiResponse, inline_serializer
from .serializers import RegisterSerializer


registerUser_swagger = extend_schema(
    summary= "Register User",
    description="Register a new user account.",
    request= RegisterSerializer,
    responses=inline_serializer(
        name="RegisterResponse",
        fields={
            "message": serializers.CharField(),
            "data": RegisterSerializer(),
        },
    ),
    examples=[
        OpenApiExample("Register Request",
                        value={
                           "username":"admin",
                           "email":"admin@gmail.com",
                           "password":"123456789"
                        },
                        request_only= True
                       )
    ],
     
    
)


logout_swagger = extend_schema(
    summary="Logout User",
    description="Logout user by blacklisting the refresh token.",
    request=inline_serializer(
        name="LogoutRequest",
        fields={
            "refresh": serializers.CharField(),
        },
    ),
    responses={
        205: inline_serializer(
            name="LogoutSuccessResponse",
            fields={
                "message": serializers.CharField(),
            },
        ),
        400: inline_serializer(
            name="LogoutErrorResponse",
            fields={
                "message": serializers.CharField(),
            },
        ),
    },
    examples=[
        OpenApiExample(
            "Logout Request",
            value={
                "refresh": "your-refresh-token",
            },
            request_only=True,
        ),
        OpenApiExample(
            "Logout Success Response",
            value={
                "message": "Logged out successfully",
            },
            response_only=True,
            status_codes=["205"],
        ),
        OpenApiExample(
            "Logout Error Response",
            value={
                "message": "Invalid token",
            },
            response_only=True,
            status_codes=["400"],
        ),
    ],
)


login_swagger = extend_schema(
    summary="Login User",
    description="Login with username and password to get access and refresh tokens.",
    request=inline_serializer(
        name="LoginRequest",
        fields={
            "username": serializers.CharField(),
            "password": serializers.CharField(),
        },
    ),
    responses=inline_serializer(
        name="LoginResponse",
        fields={
            "refresh": serializers.CharField(),
            "access": serializers.CharField(),
        },
    ),
    examples=[
        OpenApiExample(
            "Login Request",
            value={
                "username": "admin",
                "password": "admin123",
            },
            request_only=True,
        ),
        OpenApiExample(
            "Login Response",
            value={
                "refresh": "your-refresh-token",
                "access": "your-access-token",
            },
            response_only=True,
        ),
    ],
)
