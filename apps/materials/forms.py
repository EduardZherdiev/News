from django import forms
from .models import Material
class MaterialForm(forms.ModelForm):
 class Meta: model=Material; fields=["material_type","title","excerpt","body","status","access_level","category","tags","image"]
