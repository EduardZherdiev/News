from django import forms

from .models import SiteSettings


class SiteSettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = ("theme_mode", "background_color", "text_color", "accent_color", "primary_color", "font_family", "base_font_size")
        widgets = {
            "theme_mode": forms.HiddenInput(),
            "background_color": forms.TextInput(attrs={"type": "color"}),
            "text_color": forms.TextInput(attrs={"type": "color"}),
            "accent_color": forms.TextInput(attrs={"type": "color"}),
            "primary_color": forms.TextInput(attrs={"type": "color"}),
            "font_family": forms.Select(),
            "base_font_size": forms.NumberInput(attrs={"min": 12, "max": 24}),
        }
