from accounts.models import Account


class AccountRepository:
    def create_account(self,data):
        return Account.objects.create(**data)
    
    def get_account_by_id(self,account_id):
        return Account.objects.filter(
            id = account_id
        ).first()
    
    def lock_account(self,account_id):
        return Account.objects.select_for_update().get(id = account_id)