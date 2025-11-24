import pytest
from fastapi.testclient import TestClient
from pathlib import Path
from unittest.mock import patch, MagicMock
import tempfile
import pandas as pd
import numpy as np

from app.main import app
from app.services.data_loader import DataLoader, set_data_loader

@pytest.fixture
def temp_data_dir():
    """Create temporary directory with test data."""
    with tempfile.TemporaryDirectory() as tmpdir:
        path = Path(tmpdir)

        # Generate test data
        securities = [str(i) for i in range(100)]
        dates = pd.date_range("2022-01-01", "2025-01-22")

        # Create data files
        for field in ["market_capitalization", "volume", "adtv_3_month", "prices"]:
            np.random.seed(42)
            data = np.random.uniform(1, 100, size=(len(dates), len(securities)))
            df = pd.DataFrame(data, index=dates, columns=securities)
            df.to_parquet(path / f"{field}.parquet")

        yield path


@pytest.fixture
def client(temp_data_dir):
    data_loader = DataLoader(data_dir=temp_data_dir)
    set_data_loader(data_loader)

    with TestClient(app) as client:
        yield client


class TestPromptEndpoint:
    def test_prompt_endpoint_returns_interpreted_request(self, client):
        """Test that interpreted request is returned."""
        with patch('app.services.llm_parser.settings') as mock_settings:
            mock_settings.LLM_API_KEY = ""

            payload = {"prompt": "backtest top 30 by market_capitalization"}

            response = client.post("/backtest-prompt", json=payload)
            data = response.json()

            assert "interpreted_request" in data
            interpreted = data["interpreted_request"]

            assert "calendar_rules" in interpreted
            assert "portfolio_creation" in interpreted
            assert "weighting" in interpreted

    def test_prompt_endpoint_empty_prompt(self, client):
        """Test validation for empty prompt."""
        payload = {"prompt": ""}

        response = client.post("/backtest-prompt", json=payload)

        assert response.status_code == 422  # Validation error

    def test_prompt_endpoint_missing_prompt(self, client):
        """Test validation for missing prompt field."""
        payload = {}

        response = client.post("/backtest-prompt", json=payload)

        assert response.status_code == 422

    def test_prompt_endpoint_various_prompts(self, client):
        """Test endpoint with various prompt formats."""
        with patch('app.services.llm_parser.settings') as mock_settings:
            mock_settings.LLM_API_KEY = ""

            prompts = [
                "Run a backtest starting from 2023-01-01",
                "Run a backtest using the top 50 securities based on market_capitalization",
                "Run a backtest starting from 2022-06-01 with the top 100 securities by volume",
                "backtest top 25 market_cap",
            ]

            for prompt in prompts:
                response = client.post("/backtest-prompt", json={"prompt": prompt})
                assert response.status_code == 200, f"Failed for prompt: {prompt}"

    def test_prompt_endpoint_weights_valid(self, client):
        """Test that returned weights are valid."""
        with patch('app.services.llm_parser.settings') as mock_settings:
            mock_settings.LLM_API_KEY = ""

            payload = {"prompt": "Run backtest from 2024-10-01 top 15"}

            response = client.post("/backtest-prompt", json=payload)
            data = response.json()

            # Verify weights sum to 1.0
            for date_weights in data["weights"].values():
                total = sum(date_weights.values())
                assert abs(total - 1.0) < 1e-9


# =============================================================================
# Integration Tests with Mocked LLM
# =============================================================================

class TestPromptEndpointWithMockedLLM:
    """Integration tests with mocked LLM responses."""

    def test_full_flow_with_mocked_llm(self, client, temp_data_dir):
        """Test complete flow with mocked LLM."""
        mock_response = MagicMock()
        mock_response.content = [MagicMock(
            text='{"initial_date": "2024-01-01", "n": 10, "data_field": "market_capitalization"}'
        )]

        with patch('app.services.llm_parser.settings') as mock_settings:
            mock_settings.LLM_API_KEY = "test-key"
            mock_settings.LLM_MODEL = "claude-sonnet-4-20250514"

            with patch('llm.Llm') as mock_llm:
                mock_client = MagicMock()
                mock_client.messages.create.return_value = mock_response
                mock_llm.return_value = mock_client

                payload = {"prompt": "backtest from January 2024 top 10 by market cap"}

                response = client.post("/backtest-prompt", json=payload)

                assert response.status_code == 200
                data = response.json()

                # Verify the interpreted request
                interpreted = data["interpreted_request"]
                assert interpreted["calendar_rules"]["initial_date"] == "2024-01-01"
                assert interpreted["portfolio_creation"]["n"] == 10
