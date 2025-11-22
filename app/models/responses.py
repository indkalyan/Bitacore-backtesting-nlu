
from typing import Dict, Optional
from pydantic import BaseModel, Field


class BacktestResponse(BaseModel):

    execution_time_seconds: float = Field(
        ..., 
        description="Duration of the backtest process in seconds"
    )
    weights: Dict[str, Dict[str, float]] = Field(
        ...,
        description="Nested dict: revision_date -> security_id -> weight"
    )
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "execution_time_seconds": 0.125,
                    "weights": {
                        "2024-06-30": {
                            "1": 0.02,
                            "2": 0.02,
                            "3": 0.02
                        },
                        "2024-09-30": {
                            "5": 0.02,
                            "10": 0.02,
                            "15": 0.02
                        }
                    }
                }
            ]
        }
    }


class PromptResponse(BaseModel):

    execution_time_seconds: float = Field(
        ..., 
        description="Duration of the backtest process in seconds"
    )
    weights: Dict[str, Dict[str, float]] = Field(
        ...,
        description="Nested dict: revision_date -> security_id -> weight"
    )
    interpreted_request: Optional[Dict] = Field(
        None,
        description="The structured JSON request derived from the prompt"
    )


class ErrorResponse(BaseModel):
    """Standard error response."""
    detail: str = Field(..., description="Error message")
    error_type: str = Field(default="BacktestError", description="Type of error")
