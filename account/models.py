from django.db import models
from django.contrib.auth.models import User, AbstractUser,BaseUserManager

# Create your models here.
class UserManager(BaseUserManager):

    def create_user(self, email, full_name, password=None, **extra_fields):

        if not email:
            raise ValueError("Users must have an email")
        email = self.normalize_email(email)
        user = self.model(
            email=email,
            full_name=full_name,
            **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, full_name, password=None, **extra_fields):

        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, full_name, password, **extra_fields)


class CustomUser(AbstractUser):

  username = None
  email = models.EmailField(unique=True)
  phone = models.CharField(max_length=15)

  full_name = models.CharField(max_length=255)
  is_email_verified = models.BooleanField(default=False)

  email_otp = models.CharField(max_length=6, null=True, blank=True)
  profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
  is_active = models.BooleanField(default=True)

  is_staff = models.BooleanField(default=False)
  created_at = models.DateTimeField(auto_now_add=True)

  objects=UserManager()

  USERNAME_FIELD = "email"
  REQUIRED_FIELDS = ["phone", "full_name"]

  def __str__(self):
    return self.full_name


