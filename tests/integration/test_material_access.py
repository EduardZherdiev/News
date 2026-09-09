import pytest
from django.urls import reverse
from tests.factories import material
@pytest.mark.django_db
def test_guest_sees_published_not_draft(client):
 published=material(slug="published",title="Публічна")
 material(slug="draft",title="Чернетка",status="draft")
 assert client.get(reverse("materials:detail",kwargs={"slug":published.slug})).status_code==200
 assert client.get(reverse("materials:detail",kwargs={"slug":"draft"})).status_code==404
