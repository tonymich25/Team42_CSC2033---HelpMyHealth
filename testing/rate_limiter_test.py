"""
    rate_limiter_test.py

    Provides tests for the rate limiter.
"""

import os
import pytest
from flask.testing import FlaskClient
from config import app
from freezegun import freeze_time
import datetime

os.environ["DEFAULT_LIMITS"] = "20 per minute; 500 per day"


@pytest.fixture
def rate_limit_client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


def simulate_login(rate_limit_client: FlaskClient):
    return rate_limit_client.post("/login", data={"username": "test", "password": "test"})


def test_login_rate_limit_daily(rate_limit_client: FlaskClient):
    with freeze_time("2025-05-07 00:00:00") as frozen_time:
        for i in range(500):
            response = simulate_login(rate_limit_client)
            assert response.status_code != 429, f"Request {i + 1} should not be rate limited"

            if (i + 1) % 20 == 0:
                # Advance 1 minute to avoid triggering per-minute limit
                frozen_time.tick(delta=datetime.timedelta(minutes=1))

        # 501st request should be blocked
        response = simulate_login(rate_limit_client)
        assert response.status_code == 429
        assert b"Rate limit exceeded" in response.data or b"Too Many Requests" in response.data

        # Advance time by one day
        frozen_time.move_to(datetime.datetime(2025, 5, 8, 0, 1, 0))

        # Should work again
        response = simulate_login(rate_limit_client)
        assert response.status_code != 429
