import json
import pybullet as p

from blockwright.robot import Robot
from blockwright.world import create_world
from blockwright.agent import solve
from blockwright.tasks import *

MODELS = ["claude-haiku-5-5"]
REPEATS = 50
RESULTS_FILE = "results.json"


def run_task(task, model, seed):
    robot_id, objects = create_world(gui=False, seed=seed)
    robot = Robot(robot_id, objects, realtime=False)

    results = {}
    initial_objects = {}
    for object_name in objects:
        initial_objects[object_name] = robot.get_position(object_name)

    try:
        outputs, errors, success = solve(robot, task.prompt, model=model)

        total_usage = 0
        for output in outputs:
            total_usage += output[1]
        
        robot.wait(1)
        verify = bool(task.verify(robot, initial_objects))
        results["task"] = task.name
        results["model"] = model
        results["run_success"] = success
        results["verification"] = verify
        results["tries"] = len(outputs)
        results["usage"] = total_usage
        results["errors"] = errors
        results["outputs"] = outputs
    finally:
        p.disconnect()

    return results

def main():
    for model in MODELS:
        for task in TASKS:
            for i in range(REPEATS):
                result = run_task(task, model, i)
                result["repeat"] = i 

                with open(RESULTS_FILE, "a") as f:
                    f.write(json.dumps(result) + "\n")

                print(model, task.name, i + 1, result["verification"], result["tries"])

                



if __name__ == "__main__":
    main()