from rest_framework import serializers
from transactions.models import Transaction


class TransferSerializer(serializers.Serializer):

    sender_id = serializers.UUIDField()

    receiver_id = serializers.UUIDField()

    amount = serializers.DecimalField(
        max_digits=15,
        decimal_places=2
    )

    currency = serializers.CharField()

    idempotency_key = serializers.CharField()


class TransactionSerializer(serializers.ModelSerializer):

    class Meta:
        model = Transaction
        fields = "__all__"