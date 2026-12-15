from django import forms
from .models import Product

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            "name",
            "barcode",
            "brand",
            "category",
            "description",
            "image_url",
            "purchase_price",
            "selling_price",
            "stock",
            "unit",
        ]

        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "barcode": forms.TextInput(attrs={"class": "form-control"}),
            "brand": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3
            }),
            "image_url": forms.URLInput(attrs={"class": "form-control"}),
            "purchase_price": forms.NumberInput(attrs={
                "class": "form-control", "min": "0"
            }),
            "selling_price": forms.NumberInput(attrs={
                "class": "form-control", "min": "0"
            }),
            "stock": forms.NumberInput(attrs={
                "class": "form-control", "min": "0"
            }),
            "unit": forms.TextInput(attrs={"class": "form-control"}),
        }
