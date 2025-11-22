# Bitacore Backtesting NLU API

A FastAPI application for running index backtests with structured JSON or natural language prompts.

## Features

- **Structured Backtest Endpoint** (`/backtest`): Accept modular JSON configurations
- **NLU Prompt Endpoint** (`/backtest-prompt`): Parse natural language into backtest configs


uv python install 3.11
uv venv --python 3.11 .venv
.venv/scripts/activate