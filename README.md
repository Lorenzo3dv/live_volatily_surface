# Live IV Surface

Real-time implied volatility surface visualization using Interactive Brokers market data.

---

## Overview

This project connects to the Interactive Brokers API through TWS or IB Gateway, streams live option market data, computes implied volatilities, and displays a continuously updating volatility surface.

The application is designed as a lightweight and modular framework for experimenting with:

- Live options market data
- Implied volatility analysis
- Volatility surface visualization
- Real-time quantitative finance workflows

The default underlying asset is `SPY`, but any optionable symbol supported by Interactive Brokers can be used.

---

## Features

- Live connection to Interactive Brokers API
- Real-time option chain data streaming
- Dynamic implied volatility surface plotting
- Modular architecture for easy extension
- Simple configuration and startup
- Lightweight implementation focused on clarity

---

## Requirements

Before running the project, make sure you have:

- Python 3.10+
- An Interactive Brokers account
- Either:
  - Trader Workstation (TWS)
  - IB Gateway
- Market data subscriptions enabled for the instruments you want to use
- API access enabled in TWS / Gateway

---

## Installation

Clone the repository and install the dependencies:

```bash
git clone <your-repository-url>
cd <your-project-folder>

python3 -m pip install -r requirements.txt
```

---

## Interactive Brokers Setup

Start either:

- Trader Workstation (TWS)
- IB Gateway

Then enable API access:

### TWS Settings

Go to:

```text
Edit → Global Configuration → API → Settings
```

Enable:

- ✅ Enable ActiveX and Socket Clients
- ✅ Allow connections from localhost only

Use the default paper trading port:

```text
7497
```

For live trading accounts, the default port is usually:

```text
7496
```

---

## Market Data Permissions

To receive live option data, you must have the appropriate market data subscriptions enabled in Interactive Brokers.

For U.S. equity options (such as SPY), the most important subscription is typically:

```text
OPRA (US Options Exchanges)
```

You may also need:

```text
US Securities Snapshot and Futures Value Bundle
```

depending on your account configuration.

Without the required subscriptions, the API may return errors such as:

```text
Error 10089:
Requested market data requires additional subscription for API.
```

---

## Running the Application

Launch the application with:

```bash
python3 main.py
```

The default underlying symbol is configured in:

```text
main.py
```

Example:

```python
SYMBOL = "SPY"
```

---

## Project Structure

```text
main.py
│
├── live_ivs/
│   ├── api_setup.py
│   │   IB connection setup and market data requests
│   │
│   ├── api_callbacks.py
│   │   IB API callbacks and shared live data state
│   │
│   ├── contracts.py
│   │   Contract factory helpers
│   │
│   └── plot.py
│       Live implied volatility surface plotting
│
└── tests/
    └── test_connection.py
        Manual IB connection diagnostic script
```

---

## Example Workflow

1. Start TWS or IB Gateway
2. Verify API access is enabled
3. Ensure market data subscriptions are active
4. Run:

```bash
python3 main.py
```

5. The live implied volatility surface window will appear and update in real time

---

## Future Improvements

Possible extensions for the project:

- Volatility smile analysis
- Surface interpolation and smoothing
- Greeks computation
- Historical volatility comparison
- Local volatility calibration
- SABR / SVI fitting
- Multi-underlying support
- Export to CSV / database
- Dash or web dashboard integration

---

## Disclaimer

This project is for educational and research purposes only.  
It is not intended for trading or investment advice.
