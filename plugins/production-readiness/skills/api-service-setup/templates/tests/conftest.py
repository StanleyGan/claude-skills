import pytest
from fastapi.testclient import TestClient

from my_package.main import create_app
from my_package.settings import get_settings


@pytest.fixture
def client() -> TestClient:
    get_settings.cache_clear()
    return TestClient(create_app(), raise_server_exceptions=False)
