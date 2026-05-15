# Import matplotlib for 2D and 3D visualization
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
# Import Button widget for UI interactivity
from matplotlib.widgets import Button
import numpy as np
import pandas as pd
import time



#Class to manage the state of the plot, specifically to lock/unlock data updates when the button is clicked
class PlotState:
    def __init__(self):
        self.is_locked = False

    # Function to toggle data updates on/off via button
    def toggle(self, event):
        self.is_locked = not self.is_locked
        btn_label.set_text("UNLOCK UPDATES" if self.is_locked else "LOCK UPDATES")
        plt.draw()

def live_desktop_plot(app):
    # Enable interactive mode for real-time updates
    plt.ion()
    fig = plt.figure(figsize=(16, 9))
    fig.canvas.manager.set_window_title('Live Volatility Surface')
    fig.patch.set_facecolor('#0b0d0f')
    
    # Define subplots: 3D Surface on left, 2D Skew on right
    ax_3d = plt.subplot2grid((1, 3), (0, 0), colspan=2, projection='3d')
    ax_skew = plt.subplot2grid((1, 3), (0, 2))
    
    # Initialize UI Button for locking/unlocking the view
    state = PlotState()
    ax_button = plt.axes([0.42, 0.03, 0.12, 0.04])
    global btn_label
    btn = Button(ax_button, 'LOCK UPDATES', color='#1f2329', hovercolor='#2d333b')
    btn_label = btn.label
    btn_label.set_color('white')
    btn_label.set_fontsize(9)
    btn.on_clicked(state.toggle)

    print("--- Live Volatility Surface started ---")
    
    try:
        while True:
            # Check if UI is not locked before refreshing data
            if not state.is_locked:
                current_data = []
                # Snapshot the current IV dictionary keys to iterate safely
                req_ids = list(app.iv_dict.keys())
                for rid in req_ids:
                    iv = app.iv_dict[rid]
                    exp, strike = app.id_map[rid]
                    current_data.append({'Expiry': exp, 'Strike': strike, 'IV': iv})
                
                # Minimum data threshold to build a meaningful surface
                if len(current_data) > 10:
                    # Convert to DataFrame and Pivot to create a grid
                    df = pd.DataFrame(current_data)
                    pivot = df.pivot_table(index='Expiry', columns='Strike', values='IV').sort_index().sort_index(axis=1)
                    # Fill missing data points using linear interpolation
                    pivot = pivot.interpolate(method='linear', axis=0).bfill().ffill()
                    
                    # Create coordinate meshes for 3D plotting
                    X, Y_idx = np.meshgrid(pivot.columns, np.arange(len(pivot.index)))
                    Z = pivot.values
                    
                    # Save current camera angle to prevent reset during redraw
                    curr_elev, curr_azim = ax_3d.elev, ax_3d.azim
                    
                    # Redraw the 3D IV Surface
                    ax_3d.clear() 
                    ax_3d.set_facecolor('#0b0d0f')
                    ax_3d.plot_surface(X, Y_idx, Z, cmap='magma', edgecolor='white', lw=0.1, alpha=0.9)
                    
                    # Format 3D axis labels and title
                    ax_3d.set_yticks(np.arange(len(pivot.index)))
                    ax_3d.set_yticklabels(pivot.index, fontsize=8)
                    ax_3d.set_title(f"LIVE IV SURFACE | {time.strftime('%H:%M:%S')}", color='white')
                    ax_3d.view_init(elev=curr_elev, azim=curr_azim)
                    
                    # Redraw the 2D Skew for the nearest expiration
                    ax_skew.clear()
                    ax_skew.set_facecolor('#161b22')
                    nearest_exp = pivot.index[0]
                    skew_data = pivot.iloc[0]
                    
                    # Plot IV vs Strike and indicate the spot price line
                    ax_skew.plot(skew_data.index, skew_data.values, marker='o', color='#00f2ff')
                    ax_skew.axvline(x=app.spot_price, color='#ff3e3e', linestyle='--')
                    ax_skew.set_title(f"FRONT-MONTH SKEW: {nearest_exp}", color='white')
                    
            # Pause to allow Matplotlib to process the drawing events
            plt.pause(0.5) 
            
    except KeyboardInterrupt:
        # Graceful shutdown on manual interruption
        app.disconnect()
        plt.close()
