from live_ivs.api_setup import setup_api
from live_ivs.plot import live_desktop_plot
import time


if __name__ == "__main__":
    # Start the app for SPY
    instance = setup_api('SPY')
    print("App Started")
    # Buffer time to allow data to populate before plotting
    time.sleep(10)
    live_desktop_plot(instance)
