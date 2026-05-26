from drf_spectacular.utils import OpenApiExample, extend_schema , OpenApiParameter

from .serializers import TransferSerializer , TransactionSerializer



transfer_swagger = extend_schema(
    summary="Transfer Money",
    description="Secure money transfer between accounts.",
    request=TransferSerializer,
    examples=[
        OpenApiExample(
            "Transfer request",
            value={
                "sender_id": "29279f6e-4e07-4bfe-b6fa-304650a92f8b",
                "receiver_id": "185a2691f6a749a59521bd740e1ff34c",
                "amount": "100.00",
                "currency": "INR",
                "idempotency_key": "txn-1001",
            },
            request_only=True,
        ),
    ],
    responses={
        200: TransferSerializer
    }
)

transactionDetails = extend_schema(
    summary="Transaction Details",
    description="Fetch Transaction Details",
    request=TransactionSerializer,
    parameters=[
        OpenApiParameter(
            "transaction_id", 
            type=str,

            location=OpenApiParameter.PATH,

            description="Transaction UUID",
            required=True,
            examples=[
                OpenApiExample(
                    "UUID example",value="d1cf7cd6-b45d-4b02-9676-41a07c687fa4"
                )
            ]
        )
    ],
    responses={
        200: TransactionSerializer
    }
)


