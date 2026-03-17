from django.contrib import admin
from .models import State, FuelPrice

# Register your models here.


@admin.register(State)
class StateAdmin(admin.ModelAdmin):

    list_display = ['id', 'name']

    search_fields = ['name']


@admin.register(FuelPrice)
class FuelPriceAdmin(admin.ModelAdmin):

    list_display = [
        'id',
        'state',
        'petrol_price',
        'diesel_price',
        'updated_at'
    ]

    search_fields = ['state__name']

    list_filter = ['updated_at']