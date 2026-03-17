from django.core.management.base import BaseCommand
from location.models import State

class Command(BaseCommand):
    help = "Create all Indian states"

    def handle(self, *args, **kwargs):

        states = [
            "Andhra Pradesh",
            "Arunachal Pradesh",
            "Assam",
            "Bihar",
            "Chhattisgarh",
            "Goa",
            "Gujarat",
            "Haryana",
            "Himachal Pradesh",
            "Jharkhand",
            "Karnataka",
            "Kerala",
            "Madhya Pradesh",
            "Maharashtra",
            "Manipur",
            "Meghalaya",
            "Mizoram",
            "Nagaland",
            "Odisha",
            "Punjab",
            "Rajasthan",
            "Sikkim",
            "Tamil Nadu",
            "Telangana",
            "Tripura",
            "Uttar Pradesh",
            "Uttarakhand",
            "West Bengal"
        ]

        for state in states:
            State.objects.get_or_create(name=state)

        self.stdout.write(self.style.SUCCESS("All Indian states created successfully"))