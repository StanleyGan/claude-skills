"""Shared fixtures. The network guard makes any unit test that opens a socket fail loudly."""

import socket

import pytest


@pytest.fixture(autouse=True)
def _block_network(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> None:
    """Fail unit tests that try to reach the network. Integration tests are exempt."""
    if request.node.get_closest_marker("integration"):
        return

    def guard(*args: object, **kwargs: object) -> None:
        raise RuntimeError("Network access in a unit test. Mock the client or mark the test @pytest.mark.integration.")

    monkeypatch.setattr(socket.socket, "connect", guard)
    monkeypatch.setattr(socket, "getaddrinfo", guard)
