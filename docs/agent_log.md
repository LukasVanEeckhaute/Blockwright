# Agent log

A chronological log of all the changes made in order to stop the agent from making mistakes.

## Starting point
**API:** `pick`, `place_on`, `move_to`, `go_home`, `open_gripper`,
`close_gripper`, `get_position`, `get_gripper_position`, `wait`

**System prompt:**
>You control a robotarm with Python-code
>Answer with a single Python code block and nothing else

## Changes

### 1. Arc-shaped `move_to`
- **Task:** Build a tower in the following order from high to low: green, purple, blue, red
- **What went wrong:** When the agent used `place_on` the robot failed to go to the target position. 
The code kept going and `go_home` catapulted the cubes away.
- **Cause:** `place_on` uses `move_to` which moves in a straight line to the target coordinates, but
the straight line went through the robot's base. So `place_on` failed and `pick` called `go_home` 
while still holding the cube
- **Fix (tool):** Updated `move_to` so that it moves to target point in an arc around its base.
- **Result:** The tower succeeded

### 2. New tool `place_at`
- **Task:** Swap the positions of the red and blue cube.
- **What went wrong:** The agent moved the gripper 2.5 mm above the ground and opened the gripper
releasing the red cube and then immediately moves to another point which flungs the red cube.
- **Cause:** There is no tool for placing an object at a coordinate, only placing it on top of another
object, so the agent has to use `move_to `and `open/close_gripper`. This is hard for the agent because
it misses details that are only in the code which it doesn't see. 
- **Fix (tool):** Made a new tool `place_at`
- **Result:** Swapping still failed, see error and fix below

### 3. A safe workspace
- **Task:** Swap the positions of the red and blue cube.
- **What went wrong:** The agent used a temporary spot behind the robot,
  at (-0.2, -0.3). Lowering the cube there failed ("Failed to perform
  placing movement"), and when the red cube was carried back from there,
  it slid out of the gripper.
- **Cause:** Behind the robot, the arm has to turn its base more than 120°
  and fold into an awkward pose. IK then picks poses that are inaccurate
  and make the arm move jerkily. A reachability map showed that spots
  behind the robot can be reached in principle, but in practice not
  reliably while moving. With a temporary spot in front of the robot,
  the same swap worked, with at most 2 mm of slip.
- **Tried, did not help:** a higher grip force, more friction, more solver
  iterations, gripping lower, softer motor gains.
- **Fix (tool):** `move_to` checks that the target is in a safe workspace
  (x > 0, distance 0.3–0.7 m from the base), and raises a ValueError
  that explains which spots are allowed.
- **Fix (docstring + system prompt):** the safe workspace is described
  in the docstrings and as a fact about the world in the system prompt.
- **Result:** Swapping succeeded

### 4. Updated docstring
- **Task:** Build a pyramid: red and blue next to eachother with green resting
  on top of both, the opening between red and blue can't be wider than 2cm
- **What went wrong:** The agent put the blue cube next to the red one in
  the y-direction and when the gripper released, it tilted the red cube
- **Cause:** The fingers open in the y-direction
- **Fix (docstring):** I mentioned explicitly that the fingers open in the
  y-direction in the docstring of `place_at` so that objects can only be put
  next to eachother in the x-direction.
- **Result:** Pyramid succeeded

### 5. `pick`, `place_on` and `place_at` return True when succeeded
- **Task:** Build a pyramid: red and blue next to eachother with green resting
  on top of both, the opening between red and blue can't be wider than 2cm
- **What went wrong:** In 10 attempts, 1 failed because the agent executed the 
  check if not `robot.pick(...)`. But `pick` returns nothing, it only raises a
  RuntimeError when something goes wrong.
- **Fix (API):** I let `pick`, `place_on` and `place_at` return True if they 
  succeeded. (I could also just update the docstring and specifically say that
  these tools return nothing but I don't because the agent could still make the
  same mistake, now it can't)
- **Result:** Pyramid succeeded 10 out of 10 times

### 6. Smaller steps in `move_to`, found with random start positions
- **Task:** All 7 benchmark tasks, 2 runs each, with random start positions
  instead of fixed ones
- **What went wrong:** 4 of the 14 runs failed, while 69 of the 70 runs with
  fixed start positions had succeeded. In 3 of the 4 failed runs (swap, line
  and square) the code of the agent was correct, but a cube ended up 5 to 7 cm
  away from its target.
- **Cause:** The cube slipped out of the gripper while it was being moved.
  `place_at` didn't notice this and raised no error, so the feedback loop
  couldn't help. The fixed start positions never showed this problem.
- **Tried, did not help:** a higher grip force (still 7 lost) and a lower joint
  velocity (87 lost)
- **Fix (tool):** `move_to` now uses steps of 5 mm instead of 1 cm.
- **Fix (tool):** `place_at` checks at the end that the object is within 1 cm of
  the target, and raises a RuntimeError if it isn't.
- **Result:** Replaying the same 14 programs gave 13 successes. The last failure
  (pyramid) was a real mistake of the agent: it released the green cube 2.5 cm
  too high with `move_to` and `open_gripper` instead of using `place_at`.