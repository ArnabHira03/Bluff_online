import random

import pytest

from engine_helpers import CardFactory


@pytest.fixture
def factory():
    return CardFactory()


@pytest.fixture
def rng():
    return random.Random(1234)
