from django.urls import path
from . import views

urlpatterns = [

    path("find-route-pumps/", views.find_pumps_on_route),

]