import pytest
from .factories import user,material
@pytest.fixture
def user_factory(db): return user
@pytest.fixture
def material_factory(db): return material
