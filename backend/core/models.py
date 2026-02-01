from django.db import models
from django.contrib.auth.models import User


class UploadSession(models.Model):
    """Represents a single CSV upload session."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='upload_sessions')
    filename = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    total_count = models.IntegerField(default=0)
    avg_flowrate = models.FloatField(default=0.0)
    avg_pressure = models.FloatField(default=0.0)
    avg_temperature = models.FloatField(default=0.0)
    type_distribution = models.JSONField(default=dict)  # {"Pump": 5, "Reactor": 3, ...}

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.filename} - {self.uploaded_at.strftime('%Y-%m-%d %H:%M')}"


class EquipmentData(models.Model):
    """Individual equipment record from CSV."""
    session = models.ForeignKey(UploadSession, on_delete=models.CASCADE, related_name='equipment_data')
    equipment_name = models.CharField(max_length=255)
    equipment_type = models.CharField(max_length=100)
    flowrate = models.FloatField()
    pressure = models.FloatField()
    temperature = models.FloatField()

    class Meta:
        ordering = ['equipment_name']

    def __str__(self):
        return f"{self.equipment_name} ({self.equipment_type})"
