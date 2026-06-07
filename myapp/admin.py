from django.contrib import admin
from .models import AadhaarUser,Prescription,FamilyConnection,ALogin

@admin.register(AadhaarUser)
class AadhaarUserAdmin(admin.ModelAdmin):
    list_display = ('aadhaar_number', 'name', 'email', 'mobile_number', 'marital_status')
    search_fields = ('aadhaar_number', 'name', 'email', 'mobile_number')
    list_filter = ('marital_status',)

admin.site.register(Prescription)
admin.site.register(FamilyConnection)

admin.site.register(ALogin)