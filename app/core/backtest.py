"""
Main backtesting engine that orchestrates the backtest workflow.
1. Generate revision dates using calendar rules
2. For each date: filter securities using portfolio rules
and calculate weights using weighting method
"""
import time
from datetime import date
from typing import Dict, Tuple
import pandas as pd

from app.models.requests import BacktestRequest
from app.core.calendar import generate_revision_dates
from app.core.portfolio import create_portfolio_filter
from app.core.weighting import create_weighting_method
from app.services.data_loader import DataLoader


class BacktestEngine:
    """
    Coordinates calendar generation, portfolio filtering, and weighting
    across all revision dates.
    """
    
    def __init__(self, data_loader: DataLoader):
        self.data_loader = data_loader

    def run(self, request: BacktestRequest) -> Tuple[Dict[str, Dict[str, float]], float]:
        """
        Execute the full backtest.
        Args:
            request: BacktestRequest with calendar, portfolio, and weighting config
        Returns:
            Tuple of (weights_dict, execution_time_seconds)
            - weights_dict: {date_str: {security_id: weight}}
            - execution_time_seconds: Duration of the backtest
        """
        start_time = time.perf_counter()
        
        # Step 1: Generate revision dates
        revision_dates = generate_revision_dates(request.calendar_rules)
        if not revision_dates:
            return {}, time.perf_counter() - start_time
        
        # Step 2: Load the data field needed for filtering
        data_field = request.portfolio_creation.data_field
        data_df = self.data_loader.load_data(data_field)

        # Step 3: Create filter and weighting instances
        portfolio_filter = create_portfolio_filter(request.portfolio_creation)
        weighting_method = create_weighting_method(request.weighting)
        
        # Step 4: Process each revision date
        weights_by_date: Dict[str, Dict[str, float]] = {}
        for rev_date in revision_dates:
            date_data = self._get_data_for_date(data_df, rev_date)
            
            if date_data is None or date_data.empty:
                continue
            
            selected_securities = portfolio_filter.filter_securities(date_data, rev_date)
            
            if not selected_securities:
                continue
            
            weights = weighting_method.calculate_weights(selected_securities)
            
            # Store with date as string key
            date_str = rev_date.isoformat()
            weights_by_date[date_str] = weights
        
        execution_time = time.perf_counter() - start_time
        return weights_by_date, execution_time
    
    def _get_data_for_date(self, data_df: pd.DataFrame, target_date: date) -> pd.Series:
        """
        Get data for a specific date from the dataframe.
        If exact date not available, uses the most recent prior date.
        Args:
            data_df: DataFrame with dates as index, securities as columns
            target_date: The target revision date
        Returns:
            Series with security values for the date, or None if no data
        """
        # Convert target_date to pandas Timestamp for comparison
        target_ts = pd.Timestamp(target_date)
        
        # Check if exact date exists
        if target_ts in data_df.index:
            return data_df.loc[target_ts]
        
        # Find the most recent date before target
        available_dates = data_df.index[data_df.index <= target_ts]
        
        if len(available_dates) == 0:
            return None
        
        nearest_date = available_dates[-1]  # Last (most recent) date
        return data_df.loc[nearest_date]


def run_backtest(request: BacktestRequest, data_loader: DataLoader) -> Tuple[Dict, float]:
    engine = BacktestEngine(data_loader)
    return engine.run(request)
