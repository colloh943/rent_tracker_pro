from django.contrib import admin
from django.utils.html import format_html
from .models import Unit, Payment, TenantProfile

class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 1
    fields = ('raw_message', 'amount', 'reference', 'date_paid')
    readonly_fields = ('amount', 'reference', 'date_paid')

@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ('house_no', 'tenant_name', 'monthly_rent', 'styled_status')
    inlines = [PaymentInline]
    
    # --- PRIVACY & ACCESS LOGIC ---
    
    def has_module_permission(self, request):
        # 1. Collins (Superuser) stays out of the business data
        if request.user.is_superuser:
            return False
        # 2. Joan must be 'Active' to see her houses
        return request.user.is_active

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs.none() # Double layer privacy
        return qs.filter(landlord=request.user)

    def styled_status(self, obj):
        color = "#ff3b30" if obj.balance > 0 else "#34c759"
        text = f"OWING: {obj.balance}" if obj.balance > 0 else "CLEARED"
        return format_html(
            '<div style="background:{}; color:white; padding:5px 12px; border-radius:50px; '
            'font-weight:bold; display:inline-block; font-size:11px;">{}</div>', color, text
        )

@admin.register(TenantProfile)
class TenantProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'unit', 'phone')

    def has_module_permission(self, request):
        # Collins can't see specific tenants, only the Landlords who pay him
        if request.user.is_superuser: return False
        return request.user.is_active

    def get_queryset(self, request):
        if request.user.is_superuser: return TenantProfile.objects.none()
        return super().get_queryset(request).filter(unit__landlord=request.user)