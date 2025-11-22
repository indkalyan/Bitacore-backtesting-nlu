import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client


class TestPromptEndpoint:

    def test_prompt_endpoint_with_rule_based(self, client):
        payload = {"prompt": "Run a backtest starting from 2024-06-01 with top 20 by volume"}

        response = client.post("/prompt", json=payload)

        assert response.status_code == 200
        data = response.json()

        assert "execution_time_seconds" in data
        assert "weights" in data
        assert "interpreted_request" in data




    def test_prompt_endpoint_returns_interpreted_request(self, client):
        payload = {"prompt": "backtest top 30 by market_capitalization"}

        response = client.post("/prompt", json=payload)
        data = response.json()

        assert "interpreted_request" in data
        interpreted = data["interpreted_request"]

        assert "calendar_rules" in interpreted
        assert "portfolio_creation" in interpreted
        assert "weighting" in interpreted


    def test_prompt_endpoint_empty_prompt(self, client):
        """Test validation for empty prompt."""
        payload = {"prompt": ""}

        response = client.post("/prompt", json=payload)

        assert response.status_code == 422  # Validation error

    def test_prompt_endpoint_missing_prompt(self, client):
        """Test validation for missing prompt field."""
        payload = {}

        response = client.post("/prompt", json=payload)

        assert response.status_code == 422

    def test_prompt_endpoint_various_prompts(self, client):
        prompts = [
            "Run a backtest starting from 2023-01-01",
            "Run a backtest using the top 50 securities based on market_capitalization",
            "Run a backtest starting from 2022-06-01 with the top 100 securities by volume",
            "backtest top 25 market_cap",
        ]

        for prompt in prompts:
            response = client.post("/prompt", json={"prompt": prompt})
            assert response.status_code == 200, f"Failed for prompt: {prompt}"




    def test_prompt_endpoint_weights_valid(self, client):
        payload = {"prompt": "Run backtest from 2024-10-01 top 15"}

        response = client.post("/prompt", json=payload)
        data = response.json()

        # Verify weights sum to 1.0
        for date_weights in data["weights"].values():
            total = sum(date_weights.values())
            assert abs(total - 1.0) < 1e-9


