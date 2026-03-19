from django.urls import path
from . import views

urlpatterns = [
    path('route/', views.route_page, name='route-page'),
    path('find-route-pumps/', views.find_pumps_on_route, name='find_pumps_on_route'),
]