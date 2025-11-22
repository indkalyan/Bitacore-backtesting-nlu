
from datetime import date
from typing import Annotated, Literal, Union
from pydantic import BaseModel, Field, field_validator


class QuarterlyCalendarRule(BaseModel):

    rule_type: Literal["Quarterly"] = "Quarterly"
    initial_date: date = Field(..., description="Start date for generating quarterly dates")
    
    @field_validator("initial_date", mode="before")
    @classmethod
    def parse_date(cls, v):
        if isinstance(v, str):
            return date.fromisoformat(v)
        return v


CalendarRule = Annotated[
    Union[QuarterlyCalendarRule],  # Add more rules here as needed
    Field(discriminator="rule_type")
]


class TopNFilter(BaseModel):

    filter_type: Literal["TopN"] = "TopN"
    n: int = Field(..., gt=0, description="Number of top securities to select")
    data_field: str = Field(..., description="Data field identifier (parquet file name)")
    
    @field_validator("data_field")
    @classmethod
    def validate_data_field(cls, v):
        if not v or not v.strip():
            raise ValueError("data_field cannot be empty")
        return v.strip().lower()


PortfolioFilter = Annotated[
    Union[TopNFilter],  # Add more filters here as needed
    Field(discriminator="filter_type")
]



class EqualWeighting(BaseModel):

    weighting_type: Literal["Equal"] = "Equal"


WeightingMethod = Annotated[
    Union[EqualWeighting],  # Add more methods here as needed
    Field(discriminator="weighting_type")
]

class BacktestRequest(BaseModel):

    calendar_rules: CalendarRule = Field(
        ..., 
        description="Rules for generating revision dates"
    )
    portfolio_creation: PortfolioFilter = Field(
        ..., 
        description="Filter rules for selecting securities"
    )
    weighting: WeightingMethod = Field(
        ..., 
        description="Method for assigning weights to securities"
    )
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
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
            ]
        }
    }


class PromptRequest(BaseModel):

    prompt: str = Field(
        ..., 
        min_length=1,
        description="Natural language description of the backtest"
    )
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {"prompt": "Run a backtest starting from 2023-01-01"},
            ]
        }
    }
