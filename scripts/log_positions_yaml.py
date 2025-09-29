import os
import time
import yaml
import pygame
import pyautogui
import pyperclip
import tkinter as tk
from tkinter import filedialog, simpledialog

pygame.init()
joystick = pygame.joystick.Joystick(0)
joystick.init()

# ----------------------------------------------------------------------------
XTAB = (1385, -315)
XLOC = (1530, -670)
YTAB = (1450, -315)
YLOC = (1530, -670)
ZTAB = (1520, -315)
ZLOC = (1530, -670)
# ----------------------------------------------------------------------------


def choose_directory():
    """Open a dialog for the user to choose a directory and return its path."""
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    directory = filedialog.askdirectory()
    return directory


def get_text_input(prompt="Enter your text:"):
    """Prompt the user for a text input and return it."""
    root = tk.Tk()
    root.withdraw()
    return simpledialog.askstring("Input", prompt)


def get_current_stage_pos():
    """Return the current stage position (x, y, z) by reading UI values."""
    # Grab X
    pyautogui.doubleClick(*XTAB)
    pyautogui.doubleClick(*XLOC)
    pyautogui.hotkey("ctrl", "c")
    x_position = pyperclip.paste()

    # Grab Y
    pyautogui.doubleClick(*YTAB)
    pyautogui.doubleClick(*YLOC)
    pyautogui.hotkey("ctrl", "c")
    y_position = pyperclip.paste()

    # Grab Z
    pyautogui.doubleClick(*ZTAB)
    pyautogui.doubleClick(*ZLOC)
    pyautogui.hotkey("ctrl", "c")
    z_position = pyperclip.paste()

    return x_position, y_position, z_position


def ensure_yaml_file(directory: str, filename: str = "anatomy_locations.yaml") -> str:
    """Ensure a YAML file exists in ``directory`` and return its full path."""
    filepath = os.path.join(directory, filename)
    if not os.path.exists(filepath):
        with open(filepath, "w", encoding="utf-8") as f:
            yaml.safe_dump({}, f, default_flow_style=False)
        print(f"Created new YAML file at {filepath}")
    return filepath


def get_next_location_key(data: dict) -> str:
    """Return the next available sequential location key (location_A, location_B, ...)."""
    idx = 0
    while True:
        key = f"location_{chr(ord('A') + idx)}"
        if key not in data:
            return key
        idx += 1


def write_location_to_yaml(filepath: str, key: str, x, y, z):
    """Write the (x, y, z) tuple to ``filepath`` under ``key``."""
    # Load existing data
    with open(filepath, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    # Update data
    data[key] = {
        "x": float(x),
        "y": float(y),
        "z": float(z),
    }

    # Save back
    with open(filepath, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, default_flow_style=False)

    print(f"Recorded {key}: x={x}, y={y}, z={z}")


# --------------------------------------- BEGIN MAIN ----------------------------------------------

dir_chosen = choose_directory()
if not dir_chosen:
    raise SystemExit("No directory selected. Exiting.")

yaml_path = ensure_yaml_file(dir_chosen)
print(f"Using YAML file at {yaml_path}")

try:
    while True:
        pygame.event.pump()

        # Button 6 → sequential locations (location_A, location_B, ...)
        if joystick.get_button(6):
            x, y, z = get_current_stage_pos()

            # Determine next key and write
            with open(yaml_path, "r", encoding="utf-8") as f:
                yaml_data = yaml.safe_load(f) or {}
            next_key = get_next_location_key(yaml_data)
            write_location_to_yaml(yaml_path, next_key, x, y, z)
            time.sleep(0.5)  # Debounce

        # Button 7 → user-named location (optional, retains original behaviour)
        elif joystick.get_button(7):
            name = get_text_input("Name this location:")
            if name:
                x, y, z = get_current_stage_pos()
                write_location_to_yaml(yaml_path, name, x, y, z)
            time.sleep(0.5)

except KeyboardInterrupt:
    print("\nExiting script.")
