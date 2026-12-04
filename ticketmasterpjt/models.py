from django.db import models

# Create your models here.

class SavedEvent(models.Model):
    event_id = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=300)
    venue_name = models.CharField(max_length=300, blank=True)
    venue_city = models.CharField(max_length=100, blank=True)
    venue_state = models.CharField(max_length=100, blank=True)
    venue_address = models.CharField(max_length=300, blank=True)
    local_date = models.DateField(null=True, blank=True)
    local_time = models.TimeField(null=True, blank=True)
    image_url = models.URLField(max_length=1000, blank=True)
    ticket_url = models.URLField(max_length=1000, blank=True)
    notes = models.TextField(blank=True, max_length=1000)
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['local_date', 'local_time']

    def __str__(self):
        return self.name
