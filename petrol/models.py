from django.db import models
from location.models import State


class PetrolPump(models.Model):

    state = models.ForeignKey(
        State,
        on_delete=models.CASCADE,
        related_name="petrol_pumps"
    )

    longitude = models.FloatField()
    latitude = models.FloatField()

    address = models.CharField(max_length=255)
    area_code = models.CharField(max_length=10)

    name = models. CharField(max_length= 255, null= True, blank=True)
    phone_number = models.CharField(max_length=15, null=True, blank=True)

    timing = models.CharField(
        max_length=100,
        help_text="Example: 6:00 AM - 10:00 PM or 24 Hours"
    )

    url = models.URLField(null=True, blank=True)

    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.address} ({self.state.name})"