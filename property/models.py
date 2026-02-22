from django.db import models
from django.conf import settings
import re

class Unit(models.Model):
    landlord = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='units'
    )
    house_no = models.CharField(max_length=10)
    tenant_name = models.CharField(max_length=100)
    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2)
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.house_no} - {self.tenant_name}"

class TenantProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    unit = models.ForeignKey(Unit, on_delete=models.CASCADE, related_name='tenant_record')
    phone = models.CharField(max_length=15)

    def __str__(self):
        return f"{self.user.username} - {self.unit.house_no}"

class Payment(models.Model):
    unit = models.ForeignKey(Unit, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    reference = models.CharField(max_length=50, unique=True, null=True, blank=True)
    raw_message = models.TextField(help_text="Paste M-Pesa message here")
    date_paid = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.reference if self.reference else 'Pending'} - KES {self.amount}"

    def save(self, *args, **kwargs):
        # Extract Amount: Looks for "Ksh5,000.00" or "Ksh 5000"
        amt_match = re.search(r"Ksh\s?([\d,.]+)", self.raw_message)
        # Extract Code: Looks for 10-digit code like "RBL819JX92"
        ref_match = re.search(r"([A-Z0-9]{10})\sConfirmed", self.raw_message)

        if amt_match:
            clean_amt = amt_match.group(1).replace(',', '')
            self.amount = float(clean_amt)
        if ref_match:
            self.reference = ref_match.group(1)

        # Calculation Logic
        if self.amount:
            self.unit.balance -= self.amount
            self.unit.save()

        super().save(*args, **kwargs)