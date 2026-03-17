from django.db import models


from django.db import models

class State(models.Model):

    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class FuelPrice(models.Model):

    state = models.ForeignKey(
        State,
        on_delete=models.CASCADE,
        related_name="fuel_prices"
    )

    petrol_price = models.FloatField()
    diesel_price = models.FloatField()

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.state.name} Fuel Price"