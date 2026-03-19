import json
import requests
import polyline

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render

from petrol.models import PetrolPump
from geopy.distance import geodesic

BUFFER = 0.02  # ~2km


# ----------------------------
# GET COORDINATES
# ----------------------------
def get_coordinates(city):
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": city, "format": "json", "limit": 1}
    headers = {"User-Agent": "petrol-app"}

    res = requests.get(url, params=params, headers=headers, timeout=10)
    data = res.json()

    if not data:
        raise Exception(f"Location not found: {city}")

    return float(data[0]["lat"]), float(data[0]["lon"])


# ----------------------------
# GET ROUTE (OSRM)
# ----------------------------
def get_route_polyline(src_lat, src_lng, dst_lat, dst_lng):
    url = f"http://router.project-osrm.org/route/v1/driving/{src_lng},{src_lat};{dst_lng},{dst_lat}"
    params = {"overview": "full", "geometries": "polyline"}

    res = requests.get(url, params=params, timeout=10)
    data = res.json()

    geometry = data["routes"][0]["geometry"]
    distance = data["routes"][0]["distance"] / 1000

    return geometry, distance


# ----------------------------
# FIND PUMPS (OPTIMIZED)
# ----------------------------
def find_nearby_pumps(route_points):
    lats = [p[0] for p in route_points]
    lngs = [p[1] for p in route_points]

    min_lat, max_lat = min(lats) - BUFFER, max(lats) + BUFFER
    min_lng, max_lng = min(lngs) - BUFFER, max(lngs) + BUFFER

    pumps = PetrolPump.objects.filter(
        latitude__gte=min_lat, latitude__lte=max_lat,
        longitude__gte=min_lng, longitude__lte=max_lng
    ).only("id", "name", "latitude", "longitude", "address")

    nearby = []

    for pump in pumps:
        pump_loc = (pump.latitude, pump.longitude)

        min_dist = float("inf")

        for point in route_points:
            d = geodesic(pump_loc, point).km
            if d < min_dist:
                min_dist = d

            if d <= 1:  # within 1km
                nearby.append({
                    "id": pump.id,
                    "name": pump.name,
                    "latitude": pump.latitude,
                    "longitude": pump.longitude,
                    "address": pump.address,
                    "distance_km": round(min_dist, 2)
                })
                break

    return nearby[:500]  # limit for performance


# ----------------------------
# MAIN API
# ----------------------------
@csrf_exempt
def find_pumps_on_route(request):
    print('\n\n\n urls body')
    try:
        body = json.loads(request.body)

        src_name = body.get("source_name")
        dst_name = body.get("destination_name")

        if not src_name or not dst_name:
            return JsonResponse({"error": "Missing fields"}, status=400)

        print("STEP 1")

        src_lat, src_lng = get_coordinates(src_name)
        print("STEP 2")

        dst_lat, dst_lng = get_coordinates(dst_name)
        print("STEP 3")

        geometry, distance = get_route_polyline(src_lat, src_lng, dst_lat, dst_lng)
        print("STEP 4")
        route_points = polyline.decode(geometry)[::20]

        # Pumps
        pumps = find_nearby_pumps(route_points)

        # Save Route
        from route.models import RouteSearch

        RouteSearch.objects.create(
            user=request.user if request.user.is_authenticated else None,
            source_name=src_name,
            source_latitude=src_lat,
            source_longitude=src_lng,
            destination_name=dst_name,
            destination_latitude=dst_lat,
            destination_longitude=dst_lng,
            distance=round(distance, 2),
            polyline=geometry
        )

        return JsonResponse({
            "source": src_name,
            "destination": dst_name,
            "distance_km": round(distance, 2),
            "polyline": geometry,
            "pumps": pumps
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


# ----------------------------
# PAGE
# ----------------------------
def route_page(request):
    return render(request, "petrol/route.html")