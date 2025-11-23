"""
All weights for a single date must sum to 1.0 (100%).
"""
from abc import ABC, abstractmethod
from typing import Dict, List

from app.models.requests import EqualWeighting, WeightingMethod


class BaseWeightingMethod(ABC):
    @abstractmethod
    def calculate_weights(self, security_ids: List[str]) -> Dict[str, float]:
        pass


class EqualWeightMethod(BaseWeightingMethod):
    """
    Assign equal weight to all securities: weight = 1/n.
    Example: 4 securities each get 0.25 weight.
    """
    
    def calculate_weights(self, security_ids: List[str]) -> Dict[str, float]:
        if not security_ids:
            return {}
        n = len(security_ids)
        weight = 1.0 / n
        # Use numpy for any rounding considerations
        # Ensure weights sum exactly to 1.0
        weights = {sec_id: weight for sec_id in security_ids}
        # Adjust last weight to ensure sum is exactly 1.0 (handles floating point)
        if weights:
            total = sum(weights.values())
            if abs(total - 1.0) > 1e-10:
                last_id = security_ids[-1]
                weights[last_id] += (1.0 - total)
        return weights


def create_weighting_method(rule: WeightingMethod) -> BaseWeightingMethod:
    if isinstance(rule, EqualWeighting):
        return EqualWeightMethod()
    
    # Extensibility: Add more weighting methods here
    # elif isinstance(rule, MarketCapWeighting):
    #     return MarketCapWeightMethod(rule)
    
    raise ValueError(f"Unsupported weighting method: {type(rule).__name__}")


def calculate_portfolio_weights(
    rule: WeightingMethod,
    security_ids: List[str]
) -> Dict[str, float]:
    method = create_weighting_method(rule)
    return method.calculate_weights(security_ids)
