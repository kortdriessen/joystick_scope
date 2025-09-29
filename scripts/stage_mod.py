import pyautogui as pg
import time
import os
import yaml
import pyperclip
import numpy as np

pos = {
    "XTAB": (1385, -315),
    "YTAB": (1450, -315),
    "ZTAB": (1515, -315),
    "XLOC": (1530, -670),
    "YLOC": (1530, -670),
    "ZLOC": (1530, -670),
    
    "STOP_POS": (1700, -425),
    "OK_POS": (1890, -395),
    "SPEED_DROP": (1730, -588),
    "MOVPOS": (1563, -597),
    "MOVNEG": (1446, -597),
    "STEPPOS": (1550, -483),
    "STEPNEG": (1448, -483),
    "STEP_INCREMENT_POSITION": (1504, -526),
    "ARM": (200, 100),
    "ACQUIRE": (350, 100),
    "SLOW_STACK": (440, 90),
    "FILE_NAME_STEM": (900, 80),
    "FILE_DIRECTORY": (940, 107),
    "STACK_REPEATS": (760, 56),
    
    "STAGE_TARGET_FIELD": (1471, -419),
    "STAGE_RUN_TO_TARGET": (1500, -370),
}


def click_pos(position, kind="single"):
    x = pos[position][0]
    y = pos[position][1]
    if kind == "single":
        pg.click(x, y)
    elif kind == "double":
        pg.doubleClick(x, y)
    elif kind == "triple":
        pg.click(x, y)
        pg.click(x, y)
        pg.click(x, y)
    else:
        raise ValueError(f"Invalid kind: {kind}")
    return


def get_current_stage_pos():
    click_pos("XTAB", kind="double")
    click_pos("XLOC", kind="double")
    pg.hotkey("ctrl", "c")
    x_position = pyperclip.paste()

    click_pos("YTAB", kind="double")
    click_pos("YLOC", kind="double")
    pg.hotkey("ctrl", "c")
    y_position = pyperclip.paste()

    click_pos("ZTAB", kind="double")
    click_pos("ZLOC", kind="double")
    pg.hotkey("ctrl", "c")
    z_position = pyperclip.paste()

    return x_position, y_position, z_position


def set_speed_zero():
    click_pos('SPEED_DROP')
    pg.press("0")
    pg.press("enter")


def set_speed_nine():
    click_pos("SPEED_DROP")
    pg.press("0")
    time.sleep(0.2)
    pg.press("9")
    time.sleep(0.2)
    pg.press("enter")


def move_stage_to_target_xy(x, y, speed=0.048):
    curx, cury, curz = get_current_stage_pos()
    curx = float(curx)
    cury = float(cury)
    x = float(x)
    y = float(y)
    diffx = np.abs(x - curx)
    diffy = np.abs(y - cury)
    
    # First move stage to target-X position:
    click_pos("XTAB")
    click_pos("STAGE_TARGET_FIELD")
    pg.write(str(x))
    click_pos("STAGE_RUN_TO_TARGET")
    time.sleep((diffx/speed)+0.5)

    # Then move stage to target-Y position:
    click_pos("YTAB")
    click_pos("STAGE_TARGET_FIELD")
    pg.write(str(y))
    click_pos("STAGE_RUN_TO_TARGET")
    time.sleep((diffy/speed)+0.5)

    return

def move_stage_to_target(x, y, z, speed=0.048):
    curx, cury, curz = get_current_stage_pos()
    curx = float(curx)
    cury = float(cury)
    curz = float(curz)
    x = float(x)
    y = float(y)
    z = float(z)
    diffx = np.abs(x - curx)
    diffy = np.abs(y - cury)
    diffz = np.abs(z - curz)
    
    # First move stage to target-X position:
    click_pos("XTAB")
    click_pos("STAGE_TARGET_FIELD")
    pg.write(str(x))
    click_pos("STAGE_RUN_TO_TARGET")
    time.sleep((diffx/speed)+0.5)

    # Then move stage to target-Y position:
    click_pos("YTAB")
    click_pos("STAGE_TARGET_FIELD")
    pg.write(str(y))
    click_pos("STAGE_RUN_TO_TARGET")
    time.sleep((diffy/speed)+0.5)

    # Then move stage to target-Z position:
    click_pos("ZTAB")
    click_pos("STAGE_TARGET_FIELD")
    pg.write(str(z))
    click_pos("STAGE_RUN_TO_TARGET")
    zspeed = speed/3.5
    time.sleep((diffz/zspeed)+0.5)
    return

def load_anatomy_yaml(anat_stack_directory):
    path = os.path.join(anat_stack_directory, "anatomy_locations.yaml")
    with open(path, "r") as f:
        data = yaml.safe_load(f)
    return data

def execute_stack_collection(stack_name, anat_stack_directory, num_planes, stack_repeats, post_arm=20):
    
    total_planes = num_planes * stack_repeats
    time_per_plane = 0.1
    total_acquisition_time = total_planes * time_per_plane
    
    file_name = f"ANATOMY_STACK--{stack_name}"
    click_pos("SLOW_STACK", kind="double")
    click_pos("FILE_NAME_STEM", kind='triple')
    pg.write(file_name)
    pg.press("enter")
    click_pos("FILE_DIRECTORY", kind="triple")
    pg.write(anat_stack_directory)
    pg.press("enter")
    click_pos("STACK_REPEATS", kind="double")
    pg.write(str(stack_repeats))
    pg.press("enter")
    click_pos("ARM")
    time.sleep(post_arm)
    click_pos("ACQUIRE")
    #time.sleep(total_acquisition_time+10) #TODO: took these things out because we cannot accurately estimate the time it takes to acquire the stack, so will manually trigger each location for now.
    #click_pos("ARM")
    time.sleep(1)
    return
    
