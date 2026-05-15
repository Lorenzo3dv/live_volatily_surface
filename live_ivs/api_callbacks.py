import threading

from ibapi.client import EClient
from ibapi.wrapper import EWrapper


class LiveSurfaceData(EWrapper, EClient):
    def __init__(self):
        EClient.__init__(self, self)

        self.iv_dict = {}
        self.id_map = {}

        self.expirations = []
        self.strikes = []

        self.spot_price = 0
        self.underlying_conId = 0

        self.ready = threading.Event()
        self.resolved = threading.Event()
        self.chain_resolved = threading.Event()

        self.errors = []

    # Callback for connection acknowledgment
    def connectAck(self):
        print("Connection acknowledged by TWS.")

    # Callback for API readiness
    def nextValidId(self, orderId):
        print("API ready")
        print(f"Next valid order ID: {orderId}")
        self.ready.set()

    # General error callback
    def error(self, reqId, errorCode, errorString):
        if errorCode not in [2104, 2106, 2158]:
            self.errors.append((reqId, errorCode, errorString))
            print(f"Error. Id: {reqId}, Code: {errorCode}, Msg: {errorString}")

    # Callback for contract details response
    def contractDetails(self, reqId, contractDetails):
        self.underlying_conId = contractDetails.contract.conId
        self.resolved.set()

    # Callback for tick price updates used to capture underlying spot price
    def tickPrice(self, reqId, tickType, price, attrib):
        # tickType 4 corresponds to the last price, tickType 9 corresponds to the close price - both can be used to capture the spot price
        if reqId == 200 and tickType in [4, 9] and price > 0:
            self.spot_price = price

    # Callback for option chain details response
    def securityDefinitionOptionParameter(
        self,
        reqId,
        exchange,
        underlyingConId,
        tradingClass,
        multiplier,
        expirations,
        strikes,
    ):
        if exchange == "SMART":
            self.expirations = sorted(list(expirations))
            self.strikes = sorted(list(strikes))
            self.chain_resolved.set()

    # Callback receiving calculated greeks and implied volatility for options by the IB Model
    def tickOptionComputation(
        self,
        reqId,
        tickType,
        tickAttrib,
        impliedVol,
        delta,
        optPrice,
        pvDividend,
        gamma,
        vega,
        theta,
        undPrice,
    ):
        # tickType 13 corresponds to the implied volatility tick
        if tickType == 13 and impliedVol is not None:
            self.iv_dict[reqId] = impliedVol
