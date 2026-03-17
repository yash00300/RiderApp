from django import forms
from .models import CustomUser
import re
from django.core.exceptions import ValidationError

class UserRegisterForm(forms.Form):

    email = forms.EmailField(
        label="Email",
        max_length=255,
        widget=forms.EmailInput(attrs={
            "class": "w-full border border-gray-300 rounded-lg p-2 shadow-sm focus:ring-2 focus:ring-indigo-400 focus:outline-none",
            "placeholder": "Enter your email"
        })
    )

    full_name = forms.CharField(
        label="Full Name",
        max_length=255,
        widget=forms.TextInput(attrs={
            "class": "w-full border border-gray-300 rounded-lg p-2 shadow-sm focus:ring-2 focus:ring-indigo-400 focus:outline-none",
            "placeholder": "Enter your full name"
        })
    )

    phone = forms.CharField(
        label="Phone Number",
        max_length=15,
        widget=forms.TextInput(attrs={
            "class": "w-full border border-gray-300 rounded-lg p-2 shadow-sm focus:ring-2 focus:ring-indigo-400 focus:outline-none",
            "placeholder": "Enter your phone number"
        })
    )

    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={
            "class": "w-full border border-gray-300 rounded-lg p-2 shadow-sm focus:ring-2 focus:ring-indigo-400 focus:outline-none",
            "placeholder": "Enter your password"
        })
    )

    confirm_password = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={
            "class": "w-full border border-gray-300 rounded-lg p-2 shadow-sm focus:ring-2 focus:ring-indigo-400 focus:outline-none",
            "placeholder": "Confirm your password"
        })
    )

    def clean_email(self):
        email = self.cleaned_data.get("email")

        if not (email.endswith(".com") or email.endswith(".in")):
            raise forms.ValidationError("Email must end with .com or .in")

        return email

    def clean_phone(self):
        phone = self.cleaned_data.get("phone")

        if not phone.isdigit():
            raise forms.ValidationError("Phone must contain only numbers")

        return phone

    def clean_password(self):
        password = self.cleaned_data.get("password")

        if (
            len(password) < 8
            or not re.search(r"[A-Z]", password)
            or not re.search(r"[a-z]", password)
            or not re.search(r"[0-9]", password)
            or not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password)
        ):
            raise forms.ValidationError(
                "Password must contain uppercase, lowercase, number, and special character."
            )

        return password
    
    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error("confirm_password", "Passwords do not match")

        return cleaned_data



class VerifiOTP(forms.Form):
    otp = forms.CharField(
        label="Enter OTP",
        max_length=6,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control otp-input',
            'placeholder': 'Enter 6 digit OTP',
            'maxlength': '6',
            'autocomplete': 'off'
        })
    )

    def clean_otp(self):
        otp = self.cleaned_data.get('otp')

        if not otp.isdigit():
            raise forms.ValidationError("OTP must contain only numbers")

        if len(otp) != 6:
            raise forms.ValidationError("OTP must be 6 digits")

        return otp


class Loginform(forms.Form):
    email = forms.EmailField(
        label="Email",
        max_length=255,
        required=True,
        widget=forms.EmailInput(attrs={
            "class": "w-full border border-gray-300 rounded-lg p-2 shadow-sm focus:ring-2 focus:ring-indigo-400 focus:outline-none",
            "placeholder": "Enter your email"
        })
    )

    password = forms.CharField(
        label="Password",
        required=True,
        widget=forms.PasswordInput(attrs={
            "class": "w-full border border-gray-300 rounded-lg p-2 shadow-sm focus:ring-2 focus:ring-indigo-400 focus:outline-none",
            "placeholder": "Enter your password"
        })
    )

    def clean_email(self):
        email = self.cleaned_data.get("email")

        if not CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError("Email is not registered.")

        return email
    
    def clean_password(self):
        password = self.cleaned_data.get("password")

        if (
            len(password) < 8
            or not re.search(r"[A-Z]", password)
            or not re.search(r"[a-z]", password)
            or not re.search(r"[0-9]", password)
            or not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password)
        ):
            raise forms.ValidationError(
                "Password must contain uppercase, lowercase, number, and special character."
            )

        return password
    

class ProfileUpdateForm(forms.Form):
    phone = forms.CharField(
        max_length=15,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'mt-1 block w-full border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500',
            'placeholder': 'Enter your phone number'
        })
    )
    profile_picture = forms.ImageField(
        required=False,
        widget=forms.ClearableFileInput(attrs={
            'class': 'border rounded p-2',
            'accept': 'image/*'
        })
    )

    def clean_phone(self):
        phone = self.cleaned_data.get("phone")

        if not phone.isdigit():
            raise forms.ValidationError("Phone must contain only numbers")

        return phone

    


