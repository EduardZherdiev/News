import pytest
from apps.materials.search import SearchService
from tests.factories import material
@pytest.mark.django_db
def test_search_fields():
 m=material(title="City roads"); assert SearchService.search("roads").filter(pk=m.pk).exists()
@pytest.mark.django_db
def test_search_does_not_scan_material_body():
 m=material(title="Visible title",slug="body-only",body="hidden body phrase")
 assert not SearchService.search("hidden body phrase").filter(pk=m.pk).exists()


@pytest.mark.django_db
@pytest.mark.parametrize("query", ["", "   ", "roads,", "news!"])
def test_invalid_search_queries_return_no_results(query):
 material(title="City roads")
 assert not SearchService.search(query).exists()
