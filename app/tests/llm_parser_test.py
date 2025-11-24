import pytest
from fastapi.testclient import TestClient
from pathlib import Path
from unittest.mock import patch, MagicMock
import tempfile
import pandas as pd
import numpy as np

from app.main import app
from app.services.data_loader import DataLoader, set_data_loader
from app.services.llm_parser import (
    LLMPromptParser,
    DEFAULTS
)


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

class TestLLMParser:
    """Tests for LLM-based parser with mocked API calls."""

    @pytest.fixture
    def mock_llm_response(self):
        """Create mock LLM response."""

        def _mock(content):
            mock_message = MagicMock()
            mock_message.content = [MagicMock(text=content)]
            return mock_message

        return _mock

    def test_llm_parser_date_only(self, mock_llm_response):
        with patch.object(LLMPromptParser, 'client', create=True) as mock_client:
            mock_client.messages.create.return_value = mock_llm_response(
                '{"initial_date": "2023-05-15", "n": null, "data_field": null}'
            )

            parser = LLMPromptParser(api_key="test-key")
            parser._client = mock_client

            result = parser.parse_prompt("Run backtest from 2023-05-15")

            assert result.calendar_rules.initial_date.isoformat() == "2023-05-15"
            assert result.portfolio_creation.n == DEFAULTS["n"]

    def test_llm_parser_full_response(self, mock_llm_response):
        with patch.object(LLMPromptParser, 'client', create=True) as mock_client:
            mock_client.messages.create.return_value = mock_llm_response(
                '{"initial_date": "2022-06-01", "n": 100, "data_field": "volume"}'
            )

            parser = LLMPromptParser(api_key="test-key")
            parser._client = mock_client

            result = parser.parse_prompt("test prompt")

            assert result.calendar_rules.initial_date.isoformat() == "2022-06-01"
            assert result.portfolio_creation.n == 100
            assert result.portfolio_creation.data_field == "volume"

    def test_llm_parser_handles_extra_text(self, mock_llm_response):
        with patch.object(LLMPromptParser, 'client', create=True) as mock_client:
            mock_client.messages.create.return_value = mock_llm_response(
                'Here is the result: {"initial_date": "2023-01-01", "n": 50, "data_field": "market_capitalization"}'
            )

            parser = LLMPromptParser(api_key="test-key")
            parser._client = mock_client

            result = parser.parse_prompt("test prompt")

            assert result.portfolio_creation.n == 50

    def test_llm_parser_normalizes_data_fields(self):
        parser = LLMPromptParser(api_key="test-key")

        assert parser._normalize_data_field("market_cap") == "market_capitalization"
        assert parser._normalize_data_field("vol") == "volume"
        assert parser._normalize_data_field("adtv") == "adtv_3_month"
        assert parser._normalize_data_field("price") == "prices"
        assert parser._normalize_data_field("unknown") == "unknown"

