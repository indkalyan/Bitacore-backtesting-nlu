from contextlib import asynccontextmanager
from fastapi import FastAPI,HTTPException, Depends

from app.config import settings
from app.core.backtest import BacktestEngine
from app.models.requests import BacktestRequest, PromptRequest
from app.models.responses import BacktestResponse, PromptResponse, ErrorResponse
from app.services.data_loader import get_data_loader, DataLoader, set_data_loader
from app.services.llm_parser import get_parser


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.
    Initializes resources on startup and cleans up on shutdown.
    """
    data_loader = DataLoader()
    set_data_loader(data_loader)
    available_fields = data_loader.list_available_fields()
    if available_fields:
        print(f"Available data fields: {available_fields}")
    else:
        print(f"Warning: No data files found in {settings.DATA_DIR}")

    yield

    # Shutdown: Clean up
    data_loader.clear_cache()


app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description=settings.API_DESCRIPTION,
    lifespan=lifespan,
    responses={
        400: {"model": ErrorResponse, "description": "Bad Request"},
        500: {"model": ErrorResponse, "description": "Internal Server Error"},
    }
)


def get_backtest_engine() -> BacktestEngine:
    return BacktestEngine(get_data_loader())

@app.post(
    "/backtest",
    response_model=BacktestResponse,
    summary="Run a structured backtest",
    description="""
    Execute a backtest using a structured JSON payload.

    The payload must include:
    - **calendar_rules**: Rules for generating revision dates (e.g., Quarterly)
    - **portfolio_creation**: Filter rules for selecting securities (e.g., TopN)
    - **weighting**: Method for assigning weights (e.g., Equal)
    """,
    tags=["Backtest"]
)
async def run_backtest(
        request: BacktestRequest,
        engine: BacktestEngine = Depends(get_backtest_engine)
) -> BacktestResponse:
    try:
        print("request received -> ", request, type(request))
        weights, execution_time = engine.run(request)

        return BacktestResponse(
            execution_time_seconds=round(execution_time, 6),
            weights=weights
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Backtest failed: {str(e)}")

@app.post(
    "/prompt",
    response_model=PromptResponse,
    summary="Run a backtest from natural language",
    description="""
    Execute a backtest by interpreting a natural language prompt.    
    """,
    tags=["Backtest"]
)
async def run_backtest_from_prompt(
        request: PromptRequest,
        engine: BacktestEngine = Depends(get_backtest_engine)
) -> PromptResponse:

    try:
        parser = get_parser()
        backtest_request = parser.parse_prompt(request.prompt)
        print("backtest request ->", backtest_request, type(backtest_request))
        weights, execution_time = engine.run(backtest_request)
        return PromptResponse(
            execution_time_seconds=round(execution_time, 6),
            weights=weights,
            interpreted_request=backtest_request.model_dump()
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Backtest failed: {str(e)}")



@app.get(
    "/health",
    summary="Health check",
    tags=["System"]
)
async def health_check():
    return {
        "status": "healthy",
        "available_data_fields": "none"
    }
@app.get(
    "/",
    summary="API Information",
    tags=["System"]
)
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.API_TITLE,
        "version": settings.API_VERSION,
        "description": settings.API_DESCRIPTION,
        "endpoints": {
            "/backtest": "POST - Run backtest with structured JSON",
            "/backtest-prompt": "POST - Run backtest with natural language",
            "/health": "GET - Health check",
            "/docs": "GET - Interactive API documentation"
        }
    }



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
