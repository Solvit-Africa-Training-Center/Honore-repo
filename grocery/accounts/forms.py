from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from .models import CustomUser, SellerProfile

class SignupForm(forms.Form):
    first_name = forms.CharField(max_length=255)
    last_name = forms.CharField(max_length=255)
    phone = forms.CharField(max_length=255)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if CustomUser.objects.filter(email=email).exists():
            raise ValidationError("Email already exists")
        return email
    
    def clean_username(self):
        username = self.cleaned_data.get('first_name')
        if CustomUser.objects.filter(username=username).exists():
            raise ValidationError("Username already exists")
        return username
    
    def clean(self):
        password = self.cleaned_data.get('password')
        confirm_password = self.cleaned_data.get('confirm_password')
        if password != confirm_password:
            raise ValidationError("Passwords do not match")

    def save(self):
        if not self.is_valid():
            raise ValidationError("Form data is not valid")
        return CustomUser.objects.create_user(
            username=self.cleaned_data['first_name'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name'],
            phone=self.cleaned_data['phone'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password'],
        )


class LoginForm(AuthenticationForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'input'}))


class BecomeSellerForm(forms.Form):
    store_name = forms.CharField(max_length=100)
    phone = forms.CharField(max_length=50)
    description = forms.CharField(widget=forms.Textarea, required=False)
    logo = forms.ImageField(required=False)

    def save(self, user):
        if not user or not user.is_authenticated:
            raise ValidationError("User must be authenticated")
        return SellerProfile.objects.create(
            user=user,
            store_name=self.cleaned_data['store_name'],
            phone=self.cleaned_data['phone'],
            description=self.cleaned_data.get('description', ''),
            logo=self.cleaned_data.get('logo', None)
        )

