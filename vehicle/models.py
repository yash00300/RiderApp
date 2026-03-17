from django.db import models
from account.models import CustomUser
# Create your models here.
class Vehicle(models.Model):

    class VehicleType(models.TextChoices):
        TWO_WHEELER = "two_wheeler", "Two Wheeler"
        FOUR_WHEELER = "four_wheeler", "Four Wheeler"

    class FuelType(models.TextChoices):
        PETROL = "petrol", "Petrol"
        DIESEL = "diesel", "Diesel"
        CNG = "cng", "CNG"

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='vehicles')

    vehicle_type = models.CharField(
        max_length=20,
        choices=VehicleType.choices
    )

    fuel_type = models.CharField(
        max_length=10,
        choices=FuelType.choices,
        default=FuelType.PETROL
    )

    mileage = models.PositiveIntegerField(null=True, blank=True)
    fuel_capacity = models.PositiveIntegerField(null=True, blank=True)
    total_distance_travel = models.PositiveIntegerField(null=True, blank=True, default=0)


    def __str__(self):
      return f"{self.user.email} - {self.vehicle_type}"