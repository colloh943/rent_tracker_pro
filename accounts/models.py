from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class CustomUser(AbstractUser):
    # This identifies if the user is a Landlord (your client)
    is_landlord = models.BooleanField(default=False)

class LandlordSubscription(models.Model):
    landlord = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    is_active_subscriber = models.BooleanField(default=False)
    expiry_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.landlord.username} Subscription"

class PlatformPayment(models.Model):
    # THIS IS YOUR MONEY. Joan pays Collins.
    landlord = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='platform_payments')
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    mpesa_reference = models.CharField(max_length=50, unique=True)
    date_received = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment: {self.amount_paid} from {self.landlord.username}"