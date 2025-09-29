from dataclasses import dataclass
import pygame
import pyautogui as pg
import os
import pyperclip
import time
from tkinter import filedialog
from tkinter import simpledialog
import tkinter as tk

pygame.init()
joystick = pygame.joystick.Joystick(0)
joystick.init()

# ----------------------------------------------------------------------------
THRESHOLD = 0.60
INCREMENT_VAL = 0.10

XTAB = (1385, -315)
YTAB = (1450, -315)
ZTAB = (1515, -315)

STOP_POS = (1700, -425)
OK_POS = (1890, -395)
SPEED_DROP = (1730, -588)
MOVPOS = (1563, -597)
MOVNEG = (1446, -597)

STEPPOS = (1550, -483)
STEPNEG = (1448, -483)
STEP_INCREMENT_POSITION = (1504, -526)
# ----------------------------------------------------------------------------
@dataclass
class MovePosition:
    tab: tuple[int, int]  # x, y coordinates for the axis tab
    pos: tuple[int, int]  # x, y coordinates for MOVPOS button
    neg: tuple[int, int]  # x, y coordinates for MOVNEG button


MOV_POSITIONS = {
    0: MovePosition(XTAB, MOVPOS, MOVNEG),
    1: MovePosition(YTAB, MOVNEG, MOVPOS),
    2: MovePosition(ZTAB, MOVPOS, MOVNEG)
}

STEP_POSITIONS = {
    0: MovePosition(STEPPOS, STEPPOS, STEPNEG),
    1: MovePosition(STEPNEG, STEPNEG, STEPPOS),
}
# ----------------------------------------------------------------------------

def _set_speed_zero():
    pg.click(SPEED_DROP[0], SPEED_DROP[1])
    pg.press('0')
    pg.press('enter')

def _set_speed_max():
    pg.click(SPEED_DROP[0], SPEED_DROP[1])
    pg.press('0')
    time.sleep(0.3)
    pg.press('4')
    time.sleep(0.3)
    pg.press('4')
    time.sleep(0.3)
    pg.press('2')
    time.sleep(0.3)
    pg.press('enter')

def _hit_stop():
    pg.click(STOP_POS[0], STOP_POS[1])

def _get_current_step_increment():
    pg.click(STEP_INCREMENT_POSITION[0], STEP_INCREMENT_POSITION[1])
    pg.hotkey("ctrl", "c")
    return round(float(pyperclip.paste()), 2)


def _set_step_increment_AXIS(val, axis_tab_position):
    pg.click(axis_tab_position[0], axis_tab_position[1])
    pg.click(STEP_INCREMENT_POSITION[0], STEP_INCREMENT_POSITION[1])
    pg.write(str(val))
    pg.press("enter")


def _set_step_increment(val):
    pg.click(STEP_INCREMENT_POSITION[0], STEP_INCREMENT_POSITION[1])
    pg.write(str(val))
    pg.press('enter')

def _increase_step_increment():
    _set_step_increment(round(_get_current_step_increment()+INCREMENT_VAL, 2))
    _hit_stop()

def _decrease_step_increment():
    _set_step_increment(round(_get_current_step_increment()-INCREMENT_VAL, 2))
    _hit_stop()

def _step_z_up():
    pg.click(ZTAB[0], ZTAB[1])
    pg.click(STEPPOS[0], STEPPOS[1])

def _step_z_down():
    pg.click(ZTAB[0], ZTAB[1])
    pg.click(STEPNEG[0], STEPNEG[1])

def _step_x_up():
    pg.click(XTAB[0], XTAB[1])
    pg.click(STEPPOS[0], STEPPOS[1])

def _step_x_down():
    pg.click(XTAB[0], XTAB[1])
    pg.click(STEPNEG[0], STEPNEG[1])

def _step_y_up():
    pg.click(YTAB[0], YTAB[1])
    pg.click(STEPPOS[0], STEPPOS[1])

def _step_y_down():
    pg.click(YTAB[0], YTAB[1])
    pg.click(STEPNEG[0], STEPNEG[1])

def _speed_up_one():
    pg.click(SPEED_DROP[0], SPEED_DROP[1])
    pg.press('down')
    pg.press('enter')

def _speed_down_one():
    pg.click(SPEED_DROP[0], SPEED_DROP[1])
    pg.press('up')
    pg.press('enter')

def _hit_ok():
    pg.click(OK_POS[0], OK_POS[1])

def handle_axis_movement(axis_num, value):
    """Handle movement for a specific axis when threshold is crossed"""
    if abs(value) < THRESHOLD:
        return

    # Get positions for this axis
    positions = MOV_POSITIONS[axis_num]

    # Click the appropriate tab first
    pg.click(positions.tab[0], positions.tab[1])

    # Determine if we need to click MOVPOS or MOVNEG
    if value > THRESHOLD:
        target_pos = positions.pos
    else:
        target_pos = positions.neg

    # Move to and hold down the mouse button
    pg.mouseDown(target_pos[0], target_pos[1])

    # Keep holding until the axis returns below threshold
    while True:
        pygame.event.pump()  # Process events to get fresh joystick readings
        current_value = joystick.get_axis(axis_num)
        if abs(current_value) < THRESHOLD:
            break
        time.sleep(0.01)  # Small sleep to prevent CPU hogging
    
    # Release the mouse button
    pg.mouseUp()
    _hit_stop()

def handle_xy_step(hat_val):
    if hat_val == (1, 0):
        _step_x_up()
    elif hat_val == (-1, 0):
        _step_x_down()
    elif hat_val == (0, 1):
        _step_y_up()
    elif hat_val == (0, -1):
        _step_y_down()
    else:
        return

# --------------------------------------- BEGIN MAIN ----------------------------------------------


def main():
    try:
        print("Monitoring joystick axes. Press Ctrl+C to exit.")
        _set_speed_zero()
        _set_step_increment_AXIS(0.1, XTAB)
        _set_step_increment_AXIS(0.1, YTAB)
        _set_step_increment_AXIS(0.1, ZTAB)
        _hit_stop()
        SPEED_LOW = True
        while True:
            pygame.event.pump()
            # Check each axis
            for axis in range(3):  # Axes 0, 1, and 2
                value = joystick.get_axis(axis)
                if abs(value) >= THRESHOLD:
                    handle_axis_movement(axis, value)
                    # Small delay after handling movement
                    time.sleep(0.01)

            if joystick.get_button(11):
                _speed_up_one()
            elif joystick.get_button(10):
                _speed_down_one()
            
            if joystick.get_button(2):
                _hit_stop()
            if joystick.get_button(3):
                _hit_ok()

            if joystick.get_button(8):
                _set_speed_zero()
            if joystick.get_button(9):
                _set_speed_max()
            
            if joystick.get_button(0):
                _increase_step_increment()
            if joystick.get_button(1):
                _decrease_step_increment()
            
            if joystick.get_button(4):
                _step_z_down()
            if joystick.get_button(5):
                _step_z_up()
            
            hat_val = joystick.get_hat(0)
            if hat_val !=(0, 0):
                handle_xy_step(hat_val)
            


            time.sleep(0.01)  # Small sleep to prevent CPU hogging

    except KeyboardInterrupt:
        print("\nExiting...")
    finally:
        pygame.quit()

if __name__ == "__main__":
    main()
