import pytest
from datetime import date
import pandas as pd
import numpy as np


from app.core.portfolio import (
    TopNSecuritiesFilter,
    filter_securities_for_date
)

from app.models.requests import (
    TopNFilter,
)


class TestTopNFilter:
    @pytest.fixture
    def sample_data(self):
        """Create sample data series."""
        return pd.Series({
            "1": 100.0,
            "2": 50.0,
            "3": 75.0,
            "4": 200.0,
            "5": 25.0,
            "6": 150.0
        })

    def test_top_n_basic(self, sample_data):
        """Test basic top N selection."""
        rule = TopNFilter(filter_type="TopN", n=3, data_field="test")
        filter_obj = TopNSecuritiesFilter(rule)

        result = filter_obj.filter_securities(sample_data, date(2024, 1, 1))

        # Top 3 by value: 4 (200), 6 (150), 1 (100)
        assert len(result) == 3
        assert "4" in result  # 200
        assert "6" in result  # 150
        assert "1" in result  # 100

    def test_top_n_with_nan(self):
        """Test handling of NaN values."""
        data = pd.Series({
            "1": 100.0,
            "2": np.nan,
            "3": 75.0,
            "4": np.nan,
            "5": 50.0
        })
        rule = TopNFilter(filter_type="TopN", n=3, data_field="test")
        filter_obj = TopNSecuritiesFilter(rule)

        result = filter_obj.filter_securities(data, date(2024, 1, 1))

        # Should exclude NaN and return top 3 valid
        assert len(result) == 3
        assert "2" not in result
        assert "4" not in result

    def test_top_n_exceeds_available(self, sample_data):
        """Test when N exceeds available securities."""
        rule = TopNFilter(filter_type="TopN", n=100, data_field="test")
        filter_obj = TopNSecuritiesFilter(rule)

        result = filter_obj.filter_securities(sample_data, date(2024, 1, 1))

        # Should return all available
        assert len(result) == 6

    def test_top_n_empty_data(self):
        """Test with empty data."""
        data = pd.Series(dtype=float)
        rule = TopNFilter(filter_type="TopN", n=5, data_field="test")
        filter_obj = TopNSecuritiesFilter(rule)

        result = filter_obj.filter_securities(data, date(2024, 1, 1))

        assert result == []

    def test_filter_securities_for_date_convenience(self, sample_data):
        """Test convenience function."""
        rule = TopNFilter(filter_type="TopN", n=2, data_field="test")

        result = filter_securities_for_date(rule, sample_data, date(2024, 1, 1))

        assert len(result) == 2