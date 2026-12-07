"""Render docs/demo.gif from the synthetic demo feed (no Interactive Brokers needed)."""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from live_ivs.demo import SyntheticSurfaceData  # noqa: E402
from live_ivs.plot import build_iv_grid, draw_frame, setup_figure  # noqa: E402

N_FRAMES = 40


def main(out_path="docs/demo.gif"):
    feed = SyntheticSurfaceData()
    fig, ax_3d, ax_skew = setup_figure()
    fig.set_size_inches(12, 6.75)

    def frame(i):
        feed.update()
        # Slow camera rotation so the shape of the surface is visible
        ax_3d.view_init(elev=25, azim=-60 + i * 2)
        draw_frame(ax_3d, ax_skew, build_iv_grid(feed.iv_dict, feed.id_map),
                   feed.spot_price, title_prefix="DEMO (SYNTHETIC DATA)")

    anim = FuncAnimation(fig, frame, frames=N_FRAMES)
    anim.save(out_path, writer=PillowWriter(fps=8), dpi=70)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main(*sys.argv[1:])
