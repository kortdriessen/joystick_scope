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
        self.title("Microscope Automation Control")
        self.resizable(False, False)

        # ---------- one variable per input ----------
        self.x_val = tk.DoubleVar(value=0.0)
        self.y_val = tk.DoubleVar(value=0.0)
        self.z_val = tk.DoubleVar(value=0.0)
        self.speed = tk.StringVar(value="Normal")

        self.worker_thread = None
        self._build_widgets()

    # ------------------------------------------------------------------
    # GUI construction
    # ------------------------------------------------------------------
    def _build_widgets(self):
        main = ttk.Frame(self, padding=10)
        main.grid(row=0, column=0, sticky="nsew")

        # X, Y, Z numeric entries
        for row, (label, var) in enumerate(
            (("X:", self.x_val), ("Y:", self.y_val), ("Z:", self.z_val))
        ):
            ttk.Label(main, text=label).grid(row=row, column=0, sticky="e", pady=2)
            ttk.Entry(main, textvariable=var, width=10).grid(
                row=row, column=1, sticky="w"
            )

        # Speed dropdown
        ttk.Label(main, text="Speed:").grid(row=3, column=0, sticky="e", pady=2)
        ttk.Combobox(
            main,
            textvariable=self.speed,
            values=("Slow", "Normal", "Fast"),
            state="readonly",
            width=12,
        ).grid(row=3, column=1, sticky="w")

        # Status + GO
        self.status = ttk.Label(main, text="Status: Waiting for input")
        self.status.grid(row=4, column=0, columnspan=2, pady=(10, 4))

        self.go_btn = ttk.Button(main, text="GO", command=self._on_go, width=10)
        self.go_btn.grid(row=5, column=0, columnspan=2, pady=(0, 8))

    # ------------------------------------------------------------------
    # Callbacks
    # ------------------------------------------------------------------
    def _on_go(self):
        """Gather inputs, disable GUI, run user code in background."""
        if self.worker_thread and self.worker_thread.is_alive():
            messagebox.showinfo("Busy", "Script is still running—please wait.")
            return

        params = {
            "X": self.x_val.get(),
            "Y": self.y_val.get(),
            "Z": self.z_val.get(),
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
    Replace the contents of this function with your microscope-automation
    logic.  Runs in a background thread; blocking is fine.

    Example param structure:
        {
            'X'     : 100.0,
            'Y'     : 50.0,
            'Z'     : 25.0,
            'speed' : 'Fast'
        }
    """
    time.sleep(1)
    if params["speed"] == "Slow":
        set_speed_zero()
        mm_per_sec = 0.048
    elif params["speed"] == "Fast":
        print('FAST SPEED')
        set_speed_nine()
        mm_per_sec = 0.477
    else:
        raise ValueError('speed must be slow or fast')

    print(mm_per_sec)
    move_stage_to_target(params["X"], params["Y"], params["Z"], mm_per_sec)
    
    return

# ----------------------------------------------------------------------
# Entry point
# ----------------------------------------------------------------------
if __name__ == "__main__":
    MicroscopeGUI().mainloop()
