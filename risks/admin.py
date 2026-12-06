from django.contrib import admin

# Register your models here.
from .models import (
    Tenant,
    Department,
    RiskCategory,
    Control,
    Process,
    Risk,
    UserProfile,
)

admin.site.register(Tenant)
admin.site.register(Department)
admin.site.register(RiskCategory)
admin.site.register(Control)
admin.site.register(Process)
admin.site.register(Risk)
admin.site.register(UserProfile)