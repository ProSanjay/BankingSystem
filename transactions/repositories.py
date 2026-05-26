from transactions.models import Transaction
from django.db.models import Q


class TransactionRepository:

    def create_transaction(self, data):
        return Transaction.objects.create(**data)

    def get_transaction_by_id(self, transaction_id):
        return Transaction.objects.filter(
            id=transaction_id
        ).first()

    def get_by_idempotency_key(self, key):
        return Transaction.objects.filter(
            idempotency_key=key
        ).first()
    
    def get_transaction_by_accountId(self, account_id):
        return Transaction.objects.filter(
            Q(from_account = account_id) | Q (to_account = account_id)
        ) 