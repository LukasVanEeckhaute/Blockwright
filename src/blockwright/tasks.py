
import math
import numpy as np
from dataclasses import dataclass

from blockwright.world import is_on

@dataclass
class Task:
    name: str
    prompt: str
    verify: callable

def verify_placement(robot, initial_objects):
    return is_situated_at(robot, "red_cube", [0.5, -0.2])

def verify_tower(robot, initial_objects):
    gripper_check = robot.gripper_object is None
    return is_on(robot.objects, "red_cube", "purple_cube") and is_on(robot.objects, "blue_cube", "red_cube") and is_on(robot.objects, "green_cube", "blue_cube") and gripper_check

def verify_swap(robot, initial_objects):
    initial_red_coords = initial_objects["red_cube"]
    initial_green_coords = initial_objects["green_cube"]

    green_correct = is_situated_at(robot, "green_cube", initial_red_coords)
    red_correct = is_situated_at(robot, "red_cube", initial_green_coords)

    return green_correct and red_correct

def verify_rotate(robot, initial_objects):
    initial_red_coords = initial_objects["red_cube"]
    initial_blue_coords = initial_objects["blue_cube"]
    initial_purple_coords = initial_objects["purple_cube"]

    red_correct = is_situated_at(robot, "red_cube", initial_blue_coords)
    blue_correct = is_situated_at(robot, "blue_cube", initial_purple_coords)
    purple_correct = is_situated_at(robot, "purple_cube", initial_red_coords)

    return red_correct and blue_correct and purple_correct


def verify_line(robot, initial_objects):
    check_10cm = is_distance_between(robot, "green_cube", "blue_cube", 0.1) and is_distance_between(robot, "blue_cube", "red_cube", 0.1) and is_distance_between(robot, "red_cube", "purple_cube", 0.1) 
    check_20cm = is_distance_between(robot, "green_cube", "red_cube", 0.2) and is_distance_between(robot, "blue_cube", "purple_cube", 0.2)
    check_30cm = is_distance_between(robot, "green_cube", "purple_cube", 0.3)
    
    return check_30cm and check_20cm and check_10cm 

def verify_square(robot, initial_objects):
    b_coords = robot.get_position("blue_cube")
    r_coords = robot.get_position("red_cube")
    p_coords = robot.get_position("purple_cube")
    g_coords = robot.get_position("green_cube")

    distance_br, distance_gr, distance_pr = math.dist(b_coords, r_coords), math.dist(g_coords, r_coords), math.dist(p_coords, r_coords)
    distance_gb, distance_pb, distance_gp = math.dist(g_coords,b_coords), math.dist(p_coords,b_coords), math.dist(g_coords,p_coords)
    distances = sorted([distance_br, distance_gr, distance_pr, distance_gb, distance_pb, distance_gp])

    check_sides = abs(distances[0] - 0.15) < 0.01 and abs(distances[1] - 0.15) < 0.01 and abs(distances[2] - 0.15) < 0.01 and abs(distances[3] - 0.15) < 0.01
    check_diagonals = abs(distances[4] - 0.212) < 0.01 and abs(distances[5] - 0.212) < 0.01

    middle_coords = []
    for i in range(3):
        middle_coords.append((b_coords[i] + r_coords[i] + p_coords[i] + g_coords[i]) / 4)
    
    check_middle = abs(middle_coords[0] - 0.5) < 0.01 and abs(middle_coords[1]) < 0.01

    return check_sides and check_diagonals and check_middle

def verify_pyramid(robot, initial_objects):
    b_coords = robot.get_position("blue_cube")
    r_coords = robot.get_position("red_cube")
    g_coords = robot.get_position("green_cube")

    gripper_check = robot.gripper_object is None

    check_distance = is_distance_between(robot, "blue_cube", "red_cube", 0.065)

    middle_rb = list((np.array(b_coords) + np.array(r_coords)) / 2)

    check_green = is_situated_at(robot, "green_cube", [middle_rb[0], middle_rb[1]]) and abs(g_coords[2] - 0.075) < 0.02

    return check_distance and check_green and gripper_check

#---------------------------HELP-FUNCTIONS---------------------------

def is_situated_at(robot, object_name, coordinates, tolerance=0.01):
    x,y,_ = robot.get_position(object_name)
    return abs(x - coordinates[0]) < tolerance and abs(y - coordinates[1]) < tolerance

def is_distance_between(robot, object_name1, object_name2, distance, tolerance=0.02):
    coords_1 = robot.get_position(object_name1)
    coords_2 = robot.get_position(object_name2)

    dist_12 = math.dist(coords_1, coords_2)

    return abs(dist_12 - distance) < tolerance

TASKS = [
    Task(
        name="placement",
        prompt="Place the red cube at x=0.5, y=-0.2",
        verify=verify_placement
    ),
    Task(
        name="tower",
        prompt="Make a tower in this order from high to low: green, blue, red, purple.",
        verify=verify_tower
    ),
    Task(
        name="swap",
        prompt="Swap the red cube with the green one",
        verify=verify_swap
    ),
    Task(
        name="rotate",
        prompt="Rotate three cubes, red goes to the position of blue, blue to purple and purple to red",
        verify=verify_rotate
    ),
    Task(
        name="line",
        prompt="Place the cubes in a straight line 10 cm apart in the following order: green, blue, red, purple",
        verify=verify_line
    ),
    Task(
        name="square",
        prompt="Place the four cubes on the corners of a square with sides of 15 cm, center point: x=0.5, y=0",
        verify=verify_square
    ),
    Task(
        name="pyramid",
        prompt="Build a pyramid: red and blue next to eachother with green resting on top of both, the opening between red and blue can't be wider than 2cm",
        verify=verify_pyramid
    )
]

