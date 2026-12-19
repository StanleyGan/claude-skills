import importlib
from collections.abc import Iterator

import pytest

from my_package import config


@pytest.fixture
def reload_config(monkeypatch: pytest.MonkeyPatch) -> Iterator[pytest.MonkeyPatch]:
    """Yield monkeypatch for env changes, then restore the env and reload config from it."""
    yield monkeypatch
    monkeypatch.undo()
    importlib.reload(config)


def test_numeric_settings_are_positive() -> None:
    assert config.MAX_RETRIES > 0
    assert config.REQUEST_TIMEOUT_SECONDS > 0
    assert config.PAGE_SIZE > 0


def test_env_overrides_default(reload_config: pytest.MonkeyPatch) -> None:
    reload_config.setenv("MAX_RETRIES", "7")
    assert importlib.reload(config).MAX_RETRIES == 7
