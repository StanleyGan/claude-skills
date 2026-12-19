from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from my_package.main import create_app
from my_package.settings import get_settings


@pytest.fixture
def client() -> Iterator[TestClient]:
    get_settings.cache_clear()
    # The with block runs the app's lifespan, so clients opened there exist in tests
    with TestClient(create_app(), raise_server_exceptions=False) as c:
        yield c
