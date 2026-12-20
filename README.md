# AI Trading Intelligence

A free, local-first research and backtesting toolkit for learning and testing trading ideas using historical CSV data. Educational software only: it does not predict guaranteed profits and is not financial advice.

## Features
- Read OHLCV candles from CSV files.
- Calculate simple moving averages and RSI.
- Backtest a moving-average crossover strategy.
- Apply fees and slippage.
- Simulate stop-loss and take-profit exits using only information available at each candle.
- Export trade history and an equity curve; report return, win rate, profit factor, and maximum drawdown.
- Run with Python's standard library; no paid services or third-party packages required.

## Safety boundary
This version is offline and does not connect to brokers, exchanges, wallets, or live trading APIs. Never treat a backtest as a forecast. Synthetic sample data is explicitly labeled and must not be mistaken for real market prices.

## Requirements
Python 3.10 or newer.

## Run
```bash
python -m unittest discover -s tests -v
python main.py --help
python main.py backtest --csv data/sample_ohlcv.csv --output results
python main.py inspect-xauusd --csv XAUUSD_M15.csv --timeframe 15m
```

Read `PROJECT_BLUEPRINT.md` for the non-negotiable system design and research gates. See `docs/DATA_FORMAT.md`, `docs/XAUUSD_IMPORT.md`, `docs/WALK_FORWARD.md`, and `docs/TIMEFRAMES.md` before using your own data. The XAUUSD inspection command validates a manually supplied CSV; it does not download market data.
