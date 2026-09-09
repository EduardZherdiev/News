import pytest
from apps.materials.search import SearchService
from tests.factories import material
@pytest.mark.django_db
def test_search_fields():
 m=material(title="City roads"); assert SearchService.search("roads").filter(pk=m.pk).exists()
