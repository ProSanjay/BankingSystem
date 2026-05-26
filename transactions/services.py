import uuid
from django.db import transaction
from django.utils.timezone import now
from accounts.repositories import AccountRepository
from transactions.repositories import TransactionRepository


from common.constant import (
    AccountStatus,
    TransactionStatus,
)

from common.exceptions import (
    InsufficientFundsException,
    InvalidAccountException,
    DuplicateTransactionException,
)


class TransferService:
    def __init__(self):
        self.account_repository = AccountRepository()
        self.transaction_repository = TransactionRepository()

    @transaction.atomic
    def transferAmount(self,data):
        existing_transaction = self.transaction_repository.get_by_idempotency_key(
            data['idempotency_key']
        )


        if existing_transaction:
            raise DuplicateTransactionException('Transaction is duplicate')
        
        sender = self.account_repository.get_account_by_id(data['sender_id'])

        if not sender:
            raise InvalidAccountException(
                "Sender account not found"
            )
         
        if sender.status != AccountStatus.ACTIVE:
            raise InvalidAccountException(
                "Sender inactive"
            )
        
        receiver = self.account_repository.get_account_by_id(data['receiver_id'])

        if not receiver:
            raise InvalidAccountException(
                "Receiver account not found"
            )
        
        if receiver.status != AccountStatus.ACTIVE:
            raise InvalidAccountException(
                "Receiver inactive"
            )
        

        if sender.id == receiver.id:
            raise InvalidAccountException(
                "Sender and receiver cannot be same"
            )


        if data["amount"] <= 0:
            raise InvalidAccountException(
                "Invalid transfer amount"
            )

        if sender.balance < data['amount']:
            raise InsufficientFundsException(
                "Insufficient balance"
            )


        transaction_record = (
            self.transaction_repository.create_transaction(
                {
                    "reference_id": str(uuid.uuid4()),
                    "from_account": sender,
                    "to_account": receiver,
                    "amount": data["amount"],
                    "currency": data["currency"],
                    "status": TransactionStatus.PENDING,
                    "idempotency_key": data["idempotency_key"],
                }
            )
        )


        sender.balance -= data["amount"]
        receiver.balance += data["amount"]

        sender.save()
        receiver.save()


        transaction_record.status = (
            TransactionStatus.COMPLETED
        )
       
        transaction_record.completed_at = now()

        transaction_record.save()

        return transaction_record


    