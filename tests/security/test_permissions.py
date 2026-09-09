import pytest
from django.urls import reverse
@pytest.mark.django_db
def test_guest_saved_requires_login(client):
 response=client.get(reverse("saved:list"))
 assert response.status_code==302
