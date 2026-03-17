import json
import requests
import polyline

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render
from django.conf import settings

from route.models import RouteSearch
from petrol.models import PetrolPump

from geopy.distance import geodesic


# -------------------------------------------------
# GET COORDINATES FROM ORS GEOCODING
# -------------------------------------------------
def get_coordinates(place):

    url = "https://api.openrouteservice.org/geocode/search"

    headers = {
        "Authorization": settings.ORS_API_KEY
    }

    params = {
        "text": place,
        "boundary.country": "IN",
        "size": 1
    }

    response = requests.get(url, headers=headers, params=params, timeout=10)

    data = response.json()

    if "features" not in data or len(data["features"]) == 0:
        raise Exception(f"Location not found: {place}")

    coords = data["features"][0]["geometry"]["coordinates"]

    return coords[1], coords[0]  # lat, lng


# -------------------------------------------------
# ROUTE SEARCH API
# -------------------------------------------------
@csrf_exempt
def search_route(request):

    if request.method != "POST":
        return JsonResponse({"error": "POST request required"}, status=400)

    try:

        body = json.loads(request.body)

        source_name = body.get("source_name")
        destination_name = body.get("destination_name")

        if not source_name or not destination_name:
            return JsonResponse({"error": "Source and destination required"}, status=400)

        # -----------------------------------------
        # GET COORDINATES
        # -----------------------------------------

        source_lat, source_lng = get_coordinates(source_name)
        dest_lat, dest_lng = get_coordinates(destination_name)

        # -----------------------------------------
        # CALL ORS ROUTE API
        # -----------------------------------------

        url = "https://api.openrouteservice.org/v2/directions/driving-car"

        headers = {
            "Authorization": settings.ORS_API_KEY,
            "Content-Type": "application/json"
        }

        payload = {
            "coordinates": [
                [source_lng, source_lat],
                [dest_lng, dest_lat]
            ]
        }

        response = requests.post(url, json=payload, headers=headers, timeout=15)

        route_data = response.json()

        if "routes" not in route_data:
            return JsonResponse({"error": "Route not found"}, status=400)

        geometry = route_data["routes"][0]["geometry"]

        distance = route_data["routes"][0]["summary"]["distance"] / 1000

        # -----------------------------------------
        # SAVE ROUTE HISTORY
        # -----------------------------------------

        route = RouteSearch.objects.create(
            user=request.user if request.user.is_authenticated else None,
            source_name=source_name,
            source_latitude=source_lat,
            source_longitude=source_lng,
            destination_name=destination_name,
            destination_latitude=dest_lat,
            destination_longitude=dest_lng,
            distance=distance,
            polyline=geometry
        )

        # -----------------------------------------
        # DECODE POLYLINE
        # -----------------------------------------

        try:
            route_points = polyline.decode(geometry)
        except:
            return JsonResponse({"error": "Polyline decode failed"}, status=500)

        # reduce points for performance
        route_points = route_points[::10]

        # -----------------------------------------
        # FIND PUMPS NEAR ROUTE
        # -----------------------------------------

        pumps = PetrolPump.objects.exclude(latitude=None).exclude(longitude=None)

        nearby_pumps = []
        added_pumps = set()

        for pump in pumps:

            pump_location = (pump.latitude, pump.longitude)

            for point in route_points:

                distance_km = geodesic(pump_location, point).km

                if distance_km <= 2:

                    if pump.id not in added_pumps:

                        nearby_pumps.append({
                            "id": pump.id,
                            "name": pump.name,
                            "latitude": pump.latitude,
                            "longitude": pump.longitude,
                            "address": pump.address,
                            "phone": pump.phone_number
                        })

                        added_pumps.add(pump.id)

                    break

        # -----------------------------------------
        # RETURN RESULT
        # -----------------------------------------

        return JsonResponse({
            "route_id": route.id,
            "distance_km": round(distance, 2),
            "polyline": geometry,
            "pumps": nearby_pumps
        })

    except Exception as e:

        return JsonResponse({
            "error": str(e)
        }, status=500)


# -------------------------------------------------
# ROUTE PAGE TEMPLATE
# -------------------------------------------------
def route_page(request):

    return render(request, "route/search_route.html")
