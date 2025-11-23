"""
Portfolio creation filters for selecting securities.
Each filter takes data and configuration, returning selected security IDs.
"""
from abc import ABC, abstractmethod
from datetime import date
from typing import List
import pandas as pd
import numpy as np

from app.models.requests import TopNFilter, PortfolioFilter


class BasePortfolioFilter(ABC):

    @abstractmethod
    def filter_securities(self, data: pd.Series, target_date: date) -> List[str]:
        pass


class TopNSecuritiesFilter(BasePortfolioFilter):

    
    def __init__(self, rule: TopNFilter):
        self.n = rule.n
        self.data_field = rule.data_field
    
    def filter_securities(self, data: pd.Series, target_date: date) -> List[str]:
        """
        Select top N securities with highest values.
        """
        valid_data = data.dropna()
        if len(valid_data) == 0:
            return []
        # Use nlargest for efficient top-N selection (vectorized)
        n_to_select = min(self.n, len(valid_data))
        top_securities = valid_data.nlargest(n_to_select)
        return [str(sec_id) for sec_id in top_securities.index]


def create_portfolio_filter(rule: PortfolioFilter) -> BasePortfolioFilter:
    if isinstance(rule, TopNFilter):
        return TopNSecuritiesFilter(rule)
    
    # Extensibility: Add more filter types here
    # elif isinstance(rule, ThresholdFilter):
    #     return ThresholdSecuritiesFilter(rule)
    
    raise ValueError(f"Unsupported portfolio filter type: {type(rule).__name__}")


def filter_securities_for_date(
    rule: PortfolioFilter,
    data: pd.Series,
    target_date: date
) -> List[str]:
    filter_instance = create_portfolio_filter(rule)
    return filter_instance.filter_securities(data, target_date)
