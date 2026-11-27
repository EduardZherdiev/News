from django.db import transaction

from .models import SiteSettings


THEME_PRESETS = {
    "light": {
        "theme_mode": "light",
        "label": "Світла тема",
        "description": "Світлий фон, темний текст і теплий акцент.",
        "background_color": "#f7f8fa",
        "text_color": "#1f2937",
        "accent_color": "#ff6b4a",
        "primary_color": "#172033",
        "font_family": "dm_sans",
        "base_font_size": 16,
    },
    "dark": {
        "theme_mode": "dark",
        "label": "Темна тема",
        "description": "Темний фон, світлий текст і помаранчевий акцент.",
        "background_color": "#121820",
        "text_color": "#edf2f7",
        "accent_color": "#ff9a83",
        "primary_color": "#0b1220",
        "font_family": "dm_sans",
        "base_font_size": 16,
    },
}


@transaction.atomic
def get_settings():
    return SiteSettings.objects.get_or_create(singleton_key="default")[0]


def update_settings(user, **values):
    obj = get_settings()
    allowed = {"theme_mode", "background_color", "text_color", "accent_color", "primary_color", "font_family", "base_font_size"}
    for key, value in values.items():
        if key in allowed:
            setattr(obj, key, value)
    obj.updated_by = user
    obj.full_clean()
    obj.save()
    return obj
