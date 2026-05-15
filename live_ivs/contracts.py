from ibapi.contract import Contract

# define Underlying stock contract
def create_underlying_contract(symbol):
    underlying = Contract()
    underlying.symbol = symbol
    underlying.secType = "STK"
    underlying.exchange = "SMART"
    underlying.currency = "USD"
    return underlying

# Define option contract based on symbol, expiration, strike, and spot price to determine call vs put
def create_option_contract(symbol, expiration, strike, spot):
    option_contract = Contract()
    option_contract.symbol = symbol
    option_contract.secType = "OPT"
    option_contract.exchange = "SMART"
    option_contract.currency = "USD"
    option_contract.lastTradeDateOrContractMonth = expiration
    option_contract.strike = strike
    option_contract.right = "C" if strike >= spot else "P"
    return option_contract
