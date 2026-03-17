from django.contrib import admin
from .models import PetrolPump


@admin.register(PetrolPump)
class PetrolPumpAdmin(admin.ModelAdmin):

    list_display = [
        'id',
        'state',
        'address',
        'area_code',
        'phone_number',
        'created'
    ]

    search_fields = [
        'address',
        'area_code',
        'state__name'
    ]

    list_filter = ['state', 'created']