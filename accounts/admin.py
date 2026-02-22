from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, LandlordSubscription, PlatformPayment

# 1. Manage Subscriptions inside the User page
class SubscriptionInline(admin.StackedInline):
    model = LandlordSubscription
    can_delete = False

# 2. Register CustomUser correctly to avoid 404
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    inlines = (SubscriptionInline,)
    list_display = ('username', 'email', 'is_landlord', 'is_active')
    list_editable = ('is_active',) # YOUR KILL SWITCH
    
    fieldsets = UserAdmin.fieldsets + (
        ('Platform Controls', {'fields': ('is_landlord',)}),
    )

# 3. Track your Revenue
@admin.register(PlatformPayment)
class PlatformPaymentAdmin(admin.ModelAdmin):
    list_display = ('landlord', 'amount_paid', 'mpesa_reference', 'date_received')
    
    # Privacy: Only Collins (Superadmin) can see the money he makes
    def has_module_permission(self, request):
        return request.user.is_superuser