"""
Calendar rule implementations for generating revision dates.
Each calendar rule takes configuration and returns a list of dates
when the portfolio should be reviewed/rebalanced.
"""
from abc import ABC, abstractmethod
from datetime import date
from typing import List
import pandas as pd

from app.models.requests import QuarterlyCalendarRule, CalendarRule
from app.config import settings


class BaseCalendarGenerator(ABC):
    @abstractmethod
    def generate_dates(self) -> List[date]:
        pass


class QuarterlyCalendarGenerator(BaseCalendarGenerator):
    """
    Generate dates at the close of every quarter.
    Quarters end on: March 31, June 30, September 30, December 31
    """
    def __init__(self, rule: QuarterlyCalendarRule, end_date: str = None):
        self.initial_date = rule.initial_date
        self.end_date = date.fromisoformat(end_date or settings.DEFAULT_END_DATE)
    
    def generate_dates(self) -> List[date]:
        # 'QE' is quarter-end frequency (was 'Q' in older pandas)
        try:
            freq = 'QE'  # pandas >= 2.2
            quarter_ends = pd.date_range(
                start=self.initial_date,
                end=self.end_date,
                freq=freq
            )
        except ValueError:
            freq = 'Q'  # pandas < 2.2 fallback
            quarter_ends = pd.date_range(
                start=self.initial_date,
                end=self.end_date,
                freq=freq
            )

        return [d.date() for d in quarter_ends]


def create_calendar_generator(rule: CalendarRule, end_date: str = None) -> BaseCalendarGenerator:

    if isinstance(rule, QuarterlyCalendarRule):
        return QuarterlyCalendarGenerator(rule, end_date)
    
    # Extensibility: Add more rule types here
    # elif isinstance(rule, MonthlyCalendarRule):
    #     return MonthlyCalendarGenerator(rule, end_date)
    
    raise ValueError(f"Unsupported calendar rule type: {type(rule).__name__}")


def generate_revision_dates(rule: CalendarRule, end_date: str = None) -> List[date]:
    generator = create_calendar_generator(rule, end_date)
    return generator.generate_dates()
