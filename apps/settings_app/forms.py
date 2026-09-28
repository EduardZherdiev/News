from django import forms

from .models import SiteSettings


class SiteSettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = ("background_color", "text_color", "base_font_size")
        widgets = {
            "background_color": forms.TextInput(attrs={"type": "color"}),
            "text_color": forms.TextInput(attrs={"type": "color"}),
            "base_font_size": forms.NumberInput(attrs={"min": 12, "max": 24}),
        }
