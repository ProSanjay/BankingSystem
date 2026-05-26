import random

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from accounts.serializers import AccountSerializer
from accounts.repositories import AccountRepository
from accounts.swagger import account_detail_swagger, create_account_swagger
from rest_framework.permissions import IsAuthenticated


class AccountCreatedView(APIView):
    permission_classes = [IsAuthenticated]

    @create_account_swagger
    def post(self,request):
        serializer  = AccountSerializer(data = request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        data["account_number"] = str(
            random.randint(10000000, 99999999)
        )


        accountObj = AccountRepository()
        account = accountObj.create_account(data)

        return Response(AccountSerializer(account).data, status=status.HTTP_201_CREATED)
    


class AccountDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @account_detail_swagger
    def get(self, request, account_id):

        repository = AccountRepository()

        account = repository.get_account_by_id(
            account_id
        )

        if not account:
            return Response(
                {"message": "Account not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(
            AccountSerializer(account).data
        )
        





