from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Category, Product


class RegisterForm(UserCreationForm):
    """Form registrasi akun baru"""
    first_name = forms.CharField(
        max_length=30, required=False, label='Nama Depan',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama depan'})
    )
    last_name = forms.CharField(
        max_length=30, required=False, label='Nama Belakang',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama belakang'})
    )
    email = forms.EmailField(
        required=False, label='Email',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'contoh@email.com'})
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Masukkan username'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Buat password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Ulangi password'})


class CategoryForm(forms.ModelForm):
    """Form untuk tambah/edit kategori"""

    class Meta:
        model = Category
        fields = ["name", "description"]
        widgets = {
            "name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Masukkan nama kategori"}
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Deskripsi kategori (opsional)",
                }
            ),
        }


class ProductForm(forms.ModelForm):
    """Form untuk tambah/edit produk"""

    class Meta:
        model = Product
        fields = [
            "category",
            "name",
            "price",
            "stock",
            "description",
            "is_active",
        ]
        widgets = {
            "category": forms.Select(attrs={"class": "form-select"}),
            "name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Masukkan nama produk"}
            ),
            "price": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Masukkan harga",
                    "min": "0",
                }
            ),
            "stock": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Jumlah stok",
                    "min": "0",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Deskripsi produk (opsional)",
                }
            ),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
