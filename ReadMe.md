# Bitacore Backtesting NLU API

A FastAPI application for running index backtests with structured JSON or natural language prompts.

## Features

- **Structured Backtest Endpoint** (`/backtest`): Accept modular JSON configurations
- **NLU Prompt Endpoint** (`/backtest-prompt`): Parse natural language into backtest configs


## Quick Start


## 1. Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up --build

# Run tests
docker-compose --profile test up tests
```

## API Endpoints

### POST `/backtest`

Run a backtest with structured JSON configuration.

**Request:**
```json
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
```

**Response:**
```json
{
    "execution_time_seconds": 0.125,
    "weights": {
        "2024-06-30": {
            "42": 0.02,
            "15": 0.02,
            ...
        },
        "2024-09-30": { ... },
        "2024-12-31": { ... }
    }
}
```

### POST `/backtest-prompt`

Run a backtest by interpreting natural language.

**Request:**
```json
{
    "prompt": "Run a backtest starting from 2022-06-01 with the top 100 securities by volume"
}
```

**Example Prompts:**
- `"Run a backtest starting from 2023-01-01"`
- `"Run a backtest using the top 50 securities based on market_capitalization"`
- `"backtest top 25 by adtv"`

**Response:**
```json
{
    "execution_time_seconds": 0.156,
    "weights": { ... },
    "interpreted_request": {
        "calendar_rules": {
            "rule_type": "Quarterly",
            "initial_date": "2022-06-01"
        },
        "portfolio_creation": {
            "filter_type": "TopN",
            "n": 100,
            "data_field": "volume"
        },
        "weighting": {
            "weighting_type": "Equal"
        }
    }
}
```

### GET `/health`

Health check endpoint.

### GET `/docs`

Interactive API documentation (Swagger UI).

## Configuration


| Environment Variable | Default                     | Description                          |
|----------------------|-----------------------------|--------------------------------------|
| `DATA_DIR`           | `data`                      | Directory containing Parquet files   |
| `LLM_API_KEY`        | -                           | API key for LLM-powered prompt parsing |
| `LLM_MODEL`          | `llama3.1:latest`           | LLM model to use                     |
| `LLM_API_URL`        | `http://ollama:11434/v1`    | for docker use                       |
| `LLM_API_URL`        | `http://localhost:11434/v1` | If running in local                  |

## Available Data Fields

- `market_capitalization` - Market cap values
- `prices` - Security prices
- `volume` - Trading volume
- `adtv_3_month` - 3-month average daily trading value

## 2. Local Deployment



### 1. Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd backtesting-api

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Make sure ollama is running locally

### Ollama (LLM Runtime)
This application requires **Ollama** to be installed and running locally in order to parse prompts and generate LLM responses.

- Install Ollama: https://ollama.com/download
- Pull the required model (example):
  ```bash
  ollama pull llama3


### 3. Generate Sample Data

```bash
python scripts/generate_data.py --output-dir data
```

### 4. Configure Environment

Make sure LLM_API_URL is pointing to local host

```bash
# config.py
    LLM_API_KEY: str = "not-required-for-local"
    LLM_MODEL: str = "llama3.1:latest"
    LLM_API_URL: str = "http://localhost:11434/v1"
```

### 5. Run the API

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`




## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html

# Run specific test file
pytest tests/topn_portfolio_tests -v
```

