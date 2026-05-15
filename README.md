# Live IVS

Live implied volatility surface using Interactive Brokers market data.

## Setup

Install the Python dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Start TWS or IB Gateway and enable API access on paper trading port `7497`.

## Run

```bash
python3 main.py
```

The default symbol is `SPY`, configured in `main.py`.

## Project Structure

```text
main.py                  # Minimal application entrypoint
live_ivs/api_setup.py    # IB connection setup and market data requests
live_ivs/api_callbacks.py # IB API callbacks and shared live data state
live_ivs/contracts.py    # Contract factory helpers
live_ivs/plot.py         # Live volatility surface plot
tests/test_connection.py # Manual IB connection diagnostic script
```
