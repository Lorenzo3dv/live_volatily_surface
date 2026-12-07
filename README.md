# Live Implied Volatility Surface

A Python tool that streams live option data from Interactive Brokers and draws the implied volatility (IV) surface of a US equity or ETF in real time, together with the front-month volatility skew.

![Demo of the volatility surface](docs/demo.gif)

*The GIF runs in demo mode on a synthetic surface (see [Demo mode](#demo-mode)), so it can be reproduced without market data. With an Interactive Brokers connection the same views are fed by live option quotes.*

## What it does

- Connects to Interactive Brokers (TWS or IB Gateway) through the official `ibapi` client.
- Resolves the underlying (default **SPY**), reads its spot price and downloads the full option chain.
- Selects the **10 nearest expirations** and all **strikes within ±5% of spot**.
- Streams market data for each contract and collects the implied volatility computed by IB's option model.
- Refreshes every 0.5 seconds:
  - a **3D surface**: IV as a function of strike and expiration;
  - a **2D skew chart** for the nearest expiration, with the spot price marked.
- A **Lock / Unlock** button freezes the picture so you can rotate and inspect it while data keeps arriving.
- A **demo mode** runs the same app offline on a synthetic surface.

## How it works

| Step | Detail |
| --- | --- |
| Contract selection | Out-of-the-money options only: puts below spot, calls at or above spot. OTM options are the more liquid side of the chain and are the usual choice for building a surface. |
| Implied volatility | Taken from IB's `tickOptionComputation` callback (tick type 13, generic tick list `106`). The IV is computed by Interactive Brokers' model, not re-derived locally. |
| Grid | Quotes are pivoted into an expiration × strike grid with pandas. Missing points are filled by linear interpolation across expirations, then forward/back fill at the edges. |
| Threading | The IB event loop runs in a background thread; the plotting loop reads a snapshot of the shared IV dictionary on each refresh. |

## Project structure

```
main.py                  Entry point: starts the API for SPY and opens the live plot
live_ivs/
├── api_setup.py         Connection, contract resolution, option chain filtering, market data requests
├── api_callbacks.py     EWrapper/EClient subclass: callbacks and shared live state
├── contracts.py         Helpers to build stock and option contracts
├── plot.py              Grid building, 3D surface, front-month skew and lock button
└── demo.py              Synthetic IV feed for the offline demo
scripts/
└── make_demo_gif.py     Renders docs/demo.gif from the demo feed
tests/
└── test_connection.py   Manual diagnostic script for the IB connection
```

## Requirements

- Python 3.10+
- For live data: an Interactive Brokers account (a paper trading account works) with TWS or IB Gateway running
- Market data subscriptions for the options you want to see. For US options such as SPY this is mainly **OPRA (US Options Exchanges)**; without it the API returns error `10089`.

## Setup

```bash
git clone https://github.com/Lorenzo3dv/live_volatily_surface.git
cd live_volatily_surface
python3 -m pip install -r requirements.txt
```

In TWS go to **Edit → Global Configuration → API → Settings** and enable:

- *Enable ActiveX and Socket Clients*
- *Allow connections from localhost only*

The app connects to `127.0.0.1:7497` (the default paper trading port). For a live account TWS usually listens on `7496`: change the port in `live_ivs/api_setup.py`.

## Usage

```bash
python3 main.py
```

The window opens after about 10 seconds, once the first quotes have arrived, and keeps updating. To use another underlying:

```bash
python3 main.py --symbol QQQ
```

To check the connection alone, run `python3 tests/test_connection.py`.

## Demo mode

No IB account? Run the app on a synthetic surface:

```bash
python3 main.py --demo
```

The demo feed (`live_ivs/demo.py`) builds a surface with the typical shape of an equity-index surface: implied vol rising with maturity, a negative skew that flattens for longer expiries and a mild smile, with small random moves on every refresh. The numbers are made up and only show how the app behaves. To regenerate the GIF:

```bash
python3 scripts/make_demo_gif.py
```

## Limitations

- IV comes from IB's model, so the surface depends on IB's pricing assumptions (dividends, rates, exercise style).
- The strike window (±5%) and number of expirations (10) are fixed in the code.
- Interpolation is linear and only across expirations; there is no arbitrage-free smoothing.
- Live data requires an IB connection and data subscriptions; without them only the synthetic demo runs.

## Roadmap

- Compute IV locally by inverting Black-Scholes from bid/ask mid prices, and compare with IB's values
- Fit a parametric smile per expiration (SVI or SABR) and check for calendar and butterfly arbitrage
- Plot the surface against moneyness and time to maturity instead of raw strike and expiry
- Greeks surfaces (delta, vega)
- Record real snapshots and replay them in demo mode
- Command-line options for strike window and number of expirations

## Disclaimer

For educational and research purposes only. Not trading or investment advice.
