from django import forms
from .models import Product

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'category','price', 'description', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'w-full border p-2 rounded'}),
            'category': forms.Select(attrs={'class': 'w-full border p-2 rounded'}),
            'description': forms.Textarea(attrs={'class': 'w-full border p-2 rounded', 'rows': 3}),
            'price': forms.NumberInput(attrs={'class': 'w-full border p-2 rounded'}),
            'image': forms.ClearableFileInput(attrs={'class': 'w-full border p-2 rounded'}),
        }



class CheckoutForm(forms.Form):
    address = forms.CharField(max_length=200)
    phone = forms.CharField(max_length=200)