import pytest
from django.urls import reverse
@pytest.mark.django_db
def test_registration(client):
 response=client.post(reverse("users:register"),{"username":"new","password1":"A-strong-password-123","password2":"A-strong-password-123"})
 assert response.status_code==302
