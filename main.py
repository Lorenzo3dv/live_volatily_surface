import argparse
import time

from live_ivs.plot import live_desktop_plot


def parse_args():
    parser = argparse.ArgumentParser(description="Live implied volatility surface")
    parser.add_argument("--symbol", default="SPY", help="Underlying symbol (default: SPY)")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run offline on a synthetic surface, without Interactive Brokers",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    if args.demo:
        from live_ivs.demo import SyntheticSurfaceData

        live_desktop_plot(SyntheticSurfaceData(), title_prefix="DEMO (SYNTHETIC DATA)")
    else:
        # Imported here so the demo runs without the ibapi package
        from live_ivs.api_setup import setup_api

        instance = setup_api(args.symbol)
        print("App Started")
        # Buffer time to allow data to populate before plotting
        time.sleep(10)
        live_desktop_plot(instance)
