from django import forms
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from .models import CustomUser
class RegistrationForm(UserCreationForm):
    email=forms.EmailField(required=False)
    class Meta: model=CustomUser; fields=("username","email","password1","password2")

class ProfileForm(forms.ModelForm):
    class Meta:
        model=CustomUser
        fields=("username","email","first_name","last_name")
        labels={"username":"Нікнейм","email":"Email","first_name":"Ім'я","last_name":"Прізвище"}
        widgets={field: forms.TextInput(attrs={"autocomplete":"off"}) for field in ("username","email","first_name","last_name")}

class ThemeForm(forms.ModelForm):
    class Meta:
        model=CustomUser
        fields=("theme",)
        labels={"theme":"Тема оформлення"}
