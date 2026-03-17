from django.contrib import admin
from . models import CustomUser

# Register your models here.

@admin.register(CustomUser)
class CustomAdmin(admin.ModelAdmin):
  list_display = ['id', 'email', 'full_name', 'phone', 'created_at']
  search_fields = ['email', 'full_name', 'phone']
  list_filter = ['is_staff', 'is_superuser', 'created_at']

