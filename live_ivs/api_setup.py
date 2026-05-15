import threading
import time

from .api_callbacks import LiveSurfaceData
from .contracts import create_option_contract, create_underlying_contract


def run_loop(api):
    api.run()

# Setup function to initialize the API connection, request necessary data, and prepare for plotting, defaulting to SPY if no symbol is provided
def setup_api(symbol="SPY"):
    api = LiveSurfaceData()
    api.connect("127.0.0.1", 7497, clientId=40)

    if not api.isConnected():
        raise ConnectionError(
            "Failed to connect to TWS. Please ensure TWS is running and the "
            "connection parameters are correct."
        )

    print("API connection established successfully.")

    api_thread = threading.Thread(target=run_loop, args=(api,), daemon=True)
    api_thread.start()

    if not api.ready.wait(timeout=20):
        raise TimeoutError(
            "API did not become ready within the expected time frame. "
            "Please check the connection and try again."
        )

    underlying = create_underlying_contract(symbol)

    # Request contract details because we need the underlying conId to request the option chain
    api.reqContractDetails(1, underlying)
    api.resolved.wait(timeout=5)

    # Request streaming market data for the underlying to capture the spot price
    api.reqMktData(200, underlying, "", False, False, [])
    while api.spot_price == 0:
        time.sleep(0.1)

    spot = api.spot_price

    # Request option chain details to get the list of available expirations and strikes for the underlying
    api.reqSecDefOptParams(2, symbol, "", "STK", api.underlying_conId)
    api.chain_resolved.wait(timeout=5)

    today = time.strftime("%Y%m%d")
    # Filter for the 10 nearest expirations and strikes within 5% of the spot price to manage data volume for plotting
    target_expirations = [exp for exp in api.expirations if exp > today][:10]
    target_strikes = [
        strike for strike in api.strikes if spot * 0.95 <= strike <= spot * 1.05
    ]

    req_id = 1000
    #Iterate trough the filtered expirations and strikes and request iv for aech option contract   
    for expiration in target_expirations:
        for strike in target_strikes:
            option_contract = create_option_contract(symbol, expiration, strike, spot)
            api.id_map[req_id] = (expiration, strike)
            #Request market data with the generic tick list "106" to receive the implied volatility tick in the tickOptionComputation callback
            api.reqMktData(req_id, option_contract, "106", False, False, [])
            req_id += 1
            time.sleep(0.1)

    return api
