"""Offline demo feed: a synthetic IV surface shaped like a real equity-index surface.

The numbers are made up. The feed only lets the app run without an Interactive
Brokers account, with the same expiry/strike selection as the live version.
"""
from datetime import date, timedelta

import numpy as np


class SyntheticSurfaceData:
    def __init__(self, spot=100.0, n_expiries=10, strike_step=0.5, seed=0):
        self.spot_price = spot
        self.iv_dict = {}
        self.id_map = {}
        self._rng = np.random.default_rng(seed)

        # Weekly expiries (YYYYMMDD) and strikes within +/-5% of spot, as in the live app
        today = date.today()
        expiries = [today + timedelta(days=7 * (i + 1)) for i in range(n_expiries)]
        strikes = np.arange(np.ceil(spot * 0.95), np.floor(spot * 1.05) + 1e-9, strike_step)

        req_id = 1000
        for exp in expiries:
            t = (exp - today).days / 365.0
            for strike in strikes:
                self.id_map[req_id] = (exp.strftime("%Y%m%d"), float(strike))
                self.iv_dict[req_id] = self._model_iv(float(strike), t)
                req_id += 1
        self._base = dict(self.iv_dict)

    def _model_iv(self, strike, t):
        # ATM level rising with maturity, negative skew that flattens with maturity, mild smile
        m = np.log(strike / self.spot_price)
        atm = 0.13 + 0.04 * (1 - np.exp(-t / 0.15))
        skew = -0.5 / np.sqrt(t * 12 + 0.5)
        return atm + skew * m + 0.6 * m**2 / np.sqrt(t + 0.05)

    def update(self):
        """Move the surface a little, as live quotes would."""
        shock = self._rng.normal(0, 0.0015)
        for rid, base in self._base.items():
            self.iv_dict[rid] = max(0.01, base + shock + self._rng.normal(0, 0.0003))

    def disconnect(self):
        pass
