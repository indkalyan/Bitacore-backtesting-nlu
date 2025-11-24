import pytest

from app.core.weighting import (
    EqualWeightMethod,
    calculate_portfolio_weights
)
from app.models.requests import (
    EqualWeighting
)


class TestEqualWeighting:
    def test_equal_weight_basic(self):
        method = EqualWeightMethod()
        securities = ["1", "2", "3", "4"]
        weights = method.calculate_weights(securities)

        assert len(weights) == 4
        assert all(w == pytest.approx(0.25) for w in weights.values())
        assert sum(weights.values()) == pytest.approx(1.0)

    def test_equal_weight_single(self):
        method = EqualWeightMethod()
        securities = ["1"]
        weights = method.calculate_weights(securities)
        assert weights == {"1": 1.0}

    def test_equal_weight_empty(self):
        """Test with empty list."""
        method = EqualWeightMethod()
        weights = method.calculate_weights([])
        assert weights == {}

    def test_equal_weight_odd_number(self):
        method = EqualWeightMethod()
        securities = ["1", "2", "3"]
        weights = method.calculate_weights(securities)
        assert sum(weights.values()) == pytest.approx(1.0)

    def test_calculate_portfolio_weights_convenience(self):
        rule = EqualWeighting(weighting_type="Equal")
        securities = ["1", "2"]
        weights = calculate_portfolio_weights(rule, securities)
        assert weights == {"1": 0.5, "2": 0.5}
