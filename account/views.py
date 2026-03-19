from django.shortcuts import render, redirect, get_object_or_404
from . forms import UserRegisterForm, VerifiOTP,Loginform, ProfileUpdateForm
from django.contrib.auth import login
from . models import CustomUser
from django.contrib import messages
from django.core.mail import send_mail
from .utils import generate_otp, verify_otp
from django.conf import settings
from django.core.exceptions import ValidationError
from django.contrib.auth import authenticate
from django.contrib.auth import login as auth_login, logout
from django.contrib.auth.decorators import login_required



# Create your views here.

def register(request):
  form = UserRegisterForm()
  if request.method == "POST":

    form = UserRegisterForm(request.POST)

    if form.is_valid():

      email = form.cleaned_data.get('email')
      phone = form.cleaned_data.get('phone')
      password = form.cleaned_data.get('password')
      full_name = form.cleaned_data.get('full_name')
      
      try:
        user = CustomUser.objects.create_user(email=email, phone=phone, password=password, full_name= full_name)
      except ValidationError as e:
          messages.error(request, f'Error: {e}')
          return render(request, 'register.html')
      if email == 'yash.swami@skedgroup.in':
        user.is_staff = True
        user.is_superuser = True
        user.save()
      else:
        user.is_staff = False
        user.is_superuser = False
        user.save()

      #Now generate otp.
      email_otp = generate_otp()
      user.email_otp = email_otp
      user.save()

      send_mail(
              'Email Verification OTP',
              f'Your OTP for email verification is: {email_otp}',
              settings.EMAIL_HOST_USER,
              [email],
              fail_silently=False,
          )
      return redirect('verify_otp', user_id=user.id)

  return render(request, 'account/register.html', {'form':form})

def verify_otp(request, user_id):

  user = CustomUser.objects.get(id=user_id)
  form = VerifiOTP()

  if request.method == 'POST':

    form = VerifiOTP(request.POST)
    if form.is_valid():

      otp = form.cleaned_data.get('otp')

      user = CustomUser.objects.get(id=user_id)
      email_otp = user.email_otp

      if email_otp == otp:
        user.is_email_verified = True
        user.email_otp = None
        user.save()
        auth_login(request, user)
        return redirect('login')
      else:
        return render(request, 'account/verify_otp.html', {'error': 'Invalid OTP'})

  return render(request, 'account/verify_otp.html', {"form":form})


def login(request,):
  form = Loginform()

  if request.method == 'POST':
    form = Loginform(request.POST)
    if form.is_valid():
      email = form.cleaned_data.get('email')
      password = form.cleaned_data.get('password')

      try:
        user_obj = CustomUser.objects.get(email=email)
      except CustomUser.DoesNotExist:
        form.add_error('email', "Email not registered")
      else:
        user = authenticate(email=email, password=password)
        print('\n\n\n\n',user)
        
        if user is not None:
          auth_login(request, user)
          return redirect('home') 
        else:
          form.add_error("password", "Incorrect password")


  return render(request, 'account/login.html', {'form': form})

def logout_view(request):
  logout(request)
  return redirect('login')

@login_required(login_url='login')
def updateview(request):
    user = request.user

    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES) # userd to handle meadia files 
        if form.is_valid():
            user.phone = form.cleaned_data['phone']
            if form.cleaned_data.get('profile_picture'):
                user.profile_picture = form.cleaned_data['profile_picture']
            user.save()
            return redirect('update_profile')  # redirect to same page
    else:
        form = ProfileUpdateForm(initial={'phone': user.phone})

    return render(request, 'account/profile.html', {'form': form, 'user': user})


@login_required(login_url='login')  #redirect when user is not logged in
def home(request):
  return render(request, 'account/home.html')
