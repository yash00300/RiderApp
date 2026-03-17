from django.contrib import admin
from .models import RouteSearch

# Register your models here.
@admin.register(RouteSearch)
class RouteSearchAdmin(admin.ModelAdmin):

    list_display = [
        'id',
        'user',
        'source_name',
        'destination_name',
        'distance',
        'created_at'
    ]

    search_fields = [
        'user__email',
        'source_name',
        'destination_name'
    ]

    list_filter = ['created_at']