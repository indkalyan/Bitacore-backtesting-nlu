"""
Handles loading and caching of market data stored in Parquet format.
"""
from pathlib import Path
from typing import Dict, Optional
import pandas as pd

from app.config import settings


class DataLoader:
    """
    Data format:
    - Index: Dates (market close dates)
    - Columns: Security IDs (strings)
    - Values: Metric values for each security on each date
    """
    
    def __init__(self, data_dir: Path = None):
        self.data_dir = Path(data_dir) if data_dir else settings.DATA_DIR
        self._cache: Dict[str, pd.DataFrame] = {}
    
    def load_data(self, data_field: str, use_cache: bool = True) -> pd.DataFrame:
        """
        Args:
            data_field: Identifier for the data field (e.g., 'market_capitalization')
            use_cache: Whether to use cached data if available
        Returns:
            DataFrame with dates as index and security IDs as columns
        """
        if not data_field:
            raise ValueError("data_field cannot be empty")
        
        data_field = data_field.strip().lower()
        if use_cache and data_field in self._cache:
            return self._cache[data_field]
        file_path = self.data_dir / f"{data_field}.parquet"
        
        if not file_path.exists():
            raise FileNotFoundError(
                f"Data file not found: {file_path}. "
                f"Available fields: {self.list_available_fields()}"
            )
        
        df = pd.read_parquet(file_path)
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)
        # Sort by date for consistent behavior
        df = df.sort_index()
        if use_cache:
            self._cache[data_field] = df
        return df
    
    def list_available_fields(self) -> list:
        if not self.data_dir.exists():
            return []
        
        return [
            f.stem for f in self.data_dir.glob("*.parquet")
        ]
    
    def clear_cache(self):
        self._cache.clear()
    
    def get_date_range(self, data_field: str) -> tuple:
        df = self.load_data(data_field)
        return df.index.min().date(), df.index.max().date()
    
    def get_security_ids(self, data_field: str) -> list:
        df = self.load_data(data_field)
        return list(df.columns)


# Global data loader instance (can be overridden in tests)
_data_loader: Optional[DataLoader] = None

def get_data_loader() -> DataLoader:
    global _data_loader
    if _data_loader is None:
        _data_loader = DataLoader()
    return _data_loader

def set_data_loader(loader: DataLoader):
    global _data_loader
    _data_loader = loader
