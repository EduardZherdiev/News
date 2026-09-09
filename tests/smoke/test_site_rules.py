import pytest
@pytest.mark.django_db
def test_public_site_rules(client):
 response=client.get("/site-rules/")
 assert response.status_code==200
 assert "Правила" in response.content.decode("utf-8")
