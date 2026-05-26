import uuid

from django.db import models

from accounts.models import Account
from common.constant import TransactionStatus


class Transaction(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    reference_id = models.CharField(
        max_length=100,
        unique=True
    )

    from_account = models.ForeignKey(
        Account,
        related_name="debit_transactions",
        on_delete=models.CASCADE
    )

    to_account = models.ForeignKey(
        Account,
        related_name="credit_transactions",
        on_delete=models.CASCADE
    )

    amount = models.DecimalField(
        max_digits=15,
        decimal_places=2
    )

    currency = models.CharField(max_length=10)

    status = models.CharField(
        max_length=20,
        default=TransactionStatus.PENDING
    )

    idempotency_key = models.CharField(
        max_length=255,
        unique=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )