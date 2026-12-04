from django.contrib import admin

from .models import SavedEvent

# Register your models here.

@admin.register(SavedEvent)
class SavedEventAdmin(admin.ModelAdmin):
    list_display = ['name', 'venue_name', 'venue_city', 'local_date', 'saved_at']
    search_fields = ['name', 'venue_name', 'venue_city', 'notes']
