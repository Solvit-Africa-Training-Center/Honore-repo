from django.db import models
from django.contrib.auth.models import AbstractUser
# Create your models here.

class CustomUser(AbstractUser):
    is_customer = models.BooleanField(default=True)
    is_seller = models.BooleanField(default=False)
    phone = models.CharField(max_length=250, blank=True, null=True)

    def __str__(self):
        return self.username

class SellerProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    store_name = models.CharField(max_length=100)
    phone = models.CharField( max_length=50)
    description = models.TextField(blank=True, null=True)
    logo = models.ImageField(upload_to='seller_logos/', blank=True, null=True)

    def __str__(self):
        return self.store_name