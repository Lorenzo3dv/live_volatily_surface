import time

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.widgets import Button

BACKGROUND = "#0b0d0f"
PANEL = "#161b22"


def build_iv_grid(iv_dict, id_map):
    """Turn the live IV quotes into an expiry x strike grid, or None if too few points."""
    current_data = []
    # Snapshot the keys so the IB thread can keep writing while we read
    for rid in list(iv_dict.keys()):
        exp, strike = id_map[rid]
        current_data.append({"Expiry": exp, "Strike": strike, "IV": iv_dict[rid]})

    # Minimum data threshold to build a meaningful surface
    if len(current_data) <= 10:
        return None

    df = pd.DataFrame(current_data)
    pivot = (
        df.pivot_table(index="Expiry", columns="Strike", values="IV")
        .sort_index()
        .sort_index(axis=1)
    )
    # Fill missing points with linear interpolation across expiries, then fill the edges
    return pivot.interpolate(method="linear", axis=0).bfill().ffill()


def setup_figure():
    """Create the dark figure with the 3D surface (left) and the front-month skew (right)."""
    fig = plt.figure(figsize=(16, 9))
    fig.patch.set_facecolor(BACKGROUND)
    ax_3d = plt.subplot2grid((1, 3), (0, 0), colspan=2, projection="3d")
    ax_skew = plt.subplot2grid((1, 3), (0, 2))
    return fig, ax_3d, ax_skew


def draw_frame(ax_3d, ax_skew, pivot, spot_price, title_prefix="LIVE IV SURFACE"):
    """Redraw the 3D IV surface and the front-month skew from an expiry x strike grid."""
    X, Y_idx = np.meshgrid(pivot.columns, np.arange(len(pivot.index)))
    Z = pivot.values

    # Keep the current camera angle so the redraw does not reset the user's view
    curr_elev, curr_azim = ax_3d.elev, ax_3d.azim

    ax_3d.clear()
    ax_3d.set_facecolor(BACKGROUND)
    ax_3d.plot_surface(X, Y_idx, Z, cmap="magma", edgecolor="white", lw=0.1, alpha=0.9)
    ax_3d.set_yticks(np.arange(len(pivot.index)))
    ax_3d.set_yticklabels(pivot.index, fontsize=7)
    ax_3d.set_xlabel("Strike", color="white")
    ax_3d.set_zlabel("Implied vol", color="white")
    ax_3d.tick_params(colors="white", labelsize=8)
    for axis in (ax_3d.xaxis, ax_3d.yaxis, ax_3d.zaxis):
        axis.set_pane_color((0.09, 0.11, 0.13, 1.0))
    ax_3d.set_title(f"{title_prefix} | {time.strftime('%H:%M:%S')}", color="white")
    ax_3d.view_init(elev=curr_elev, azim=curr_azim)

    ax_skew.clear()
    ax_skew.set_facecolor(PANEL)
    nearest_exp = pivot.index[0]
    skew_data = pivot.iloc[0]
    ax_skew.plot(skew_data.index, skew_data.values, marker="o", color="#00f2ff")
    ax_skew.axvline(x=spot_price, color="#ff3e3e", linestyle="--", label="Spot")
    ax_skew.set_title(f"FRONT-MONTH SKEW: {nearest_exp}", color="white")
    ax_skew.tick_params(colors="white")
    ax_skew.legend(facecolor=PANEL, labelcolor="white")


class PlotState:
    """Lock/unlock data updates from the button, so the view can be inspected."""

    def __init__(self, label):
        self.is_locked = False
        self.label = label

    def toggle(self, event):
        self.is_locked = not self.is_locked
        self.label.set_text("UNLOCK UPDATES" if self.is_locked else "LOCK UPDATES")
        plt.draw()


def live_desktop_plot(app, title_prefix="LIVE IV SURFACE"):
    """Refresh the surface every 0.5 s from the app's live IV quotes until interrupted.

    `app` needs `iv_dict`, `id_map`, `spot_price` and `disconnect()`. An optional
    `update()` method is called before each refresh (used by the demo feed).
    """
    plt.ion()
    fig, ax_3d, ax_skew = setup_figure()
    fig.canvas.manager.set_window_title("Live Volatility Surface")

    ax_button = plt.axes([0.42, 0.03, 0.12, 0.04])
    btn = Button(ax_button, "LOCK UPDATES", color="#1f2329", hovercolor="#2d333b")
    btn.label.set_color("white")
    btn.label.set_fontsize(9)
    state = PlotState(btn.label)
    btn.on_clicked(state.toggle)

    print("--- Live Volatility Surface started ---")

    try:
        while True:
            if hasattr(app, "update"):
                app.update()
            if not state.is_locked:
                pivot = build_iv_grid(app.iv_dict, app.id_map)
                if pivot is not None:
                    draw_frame(ax_3d, ax_skew, pivot, app.spot_price, title_prefix)
            # Let Matplotlib process drawing and UI events
            plt.pause(0.5)
    except KeyboardInterrupt:
        app.disconnect()
        plt.close()
