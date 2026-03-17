import json
import requests
import polyline

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from petrol.models import PetrolPump
from geopy.distance import geodesic

BUFFER = 0.02  # ~2 km buffer around route


def get_coordinates(city):
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": city, "format": "json", "limit": 1}
    headers = {"User-Agent": "petrol-app"}
    res = requests.get(url, params=params, headers=headers, timeout=10)
    data = res.json()
    if not data:
        raise Exception(f"Location not found: {city}")
    return float(data[0]["lat"]), float(data[0]["lon"])


def get_route_polyline(src_lat, src_lng, dst_lat, dst_lng):
    url = f"http://router.project-osrm.org/route/v1/driving/{src_lng},{src_lat};{dst_lng},{dst_lat}"
    params = {"overview": "full", "geometries": "polyline"}
    res = requests.get(url, params=params, timeout=10)
    data = res.json()
    geometry = data["routes"][0]["geometry"]
    distance = data["routes"][0]["distance"] / 1000
    print('geometry:',geometry)
    print('distance', distance)
    return geometry, distance





def find_nearby_pumps(route_points):
    # Compute bounding box
    lats = [p[0] for p in route_points]
    lngs = [p[1] for p in route_points]
    min_lat, max_lat = min(lats) - BUFFER, max(lats) + BUFFER
    min_lng, max_lng = min(lngs) - BUFFER, max(lngs) + BUFFER

    # Filter pumps in bounding box first
    pumps = PetrolPump.objects.filter(
        latitude__gte=min_lat, latitude__lte=max_lat,
        longitude__gte=min_lng, longitude__lte=max_lng
    )

    nearby = []
    for pump in pumps:
        pump_loc = (pump.latitude, pump.longitude)
        for point in route_points:
            if geodesic(pump_loc, point).km <= 1:
                nearby.append({
                    "id": pump.id,
                    "name": pump.name,
                    "latitude": pump.latitude,
                    "longitude": pump.longitude,
                    "address": pump.address,
                    "phone": pump.phone_number
                })
                break
    print('nearby: ',nearby)
    return nearby


@csrf_exempt
def find_pumps_on_route(request):
    try:
        body = json.loads(request.body)
        src_name, dst_name = body["source"], body["destination"]

        src_lat, src_lng = get_coordinates(src_name)
        dst_lat, dst_lng = get_coordinates(dst_name)

        geometry, distance = get_route_polyline(src_lat, src_lng, dst_lat, dst_lng)
        route_points = polyline.decode(geometry)[::15]  # reduce points

        pumps = find_nearby_pumps(route_points)

        print('pumps: ', pumps)

        return JsonResponse({
            "source": src_name,
            "destination": dst_name,
            "distance_km": round(distance, 2),
            "pumps": pumps
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
