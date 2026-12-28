# Benchmark results

How often does the agent complete a task when the cubes start at random positions?

## Setup

- **Model:** `claude-haiku-5-5`, at most 3 tries per run
- **Runs:** 7 tasks, 50 runs per task, 350 runs in total
- **Start positions:** random for every run determined by a seed (0 to 49). Every task uses the
  same 50 scenes, so the benchmark can be repeated exactly for another model or version.
- **Positions:** the agent gets the exact positions from the simulator, not from a camera
- **Success:** a check function per task looks at the real final positions of the cubes. The agent
  never sees the result of this check.

## Tasks
 
The agent gets exactly this text, together with the scene and the documentation of the robot API.
 
| Task | Prompt |
|---|---|
| placement | Place the red cube at x=0.5, y=-0.2 |
| tower | Make a tower in this order from high to low: green, blue, red, purple. |
| swap | Swap the red cube with the green one |
| rotate | Rotate three cubes, red goes to the position of blue, blue to purple and purple to red |
| line | Place the cubes in a straight line 10 cm apart in the following order: green, blue, red, purple |
| square | Place the four cubes on the corners of a square with sides of 15 cm, center point: x=0.5, y=0 |
| pyramid | Build a pyramid: red and blue next to eachother with green resting on top of both, the opening between red and blue can't be wider than 2cm |
 
The prompts and checks are in [`tasks.py`](../src/blockwright/tasks.py).

## Results

| Task | First try | After the feedback loop | Average tokens |
|---|---|---|---|
| placement | 49/50 | **50/50** | 1766 |
| tower | 49/50 | **49/50** | 2218 |
| swap | 48/50 | **48/50** | 2150 |
| rotate | 46/50 | **46/50** | 2580 |
| line | 49/50 | **50/50** | 2582 |
| square | 49/50 | **50/50** | 2329 |
| pyramid | 49/50 | **50/50** | 2768 |
| **Total** | **339/350 (96.9%)** | **343/350 (98.0%)** | **2342** |

With 350 runs, the real success rate is probably between 96% and 99% (95% interval). The differences
between the tasks are too small to say which task is the hardest.

## Where the feedback loop helped

In 11 runs the first try didn't complete the task. In 6 of those the code raised an error, so the
agent got another try. It recovered in 4 of the 6.

| Run | What went wrong in the first try | How the agent recovered |
|---|---|---|
| placement, seed 16 | The green cube was too close to the target, so the fingers couldn't open: `Failed to release object` | Opened the gripper again and moved straight up (2 tries) |
| line, seed 42 | The purple cube was in the way, so the blue cube couldn't be released | The second try failed too because the gripper was still holding the cube. In the third try it lifted the gripper first and finished the line (3 tries) |
| square, seed 32 | Used the name `purple` instead of `purple_cube`: `KeyError` | Used the right names (2 tries) |
| pyramid, seed 1 | Placed blue against red without a gap, which pushed it 2 cm away. The position check in `place_at` noticed this | Picked blue up again and left a gap of 5 mm (2 tries) |

## Why 7 runs failed

| Run | Cause | Error raised? |
|---|---|---|
| swap, seed 5 | Incomplete code: the last move is missing | no |
| swap, seed 39 | Incomplete code: closes the gripper above the last cube, but never picks or places it | no |
| rotate, seed 13 | Incomplete code: the last move is missing | no |
| rotate, seed 28 | Incomplete code: the last move is missing | no |
| rotate, seed 16 | Wrong plan: moved the cubes around in the opposite direction | no |
| rotate, seed 15 | Grabbed the last cube with `move_to` and `close_gripper` instead of `pick`, so the robot didn't know it was holding something. In the next try `pick` first went to the home position with the cube still in the gripper, and threw it out of reach | yes |
| tower, seed 29 | The code was correct, but the robot knocked over the tower while picking up the green cube, 10 cm next to it. The cubes ended up out of reach | yes |

**Incomplete code.** In the four incomplete programs the agent wrote `robot.pick_at = None` with a
comment like "placeholder" where the last move should have been. `pick_at` doesn't exist, but Python
allows this line, so nothing raised an error.

## Conclusions

1. **The feedback loop only helps when something raises an error.** 5 of the 7 failures ended without
   an error, so the agent never knew that it had to try again.
2. **Most failures are mistakes of the agent, not of the robot.** Only the tower was knocked over by
   the robot while the code was correct.
3. **An error is not always recoverable.** In the 2 runs where the loop didn't help, a cube ended up
   out of reach, so the agent couldn't finish the task anymore.

## Limitations

- The robot API and its documentation were improved with these same tasks, so the results on new tasks
  could be lower.
- Only one model has been tested.
- The positions come from the simulator. The next step is to run the same 50 scenes with positions
  from a simulated camera.

## Reproduce

```bash
uv run python -m blockwright.benchmark
```

The raw results, including all the code the agent wrote, are in
[`results_random_exact.jsonl`](results_random_exact.jsonl). 