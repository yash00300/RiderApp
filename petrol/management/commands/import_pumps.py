import csv
import os
from django.conf import settings
from django.core.management.base import BaseCommand
from petrol.models import PetrolPump
from location.models import State

class Command(BaseCommand):

    def handle(self, *args, **kwargs):

        state = State.objects.first()

        file_path = os.path.join(
            settings.BASE_DIR,
            "petrol",
            "data",
            "indian_oil_fuel_stations.csv"
        )

        with open(file_path, newline='', encoding='utf-8') as file:

            reader = csv.reader(file)
            next(reader)  # skip header

            for row in reader:

                latitude = float(row[1])
                longitude = float(row[2])

                PetrolPump.objects.create(
                    state=state,
                    name=row[3],
                    latitude=latitude,
                    longitude=longitude,
                    address=row[4],
                    area_code=row[5],
                    phone_number=row[6],
                    timing=row[7],
                    url=row[8]
                )

        self.stdout.write(self.style.SUCCESS("Petrol pumps imported successfully"))