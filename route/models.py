from django.db import models
from account.models import CustomUser


class RouteSearch(models.Model):

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='routesearch',
        blank=True ,
        null=True
    )

    source_name = models.CharField(max_length=255)
    source_longitude = models.FloatField()
    source_latitude = models.FloatField()

    destination_name = models.CharField(max_length=255)
    destination_longitude = models.FloatField()
    destination_latitude = models.FloatField()

    distance = models.FloatField(help_text="Distance in kilometers")

    # NEW FIELD
    polyline = models.TextField(help_text="Encoded polyline from ORS",null=True,blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.full_name} : from {self.source_name} to {self.destination_name}"