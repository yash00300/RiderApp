from django.contrib import admin
from .models import Vehicle
# Register your models here.

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):

    list_display = [
        'id',
        'user',
        'vehicle_type',
        'fuel_type',
        'mileage',
        'fuel_capacity',
        'total_distance_travel'
    ]

    search_fields = ['user__email']

    list_filter = ['vehicle_type', 'fuel_type']