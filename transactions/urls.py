from django.urls import path

from transactions.views import TransactionDetailAPIView, TransferAPIView , TransactionHistoryAPIView

urlpatterns = [
    path(
        "transfer/",
        TransferAPIView.as_view()
    ),

    path(
        "account/<uuid:account_id>/history/",
        TransactionHistoryAPIView.as_view()
    ),

      path(
        "<uuid:transaction_id>/",
        TransactionDetailAPIView.as_view()
    ),
]