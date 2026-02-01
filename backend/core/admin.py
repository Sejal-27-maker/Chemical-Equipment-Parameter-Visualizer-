from django.contrib import admin
from .models import UploadSession, EquipmentData


@admin.register(UploadSession)
class UploadSessionAdmin(admin.ModelAdmin):
    list_display = ['filename', 'user', 'uploaded_at', 'total_count']
    list_filter = ['uploaded_at', 'user']
    search_fields = ['filename']


@admin.register(EquipmentData)
class EquipmentDataAdmin(admin.ModelAdmin):
    list_display = ['equipment_name', 'equipment_type', 'flowrate', 'pressure', 'temperature', 'session']
    list_filter = ['equipment_type', 'session']
    search_fields = ['equipment_name']
