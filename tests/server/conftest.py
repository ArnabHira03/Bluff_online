import random

import pytest
from fastapi.testclient import TestClient

from bluff.server import RoomManager, create_app
from server_helpers import FakeClock, Harness


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def manager(clock):
    return RoomManager(clock=clock, rng=random.Random(2024))


@pytest.fixture
def app(manager):
    return create_app(manager)


@pytest.fixture
def client(app):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def harness(client, manager, clock):
    helper = Harness(client, manager, clock)
    yield helper
    helper.close_all()
