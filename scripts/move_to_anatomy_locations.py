import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
from stage_mod import *


#!/usr/bin/env python3
"""
Microscope automation helper GUI — XYZ version.

GUI fields
----------
X, Y, Z : numeric entries (float OK)
Speed   : dropdown ("Slow" | "Normal" | "Fast")

Press **GO** → your `user_main(params)` runs in a background thread while the
GUI stays responsive.  When it returns, the inputs unlock so you can tweak
values and press **GO** again.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading


class MicroscopeGUI(tk.Tk):
    """Small control panel exposing user parameters to `user_main()`."""

    def __init__(self):
        super().__init__()
        self.title("MOVE TO ANATOMY LOCATIONS")
        self.resizable(False, False)

        # ---------- GUI state variables ----------
        self.anat_dir = tk.StringVar()
        self.selected_location = tk.StringVar()
        self.speed = tk.StringVar(value="Slow")
        self.anatomy_locations = {}

        self.worker_thread = None
        self._build_widgets()

    # ------------------------------------------------------------------
    # GUI construction
    # ------------------------------------------------------------------
    def _build_widgets(self):
        main = ttk.Frame(self, padding=10)
        main.grid(row=0, column=0, sticky="nsew")

        # Anatomy directory chooser
        ttk.Label(main, text="Anat. directory:").grid(row=0, column=0, sticky="e", pady=2)
        dir_frame = ttk.Frame(main)
        dir_frame.grid(row=0, column=1, sticky="w")
        ttk.Entry(dir_frame, textvariable=self.anat_dir, width=25).pack(
            side="left", fill="x", expand=True
        )
        ttk.Button(dir_frame, text="Browse…", command=self._browse_dir).pack(
            side="left", padx=4
        )

        # Location dropdown (populated after loading YAML)
        ttk.Label(main, text="Location:").grid(row=1, column=0, sticky="e", pady=2)
        self.location_dropdown = ttk.Combobox(
            main,
            textvariable=self.selected_location,
            state="disabled",
            width=20,
            values=(),
        )
        self.location_dropdown.grid(row=1, column=1, sticky="w")

        # Load Anatomy Locations button
        ttk.Button(
            main,
            text="Load Anatomy Locations",
            command=self._on_load_locations,
            width=20,
        ).grid(row=2, column=0, columnspan=2, pady=(8, 4))

        # Speed dropdown
        ttk.Label(main, text="Speed:").grid(row=3, column=0, sticky="e", pady=2)
        ttk.Combobox(
            main,
            textvariable=self.speed,
            values=("Slow", "Fast"),
            state="readonly",
            width=12,
        ).grid(row=3, column=1, sticky="w")

        # Status + GO
        self.status = ttk.Label(main, text="Status: Waiting for input")
        self.status.grid(row=4, column=0, columnspan=2, pady=(10, 4))

        self.go_btn = ttk.Button(main, text="MOVE", command=self._on_go, width=10)
        self.go_btn.grid(row=5, column=0, columnspan=2, pady=(0, 8))

    # ------------------------------------------------------------------
    # Callbacks
    # ------------------------------------------------------------------
    def _browse_dir(self):
        path = filedialog.askdirectory()
        if path:
            self.anat_dir.set(path)

    def _on_load_locations(self):
        """Load anatomy locations from YAML file and populate dropdown."""
        params = {
            "anat_dir": self.anat_dir.get(),
            "speed": self.speed.get(),
        }

        try:
            # Load YAML file containing anatomy locations
            self.anatomy_locations = load_anatomy_yaml(params["anat_dir"])
        except Exception as exc:
            messagebox.showerror("Error loading anatomy locations", str(exc))
            return

        if not self.anatomy_locations:
            messagebox.showinfo("No locations", "No anatomy locations found.")
            return

        # Populate dropdown with location keys
        location_keys = list(self.anatomy_locations.keys())
        self.location_dropdown.config(state="readonly", values=location_keys)
        self.selected_location.set(location_keys[0])

    def _on_go(self):
        """Gather inputs, disable GUI, run user code in background."""
        if self.worker_thread and self.worker_thread.is_alive():
            messagebox.showinfo("Busy", "Script is still running—please wait.")
            return

        params = {
            "anat_dir": self.anat_dir.get(),
            "location": self.selected_location.get(),
            "speed": self.speed.get(),
        }

        self._set_enabled(False)
        self.status.config(text="Status: Running…")

        self.worker_thread = threading.Thread(
            target=self._worker_wrapper, args=(params,), daemon=True
        )
        self.worker_thread.start()

    def _worker_wrapper(self, params):
        try:
            user_main(params)  # <-- YOUR CODE HERE
        except Exception as exc:
            self.after(0, lambda: messagebox.showerror("Error in user code", str(exc)))
        finally:
            self.after(0, self._on_complete)

    def _on_complete(self):
        self.status.config(text="Status: Waiting for input")
        self._set_enabled(True)

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------
    def _set_enabled(self, enabled: bool):
        state = "normal" if enabled else "disabled"
        for widget in self.winfo_children():
            self._toggle_state_recursive(widget, state)
        self.status.config(state="normal")  # keep status readable

    def _toggle_state_recursive(self, widget, state):
        if isinstance(widget, (ttk.Entry, ttk.Button, ttk.Combobox)):
            try:
                widget.config(state=state)
            except tk.TclError:
                pass
        for child in widget.winfo_children():
            self._toggle_state_recursive(child, state)


# ======================================================================
#                       PUT YOUR AUTOMATION HERE
# ======================================================================


def user_main(params: dict):
    """
    Moves the stage to a predefined anatomy location selected in the GUI.

    'params' structure:
        {
            'anat_dir' : '/path/to/dir',
            'location' : 'location_A',
            'speed'    : 'Fast'
        }
    """
    import time

    time.sleep(0.5)

    # Determine movement speed
    if params["speed"] == "Slow":
        set_speed_zero()
        mm_per_sec = 0.048
    elif params["speed"] == "Fast":
        set_speed_nine()
        mm_per_sec = 0.477
    else:
        raise ValueError("speed must be 'Slow' or 'Fast'")

    # Load anatomy locations and fetch coordinates for the selected one
    anatomy_locations = load_anatomy_yaml(params["anat_dir"])
    loc = params["location"]
    if loc not in anatomy_locations:
        raise KeyError(f"Location '{loc}' not found in anatomy file")

    coords = anatomy_locations[loc]
    move_stage_to_target_xy(coords["x"], coords["y"], mm_per_sec)

    return

# ----------------------------------------------------------------------
# Entry point
# ----------------------------------------------------------------------
if __name__ == "__main__":
    MicroscopeGUI().mainloop()