from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from transactions.serializers import TransactionSerializer, TransferSerializer
from transactions.services import TransferService
from .repositories import TransactionRepository
from .models import Transaction
from django.db.models import Q
from transactions.swagger import transfer_swagger , transactionDetails

from common.exceptions import (
    InsufficientFundsException,
    InvalidAccountException,
    DuplicateTransactionException,
)


class TransferAPIView(APIView):
     
    @transfer_swagger
    def post(self, request):

        serializer = TransferSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        service = TransferService()

        try:

            transaction_record = (
                service.transferAmount(
                    serializer.validated_data
                )
            )

            return Response(
                {
                    "message": "Transfer successful",
                    "data": {
                        "transaction_id": str(
                            transaction_record.id
                        )
                    }
                },
                status=status.HTTP_201_CREATED
            )

         

        except Exception as e:

            return Response(
                {
                    "message": str(e)
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        


class TransactionHistoryAPIView(APIView):
    def get(self,request,account_id):
        repository = TransactionRepository()
        transationHistory = repository.get_transaction_by_accountId(account_id=account_id)
        serializer = TransactionSerializer(
            transationHistory,
            many=True
        )

        return Response(serializer.data)




from transactions.models import Transaction
from transactions.serializers import TransactionSerializer


class TransactionDetailAPIView(APIView):
    
    @transactionDetails
    def get(self, request, transaction_id):

        repository = TransactionRepository()

        transaction_record = (
            repository.get_transaction_by_id(
                transaction_id
            )
        )

        if not transaction_record:

            return Response(
                {
                    "message": "Transaction not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = TransactionSerializer(
            transaction_record
        )

        return Response(serializer.data)