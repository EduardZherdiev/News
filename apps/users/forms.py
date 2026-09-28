from django import forms
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from .models import CustomUser
class RegistrationForm(UserCreationForm):
    email=forms.EmailField(required=False)
    class Meta: model=CustomUser; fields=("username","email","password1","password2")

class ProfileForm(forms.ModelForm):
    class Meta:
        model=CustomUser
        fields=("username",)
        labels={"username":"Нікнейм"}
        widgets={"username":forms.TextInput(attrs={"autocomplete":"username"})}
