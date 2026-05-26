import uuid
from django.db import models
from common.constant import AccountStatus


class Account(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    username = models.CharField(
        default='anonymous',
        max_length=100,
        unique=True

    )

    account_number = models.CharField(
        max_length=20,
        unique=True
    )

    balance = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0
    )

    currency = models.CharField(max_length=10)

    status = models.CharField(
        max_length=20,
        default=AccountStatus.ACTIVE
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.account_number