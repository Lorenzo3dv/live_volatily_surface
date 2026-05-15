from ibapi.client import EClient
from ibapi.wrapper import EWrapper
from ibapi.contract import Contract

import threading
import time

class TestApp(EWrapper, EClient):
    def __init__(self):
        EClient.__init__(self, self)
        self.conId = None

    def connectAck(self):
        print("Connection acknowledged by TWS.")    
    
    def nextValidId(self, orderId):
        print("API ready")
        print(f"Next valid order ID: {orderId}")

    def error(self, reqId, errorCode, errorString):
        print(f"Error. Id: {reqId}, Code: {errorCode}, Msg: {errorString}")
    
    def contractDetails(self, reqId, contractDetails):
        c = contractDetails.contract
        self.conId = c.conId
        print("\n=== CONTRACT DETAILS ===")
        print(f"ReqId: {reqId}")
        print(f"Symbol: {c.symbol}")
        print(f"SecType: {c.secType}")
        print(f"ConId: {c.conId}")
        print(f"Exchange: {c.exchange}")
        print(f"Primary Exchange: {c.primaryExchange}")
        print(f"Currency: {c.currency}")


    def contractDetailsEnd(self, reqId):
        print(f"\n=== CONTRACT DETAILS END | ReqId: {reqId} ===")

        print("Saved CoID:", self.conId)

        self.reqSecDefOptParams(2, "aapl", "", "STK", self.conId)


    def securityDefinitionOptionParameter(
        self,
        reqId,
        exchange,
        underlyingConId,
        tradingClass,
        multiplier,
        expirations,
        strikes
    ):
        print("\n=== OPTION PARAMETERS ===")
        print(f"ReqId: {reqId}")
        print(f"Exchange: {exchange}")
        print(f"Underlying ConId: {underlyingConId}")
        print(f"Trading Class: {tradingClass}")
        print(f"Multiplier: {multiplier}")

        expirations = sorted(list(expirations))
        strikes = sorted(list(strikes))

        print(f"Number of expirations: {len(expirations)}")
        print(f"First 10 expirations: {expirations[:10]}")

        print(f"Number of strikes: {len(strikes)}")
        print(f"First 20 strikes: {strikes[:20]}")


    def securityDefinitionOptionParameterEnd(self, reqId):
        print(f"\n=== OPTION PARAMETERS END | ReqId: {reqId} ===")


    def tickPrice(self, reqId, tickType, price, attrib):
        print("\n=== TICK PRICE ===")
        print(f"ReqId: {reqId}")
        print(f"TickType: {tickType}")
        print(f"Price: {price}")


    def tickSize(self, reqId, tickType, size):
        print("\n=== TICK SIZE ===")
        print(f"ReqId: {reqId}")
        print(f"TickType: {tickType}")
        print(f"Size: {size}")

def run_loop(app):
    app.run()


def main():
    app = TestApp()

    app.connect("127.0.0.1", 7497, clientId=30)

    thread = threading.Thread(target=run_loop, args=(app,), daemon=True)

    thread.start()

    time.sleep(5)  # Wait for the connection to establish and messages to be printed

    print(app.isConnected())  # Check if the connection was successful

    app.reqMarketDataType(3)
    time.sleep(1)

    spy = Contract()
    spy.symbol = "AAPL"
    spy.secType = "STK"
    spy.exchange = "SMART"
    spy.currency = "USD"

    app.reqContractDetails(1, spy)
    
    app.reqMktData(3, spy, "", False, False, [])

    time.sleep(10)


if __name__ == "__main__":
    main()
