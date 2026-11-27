from django.contrib import admin
from .models import Appointment

@admin.register(Appointment)
class AppointmentAdminPersonalized(admin.ModelAdmin):
    pass

# Register your models here.
