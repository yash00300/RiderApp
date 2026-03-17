from django.urls import path
from . import views




urlpatterns = [
    path('register/', views.register, name='register'),
    path('verify_otp/<int:user_id>/', views.verify_otp, name='verify_otp'),
    path('login/',views.login,name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.updateview, name= 'update_profile'),
    path('', views.home, name='home'),
]
