import pytest
from django.contrib.auth.models import Permission
from django.test import Client
from django.urls import reverse

from tests.factories import user


@pytest.mark.django_db
def test_material_editor_does_not_see_administrative_profile_links():
    editor = user(username="profile-editor", is_staff=True)
    editor.user_permissions.add(
        Permission.objects.get(codename="change_material", content_type__app_label="materials")
    )

    client = Client()
    client.force_login(editor)
    response = client.get(reverse("users:profile"))

    assert response.status_code == 200
    assert "Рейтинги матеріалів".encode() not in response.content
    assert "Модерація".encode() not in response.content
    assert "Налаштування сайту".encode() in response.content


@pytest.mark.django_db
def test_material_editor_cannot_open_administrative_dashboard():
    editor = user(username="dashboard-editor", is_staff=True)
    client = Client()
    client.force_login(editor)

    assert client.get(reverse("dashboard:index")).status_code == 403
    assert client.get(reverse("dashboard:moderation")).status_code == 403
