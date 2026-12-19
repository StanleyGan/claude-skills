import importlib

import pytest

from my_package import config


def test_numeric_settings_are_positive() -> None:
    assert config.MAX_RETRIES > 0
    assert config.REQUEST_TIMEOUT_SECONDS > 0
    assert config.PAGE_SIZE > 0


def test_env_overrides_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MAX_RETRIES", "7")
    reloaded = importlib.reload(config)
    assert reloaded.MAX_RETRIES == 7
    monkeypatch.delenv("MAX_RETRIES")
    importlib.reload(config)
