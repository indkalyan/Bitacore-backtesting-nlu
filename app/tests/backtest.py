import pytest
from fastapi.testclient import TestClient
from pathlib import Path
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
        securities = [str(i) for i in range(100)]
        dates = pd.date_range("2024-01-01", "2025-01-22")
        # Create market_capitalization data
        np.random.seed(42)
        data = np.random.uniform(1, 100, size=(len(dates), len(securities)))
        df = pd.DataFrame(data, index=dates, columns=securities)
        df.to_parquet(path / "market_capitalization.parquet")
        # Create volume data
        data = np.random.uniform(1000, 10000, size=(len(dates), len(securities)))
        df = pd.DataFrame(data, index=dates, columns=securities)
        df.to_parquet(path / "volume.parquet")

        yield path


@pytest.fixture
def client(temp_data_dir):
    data_loader = DataLoader(data_dir=temp_data_dir)
    set_data_loader(data_loader)

    with TestClient(app) as client:
        yield client


class TestBacktestEndpoint:
    def test_basic_backtest_request(self, client):
        payload = {
            "calendar_rules": {
                "rule_type": "Quarterly",
                "initial_date": "2024-06-01"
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

        assert response.status_code == 200
        data = response.json()

        assert "execution_time_seconds" in data
        assert "weights" in data
        assert isinstance(data["weights"], dict)

    def test_backtest_correct_qe_dates(self, client):
        payload = {
            "calendar_rules": {
                "rule_type": "Quarterly",
                "initial_date": "2024-06-01"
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
        data = response.json()
        # Should have Q2, Q3, Q4 2024
        expected_dates = ["2024-06-30", "2024-09-30", "2024-12-31"]
        for d in expected_dates:
            assert d in data["weights"]

    def test_backtest_correct_weights_sum_to_1(self, client):
        payload = {
            "calendar_rules": {
                "rule_type": "Quarterly",
                "initial_date": "2024-01-01"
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
        data = response.json()

        for date_weights in data["weights"].values():
            total = sum(date_weights.values())
            assert abs(total - 1.0) < 1e-9

    def test_backtest_correct_noof_securities_selected(self, client):
        n_securities = 25
        payload = {
            "calendar_rules": {
                "rule_type": "Quarterly",
                "initial_date": "2024-10-01"
            },
            "portfolio_creation": {
                "filter_type": "TopN",
                "n": n_securities,
                "data_field": "market_capitalization"
            },
            "weighting": {
                "weighting_type": "Equal"
            }
        }

        response = client.post("/backtest", json=payload)
        data = response.json()

        for date_weights in data["weights"].values():
            assert len(date_weights) == n_securities

    def test_backtest_different_data_fields(self, client):
        for field in ["market_capitalization", "volume"]:
            payload = {
                "calendar_rules": {
                    "rule_type": "Quarterly",
                    "initial_date": "2024-10-01"
                },
                "portfolio_creation": {
                    "filter_type": "TopN",
                    "n": 10,
                    "data_field": field
                },
                "weighting": {
                    "weighting_type": "Equal"
                }
            }

            response = client.post("/backtest", json=payload)
            assert response.status_code == 200

    def test_backtest_invalid_data_field(self, client):
        payload = {
            "calendar_rules": {
                "rule_type": "Quarterly",
                "initial_date": "2024-01-01"
            },
            "portfolio_creation": {
                "filter_type": "TopN",
                "n": 10,
                "data_field": "nonexistent_field"
            },
            "weighting": {
                "weighting_type": "Equal"
            }
        }

        response = client.post("/backtest", json=payload)
        assert response.status_code == 400

    def test_backtest_invalid_n(self, client):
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

    def test_backtest_execution_time_returned(self, client):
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
