import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client


class TestBacktestEndpoint:
    def test_backtest_invalid_n(self, client):
        """Test validation for invalid n value."""
        payload = {
            "calendar_rules": {
                "rule_type": "Quarterly",
                "initial_date": "2024-01-01"
            },
            "portfolio_creation": {
                "filter_type": "TopN",
                "n": -5,  # Invalid
                "data_field": "market_capitalization"
            },
            "weighting": {
                "weighting_type": "Equal"
            }
        }

        response = client.post("/backtest", json=payload)
        assert response.status_code == 422  # Validation error

    def test_backtest_invalid_date_format(self, client):
        """Test validation for invalid date format."""
        payload = {
            "calendar_rules": {
                "rule_type": "Quarterly",
                "initial_date": "01-01-2024"  # Wrong format
            },
            "portfolio_creation": {
                "filter_type": "TopN",
                "n": 10,
                "data_field": "market_capitalization"
            },
            "weighting": {
                "weighting_type": "Equal"
            }
        }

        response = client.post("/backtest", json=payload)
        assert response.status_code == 422

    def test_backtest_missing_fields(self, client):
        """Test validation for missing required fields."""
        payload = {
            "calendar_rules": {
                "rule_type": "Quarterly",
                "initial_date": "2024-01-01"
            }
            # Missing portfolio_creation and weighting
        }

        response = client.post("/backtest", json=payload)
        assert response.status_code == 422

    def test_backtest_execution_time(self, client):
        """Test that execution time is returned."""
        payload = {
            "calendar_rules": {
                "rule_type": "Quarterly",
                "initial_date": "2024-01-01"
            },
            "portfolio_creation": {
                "filter_type": "TopN",
                "n": 50,
                "data_field": "market_capitalization"
            },
            "weighting": {
                "weighting_type": "Equal"
            }
        }

        response = client.post("/backtest", json=payload)
        data = response.json()

        assert data["execution_time_seconds"] >= 0
        assert isinstance(data["execution_time_seconds"], float)


class TestHealthEndpoint:
    """Tests for /health endpoint."""

    def test_health_check(self, client):
        """Test health check returns status."""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "available_data_fields" in data


class TestRootEndpoint:
    """Tests for root endpoint."""

    def test_root_info(self, client):
        """Test root endpoint returns API info."""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "endpoints" in data
