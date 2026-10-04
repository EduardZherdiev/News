import pytest
from django.urls import reverse

from apps.settings_app.models import SiteSettings


@pytest.mark.django_db
def test_staff_can_choose_theme_presets_and_save_site_settings(client, user_factory):
    admin = user_factory(username="theme-admin", is_staff=True)
    client.force_login(admin)

    response = client.get(reverse("settings_app:site-settings"))

    assert response.status_code == 200
    assert "Стандартні теми" in response.content.decode()
    assert "Темна тема" in response.content.decode()

    response = client.post(
        reverse("settings_app:site-settings"),
        {
            "background_color": "#121820",
            "text_color": "#edf2f7",
            "accent_color": "#ff9a83",
            "primary_color": "#0b1220",
            "font_family": "dm_sans",
            "base_font_size": 16,
        },
    )

    assert response.status_code == 302
    settings_obj = SiteSettings.objects.get(singleton_key="default")
    assert settings_obj.background_color == "#121820"
    assert settings_obj.primary_color == "#0b1220"
    assert settings_obj.updated_by == admin
