from drf_spectacular.utils import OpenApiExample, OpenApiParameter, extend_schema

from .serializers import AccountSerializer


create_account_swagger = extend_schema(
    summary="Create Account",
    description="Create a new bank account for the authenticated user.",
    request=AccountSerializer,
    responses=AccountSerializer,
    examples=[
        OpenApiExample(
            "Create Account Request",
            value={
                "username": "john",
                "balance": "1000.00",
                "currency": "INR",
                "status": "ACTIVE",
            },
            request_only=True,
        ),
        OpenApiExample(
            "Create Account Response",
            value={
                "id": "2b6aeb67-ef1f-4a6b-8f63-c44a3cbf8d11",
                "username": "john",
                "account_number": "12345678",
                "balance": "1000.00",
                "currency": "INR",
                "status": "ACTIVE",
                "created_at": "2026-05-26T10:00:00Z",
                "updated_at": "2026-05-26T10:00:00Z",
            },
            response_only=True,
        ),
    ],
)


account_detail_swagger = extend_schema(
    summary="Account Details",
    description="Fetch account details by account ID.",
    parameters=[
        OpenApiParameter(
            name="account_id",
            description="Account UUID",
            required=True,
            type=str,
            location=OpenApiParameter.PATH,
            examples=[
                OpenApiExample(
                    "Account ID",
                    value="29279f6e-4e07-4bfe-b6fa-304650a92f8b",
                )
            ],
        )
    ],
    responses=AccountSerializer,
    examples=[
        OpenApiExample(
            "Account Detail Response",
            value={
                "id": "2b6aeb67-ef1f-4a6b-8f63-c44a3cbf8d11",
                "username": "john",
                "account_number": "12345678",
                "balance": "1000.00",
                "currency": "INR",
                "status": "ACTIVE",
                "created_at": "2026-05-26T10:00:00Z",
                "updated_at": "2026-05-26T10:00:00Z",
            },
            response_only=True,
        )
    ],
)
