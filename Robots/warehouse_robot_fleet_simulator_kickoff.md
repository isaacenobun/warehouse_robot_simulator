# Warehouse Robot Fleet Simulator

## Project Kickoff Specification

**Project type:** Browser-based robotics simulation\
**Backend:** Python + Django + Django REST Framework\
**Frontend:** JavaScript + Three.js\
**Initial target:** A functional, intermediate-level MVP that can be
built in approximately one focused day\
**Simulation type:** Software-only, discrete-grid warehouse simulation.
No physical robots or hardware integrations.

------------------------------------------------------------------------

## 1. Product vision

Build an interactive web application that simulates a small fleet of
autonomous mobile robots (AMRs) operating inside a warehouse.

Users should be able to:

-   View a 3D warehouse and its grid layout.
-   Add or remove shelves and other static obstacles.
-   Deploy multiple simulated robots.
-   Create package pickup-and-delivery tasks.
-   Assign tasks to robots.
-   Watch robots navigate the warehouse.
-   See robots avoid occupied cells and resolve simple route conflicts.
-   Monitor fleet status and operational metrics.

The application is an engineering demonstration, not merely a 3D scene.
Python must implement the simulation rules, pathfinding, task allocation
and metrics. Three.js should render the state and provide user
interaction.

### Core demonstration

A user creates a warehouse, deploys three robots, creates several
delivery tasks and starts the simulation. Robots travel to pickup
locations, collect packages, deliver them to drop-off locations and
return to an idle state. The dashboard reports task progress, travel
distance, completion time and collision/conflict events.

------------------------------------------------------------------------

## 2. MVP scope and constraints

Keep the first version deliberately small. A complete, reliable
simulation is more valuable than a large collection of unfinished
features.

### Included in the MVP

1.  One warehouse represented by a 2D grid and rendered in 3D.
2.  Configurable grid dimensions, with a sensible default such as 16
    columns by 12 rows.
3.  Static obstacles represented as blocked grid cells.
4.  Three to five robots.
5.  Robot states: `IDLE`, `TO_PICKUP`, `TO_DROPOFF`, `WAITING`,
    `CHARGING` (charging may be display-only in the MVP), and `OFFLINE`.
6.  Tasks with pickup and drop-off coordinates.
7.  Simple task assignment: assign the nearest available robot using
    Manhattan distance.
8.  A\* pathfinding for each robot.
9.  Discrete simulation ticks. Each tick advances a robot by at most one
    grid cell.
10. Basic conflict prevention so two robots cannot occupy the same cell
    in the same tick.
11. A 3D Three.js view and a 2D-style dashboard overlay.
12. Start, pause, resume and reset controls.
13. Fleet and task metrics.

### Explicitly out of scope for the first version

-   Physical robot integration, ROS, Gazebo or hardware drivers.
-   Realistic wheel, motor, battery or sensor physics.
-   SLAM or autonomous map discovery.
-   Continuous-space navigation or realistic acceleration.
-   Sophisticated multi-agent pathfinding such as CBS.
-   User accounts, organizations, billing or multi-tenancy.
-   Persistent simulation replay and analytics history.
-   Production deployment and scaling work.
-   Complex warehouse inventory management.

Keep these as possible future extensions, not MVP blockers.

------------------------------------------------------------------------

## 3. Suggested user experience

### Main screen

Use a clean operations-console layout.

**Top bar** - Product name: `FleetSim` - Simulation status: `Stopped`,
`Running` or `Paused` - Start / Pause / Resume / Reset controls

**Main workspace** - Large Three.js warehouse viewport. - Grid floor
with visible cell boundaries. - Shelves represented as simple
rectangular racks. - Robots represented as compact mobile units with
distinct colours and labels. - Pickup points and drop-off points
represented by clear markers. - Optional route lines for selected
robots. - Camera controls: orbit, pan and zoom.

**Side panel** - Robot fleet list with robot ID, state, assigned task
and current battery placeholder (omit battery if not implemented). -
Task queue with task ID, pickup, destination and status. - Controls to
add a task and deploy a robot. - Selected robot/task details.

**Bottom metrics strip** - Total robots - Idle robots - Active robots -
Pending tasks - Completed tasks - Total distance travelled -
Conflict/wait events

Do not overcrowd the interface. Prioritize a readable simulation
viewport and clear operational status.

### Main user flow

1.  The application loads a default warehouse.
2.  The user can add/remove a small number of obstacles before running.
3.  The user deploys or selects the default fleet.
4.  The user creates pickup-and-drop-off tasks on valid cells.
5.  The user clicks **Start**.
6.  The backend assigns tasks and advances the simulation.
7.  The frontend updates robot positions and dashboard metrics.
8.  The user pauses or resets the simulation.

For the first version, use a modal or compact form for task creation. A
later iteration can support clicking directly on the warehouse grid to
choose pickup and drop-off cells.

------------------------------------------------------------------------

## 4. Technical architecture

Use a clear separation of responsibilities.

``` text
Browser
┌─────────────────────────────────────────────────────┐
│ Three.js scene                                      │
│  - Warehouse floor and grid                         │
│  - Shelves / obstacles                               │
│  - Robot meshes and labels                           │
│  - Pickup / drop-off markers                         │
│  - Camera and user interaction                       │
│                                                     │
│ UI layer                                            │
│  - Simulation controls                               │
│  - Robot fleet panel                                 │
│  - Task queue                                        │
│  - Metrics                                           │
└────────────────────────┬────────────────────────────┘
                         │ HTTP JSON API
                         │ Poll state while running
┌────────────────────────▼────────────────────────────┐
│ Django + Django REST Framework                      │
│                                                     │
│ API views / serializers                              │
│  - Warehouse configuration                           │
│  - Robot and task endpoints                          │
│  - Simulation controls                               │
│  - State and metrics                                 │
│                                                     │
│ Simulation service (Python)                          │
│  - Grid and obstacle validation                      │
│  - A* pathfinding                                    │
│  - Task allocation                                   │
│  - Tick scheduler                                    │
│  - Conflict prevention                               │
│  - Metrics calculation                               │
└─────────────────────────────────────────────────────┘
```

### Recommended implementation choices

**Backend** - Python 3.12 or newer, using a version supported by the
chosen Django release. - Django. - Django REST Framework. - NumPy is
optional; ordinary Python data structures are sufficient for a small
grid. - NetworkX is optional. Prefer implementing a small, transparent
A\* routine directly so the algorithm can be explained and tested. -
SQLite for the MVP. - Django's development server for local development.

**Frontend** - Three.js. - Vanilla JavaScript modules for the smallest
initial implementation, or React if the existing frontend project
already uses it. - Vite if using a separate frontend application. -
HTML/CSS for dashboard panels. - Fetch API for backend communication.

**Communication** - REST API with JSON. - Poll the simulation state
every 250--500 ms while the simulation is running. - Do not add Django
Channels/WebSockets in the MVP. Consider WebSockets only if polling
becomes a demonstrated limitation.

### Important simulation timing decision

The backend owns simulation truth. The frontend must not independently
decide robot movement or task completion.

The frontend sends commands and renders the state returned by Django.
The backend advances the simulation by discrete ticks. A polling request
may return the latest state and metrics.

For a simple MVP, expose a `step` endpoint and let the frontend request
one or more simulation steps on a controlled interval. Avoid relying on
a long-running background thread inside a Django request. A later
production architecture can move the simulation loop to a worker
process.

------------------------------------------------------------------------

## 5. Coordinate system and warehouse model

Use a discrete 2D grid for simulation logic and map it to a 3D X-Z plane
in Three.js.

### Grid coordinates

-   `x` increases from left to right.
-   `y` increases from top to bottom in backend grid coordinates.
-   Each cell is either traversable or blocked.
-   A robot occupies exactly one grid cell at a time.
-   A robot can move one cell per simulation tick: up, down, left or
    right.
-   Diagonal movement is disabled in the MVP to simplify collision and
    path validation.

### Grid-to-Three.js mapping

For a cell `(x, y)`, map its centre to:

``` js
const worldX = x * cellSize;
const worldZ = y * cellSize;
```

Use the same `cellSize` consistently for the floor, grid lines,
obstacles, markers and robot positions.

The warehouse floor should be centred around the origin if convenient,
but the coordinate conversion must be centralized in one frontend
utility function. Do not scatter coordinate offsets throughout rendering
code.

### Suggested default map

-   Width: 16 cells.
-   Height: 12 cells.
-   Aisles should remain wide enough for visible robot movement.
-   Shelves are static blocked cells.
-   Ensure there are several valid routes between task points.

Create a deterministic default map so screenshots and tests are
reproducible.

------------------------------------------------------------------------

## 6. Backend domain model

Use Django models for the persistent configuration and current
simulation state. Keep pathfinding and tick logic in ordinary Python
service modules, not in model methods or API views.

Suggested app name: `simulation`.

### Warehouse

Fields: - `id` - `name` - `width` - `height` - `created_at`

### Obstacle

Fields: - `id` - `warehouse` (foreign key) - `x` - `y` - `kind` (for
example `SHELF`, `WALL`) - Unique constraint on `(warehouse, x, y)`

### Robot

Fields: - `id` - `warehouse` (foreign key) - `name` - `x` - `y` -
`status` - `assigned_task` (nullable foreign key to Task) - `path` (JSON
list of grid coordinates, or keep transiently in the simulation state if
simpler) - `distance_travelled` - `created_at`

### Task

Fields: - `id` - `warehouse` (foreign key) - `pickup_x` - `pickup_y` -
`dropoff_x` - `dropoff_y` - `status` (`PENDING`, `ASSIGNED`,
`IN_PROGRESS`, `COMPLETED`, `FAILED`) - `assigned_robot` (nullable
foreign key) - `created_at` - `completed_at` (nullable)

### SimulationSession

Fields: - `id` - `warehouse` (foreign key) - `status` (`STOPPED`,
`RUNNING`, `PAUSED`) - `tick` - `started_at` (nullable) - `updated_at`

**MVP simplification:** If storing a full session model makes the first
day too long, keep one active simulation per warehouse and store the
minimum required state. Do not introduce a generic simulation framework.

Use Django migrations and constraints. Validate that coordinates are
within the warehouse and that robots, obstacles, pickups and drop-offs
do not occupy invalid or blocked cells.

------------------------------------------------------------------------

## 7. Simulation engine design

Suggested backend structure:

``` text
backend/
├── manage.py
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── ...
└── simulation/
    ├── models.py
    ├── serializers.py
    ├── views.py
    ├── urls.py
    ├── services/
    │   ├── grid.py
    │   ├── pathfinding.py
    │   ├── task_allocator.py
    │   ├── movement.py
    │   ├── engine.py
    │   └── metrics.py
    └── tests/
        ├── test_grid.py
        ├── test_pathfinding.py
        ├── test_task_allocator.py
        └── test_engine.py
```

### 7.1 Grid and validation

Responsibilities: - Check whether a coordinate is inside the
warehouse. - Check whether a cell is blocked. - Return valid orthogonal
neighbours. - Validate that task endpoints are traversable. - Keep grid
rules independent from Django HTTP code.

### 7.2 A\* pathfinding

Implement A\* using Manhattan distance:

``` python
def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])
```

Use four-directional movement. Each move has a cost of 1.

Return a list of coordinates from the next cell after the robot's
current position through the destination. Return an empty or explicit
no-path result when the destination cannot be reached. Define this
contract clearly and test it.

### 7.3 Task allocation

MVP policy: 1. Find pending tasks. 2. Find idle robots. 3. For each idle
robot, calculate the Manhattan distance to each pending task's pickup.
4. Assign the closest available task. 5. Calculate an A\* route to the
pickup. 6. Mark the task as assigned and the robot as `TO_PICKUP`.

This greedy policy is intentionally simple. Document that it is not
globally optimal.

Prevent the same task from being assigned twice.

### 7.4 Robot task lifecycle

A robot assigned a task follows this lifecycle:

``` text
IDLE
  │ task assigned
  ▼
TO_PICKUP
  │ reaches pickup
  ▼
TO_DROPOFF
  │ reaches destination
  ▼
IDLE
```

At the pickup cell: - Mark the task `IN_PROGRESS`. - Calculate a new
route to the drop-off. - Change robot status to `TO_DROPOFF`.

At the drop-off cell: - Mark the task `COMPLETED`. - Set
`completed_at`. - Clear the robot's assigned task and path. - Return the
robot to `IDLE`. - Allow the allocator to assign another pending task.

If no path exists, mark the task `FAILED` or leave it pending with a
clear error policy. Do not silently teleport a robot.

### 7.5 Tick and movement processing

A tick should be deterministic and follow a defined sequence:

1.  Allocate pending tasks to idle robots.
2.  Determine each active robot's proposed next cell.
3.  Resolve movement conflicts.
4.  Apply accepted moves.
5.  Update distance travelled and robot statuses.
6.  Check pickup and delivery completion.
7.  Allocate newly available robots if desired.
8.  Increment the session tick and calculate metrics.

Keep the first implementation deterministic. Use a stable robot
ordering, such as robot ID, when resolving ties.

### 7.6 Conflict prevention

At minimum, prevent two robots from moving into the same destination
cell during a tick.

For each tick: - Collect proposed next cells. - Group proposals by
destination. - If multiple robots request the same cell, allow one
according to a deterministic priority rule and make the others wait. -
Also prevent a robot from entering a cell currently occupied by another
robot unless that robot is confirmed to vacate it in the same tick and
the movement rule explicitly supports that case.

For the safest MVP, use conservative occupancy rules: a robot cannot
enter a cell occupied at the start of the tick, even if the occupant
intends to move. This can create temporary waits but avoids swaps and
many collision cases.

Track a `wait_events` or `conflict_events` metric. Distinguish a blocked
move from a physical collision: the MVP should prevent collisions, not
simulate impacts.

### 7.7 Metrics

Calculate at least: - Total robots. - Idle robots. - Active robots. -
Pending tasks. - Assigned/in-progress tasks. - Completed tasks. - Failed
tasks. - Total distance travelled (sum of accepted cell moves). -
Wait/conflict events. - Current simulation tick.

Avoid claiming that a tick count equals real-world seconds unless a
fixed simulation tick duration is explicitly defined.

------------------------------------------------------------------------

## 8. REST API contract

Use `/api/` as the API prefix. Return consistent JSON responses and
meaningful HTTP status codes.

### Initial state

`GET /api/warehouse/`

Returns warehouse dimensions, obstacles, robots, tasks, simulation
status and metrics. This should be sufficient for the frontend to render
the initial scene.

Example response shape:

``` json
{
  "warehouse": {
    "id": 1,
    "name": "Main Warehouse",
    "width": 16,
    "height": 12
  },
  "obstacles": [
    {"x": 4, "y": 3, "kind": "SHELF"}
  ],
  "robots": [
    {
      "id": 1,
      "name": "Robot 01",
      "x": 1,
      "y": 1,
      "status": "IDLE",
      "assigned_task": null,
      "distance_travelled": 0,
      "path": []
    }
  ],
  "tasks": [],
  "simulation": {
    "status": "STOPPED",
    "tick": 0
  },
  "metrics": {}
}
```

### Simulation controls

-   `POST /api/simulation/start/`
-   `POST /api/simulation/pause/`
-   `POST /api/simulation/resume/`
-   `POST /api/simulation/reset/`
-   `POST /api/simulation/step/`

`step` should advance a bounded number of ticks, defaulting to one.
Validate the requested count and impose a small maximum to prevent
expensive requests.

### Task management

-   `POST /api/tasks/` --- create a pickup/drop-off task.
-   `GET /api/tasks/` --- list tasks.
-   `POST /api/tasks/{id}/cancel/` --- optional if time permits.

### Warehouse editing

-   `POST /api/obstacles/` --- add an obstacle.
-   `DELETE /api/obstacles/{id}/` --- remove an obstacle.

Do not allow map edits that invalidate robot positions or active task
endpoints.

### State updates

`GET /api/simulation/state/`

Return the latest robot positions, paths, statuses, tasks and metrics.
Keep the response compact. The frontend can poll this endpoint while
running.

**Important:** Start/pause/resume/reset/step must have clear semantics.
In particular, `start` should not create duplicate simulation loops. In
the polling-based MVP, `start` changes the session state; the frontend
then calls `step` at a controlled interval.

------------------------------------------------------------------------

## 9. Frontend structure and Three.js implementation

Suggested separate frontend:

``` text
frontend/
├── index.html
├── package.json
├── vite.config.js
└── src/
    ├── main.js
    ├── api/
    │   └── simulationApi.js
    ├── scene/
    │   ├── createScene.js
    │   ├── warehouseRenderer.js
    │   ├── robotRenderer.js
    │   ├── markerRenderer.js
    │   └── cameraControls.js
    ├── ui/
    │   ├── controls.js
    │   ├── fleetPanel.js
    │   ├── taskPanel.js
    │   └── metricsPanel.js
    ├── styles/
    │   └── main.css
    └── utils/
        └── coordinates.js
```

### Three.js scene

Create: - `Scene` - `PerspectiveCamera` - `WebGLRenderer` - Ambient and
directional lighting - Warehouse floor plane - Grid lines - Shelf
meshes - Robot meshes - Pickup/drop-off markers - Optional path lines

Use simple geometry. A robot can be a low rectangular chassis with a
contrasting top marker and a text label rendered through HTML overlays
or sprites. Avoid spending MVP time on detailed robot models.

### Robot rendering

Maintain a mapping from backend robot IDs to Three.js objects.

When a new state arrives: - Find the corresponding robot mesh. - Convert
its grid coordinate to world coordinates. - Update its target
position. - Animate smoothly toward the new target using
interpolation. - Update its colour or status indicator. - Update route
visualization if the robot is selected.

The rendered position is visual interpolation only. The backend grid
coordinate remains authoritative.

### Frontend polling

While the simulation status is `RUNNING`: 1. Call the step endpoint on a
controlled interval. 2. Fetch or use the returned updated state. 3.
Update the scene and dashboard. 4. Stop stepping when paused or stopped.

Avoid overlapping requests. If one step request is still pending, do not
send another. Keep polling/step timing logic in one place and clean it
up when the app is reset or disposed.

### User interactions

For the MVP: - Orbit, pan and zoom the camera. - Select a robot to
inspect it. - Highlight the selected robot's route. - Create tasks using
coordinate inputs or a simple cell-selection mode. - Add/remove
obstacles before starting the simulation.

Do not make every object clickable if it does not serve a core workflow.

------------------------------------------------------------------------

## 10. Validation and test plan

The simulation engine must be testable without launching Three.js or
making HTTP requests.

### Unit tests

**Grid** - Reject out-of-bounds coordinates. - Reject blocked cells. -
Return only valid orthogonal neighbours.

**A**\* - Find a path on an empty grid. - Route around obstacles. -
Return no path when destination is enclosed. - Never include blocked
cells. - Verify path endpoints and path length.

**Task allocation** - Assign a pending task to an idle robot. - Prefer
the nearest pickup under the chosen distance rule. - Never assign one
task to two robots. - Do not assign tasks to offline or busy robots.

**Movement** - Advance a robot by at most one cell per tick. - Never
move into a blocked cell. - Prevent two robots from entering the same
cell in one tick. - Count accepted moves, not proposed moves, in
distance travelled. - Increment wait/conflict events when a robot is
prevented from moving.

**Task lifecycle** - Robot transitions from pickup to drop-off. - Task
becomes completed at the correct destination. - Robot returns to idle
after delivery. - No-path tasks follow the documented failure policy.

### Manual acceptance checklist

-   [ ] The default warehouse renders correctly.
-   [ ] Robots appear at their backend-defined coordinates.
-   [ ] User can create a valid task.
-   [ ] User cannot create a task on a blocked/out-of-bounds cell.
-   [ ] Start begins advancing simulation ticks.
-   [ ] Pause stops further steps.
-   [ ] Resume continues from the current state.
-   [ ] Reset restores the deterministic initial state.
-   [ ] Robots collect and deliver packages.
-   [ ] Robots do not overlap in the same grid cell.
-   [ ] Metrics update as the simulation progresses.
-   [ ] Browser refresh reconstructs the current state from the backend.

------------------------------------------------------------------------

## 11. One-day build plan

The time plan is aggressive. Prioritize a complete end-to-end flow over
visual polish.

### Hour 1: Project setup and domain model

-   Create Django project and `simulation` app.
-   Install Django REST Framework.
-   Define warehouse, obstacle, robot, task and session models.
-   Run migrations.
-   Seed one deterministic warehouse and three robots.

### Hour 2: Core algorithms

-   Implement grid validation.
-   Implement and test A\*.
-   Implement nearest-robot task assignment.
-   Keep algorithms independent from Django views.

### Hour 3: Simulation engine

-   Implement robot task lifecycle.
-   Implement one-cell-per-tick movement.
-   Add conservative conflict prevention.
-   Implement metrics.
-   Write essential unit tests.

### Hour 4: API

-   Add initial-state and state endpoints.
-   Add task creation.
-   Add start, pause, resume, reset and step endpoints.
-   Verify the complete simulation using API requests before starting
    the frontend.

### Hours 5--6: Three.js frontend

-   Set up Vite and Three.js.
-   Render the floor, grid, shelves, robots and markers.
-   Load initial state from Django.
-   Add camera controls.
-   Add robot selection and route highlighting if time permits.

### Hour 7: Connect and demonstrate

-   Connect task creation and simulation controls.
-   Implement controlled step requests while running.
-   Animate returned robot positions.
-   Display fleet status and metrics.
-   Test the complete pickup-to-delivery flow.

### Hour 8: Stabilize and document

-   Fix high-priority bugs.
-   Capture screenshots or a short screen recording.
-   Write the README with equations, algorithms, limitations and test
    results.
-   Add setup instructions and sample data.

If time runs short, cut visual flourishes, obstacle editing and optional
cancellation before cutting algorithm tests or the end-to-end delivery
flow.

------------------------------------------------------------------------

## 12. Development setup

Use two local processes during development.

### Backend

``` bash
python -m venv .venv
# Activate the virtual environment for your operating system.
pip install django djangorestframework django-cors-headers
django-admin startproject config backend
cd backend
python manage.py startapp simulation
python manage.py migrate
python manage.py runserver
```

Add the `simulation` app, REST framework and CORS configuration to
Django settings. Restrict CORS to the local frontend origin during
development; do not allow every origin by default.

### Frontend

``` bash
npm create vite@latest frontend -- --template vanilla
cd frontend
npm install
npm install three
npm run dev
```

Configure the frontend API base URL through an environment variable, for
example `VITE_API_BASE_URL`. Do not hardcode production secrets or
credentials in frontend code.

------------------------------------------------------------------------

## 13. Engineering quality requirements

-   Keep the simulation engine deterministic where possible.
-   Keep pathfinding and movement logic separate from Django views.
-   Use clear type hints and descriptive names in Python.
-   Validate all API input on the backend.
-   Do not trust frontend-supplied robot positions or task statuses.
-   Use database transactions around state-changing operations where
    appropriate.
-   Prevent concurrent step requests from advancing the same simulation
    simultaneously.
-   Add tests for pathfinding, task lifecycle and collision prevention.
-   Keep the UI responsive and show API errors in a useful way.
-   Do not claim collision-free multi-agent path planning beyond the
    conservative rules actually implemented.
-   Document simplifying assumptions and known limitations.

For the MVP, a single-user local demonstration is acceptable. Before
public deployment, revisit authentication, authorization, concurrency,
rate limiting, persistent simulation scheduling, database choice and
operational monitoring.

------------------------------------------------------------------------

## 14. Future extensions

Only after the MVP works:

1.  Battery consumption and charging stations.
2.  Robot speed and different movement costs.
3.  Priority-based task allocation.
4.  Dynamic obstacles.
5.  More advanced multi-agent pathfinding, such as Conflict-Based Search
    (CBS).
6.  Warehouse heatmaps and congestion analysis.
7.  Configurable warehouse layouts and saved scenarios.
8.  Simulation replay and experiment comparison.
9.  WebSocket state updates using Django Channels.
10. Robot kinematic models and continuous motion.
11. Sensor simulation, localization and mapping.
12. Exportable experiment reports.

These extensions can turn the MVP into a stronger computational robotics
portfolio project.

------------------------------------------------------------------------

## 15. Definition of done

The MVP is complete when a user can open the web application, see a 3D
warehouse containing at least three robots, create multiple
pickup-and-delivery tasks, start the simulation and watch the robots
complete those tasks using backend-computed A\* paths. The application
must prevent same-cell movement conflicts and show live task and fleet
metrics.

A polished scene without a working simulation engine does not meet the
definition of done.

------------------------------------------------------------------------

# Codex handoff prompt

You are taking over implementation of the **Warehouse Robot Fleet
Simulator** described in this document.

Read this entire specification before writing code. Treat it as the
source of truth for the MVP scope, architecture, simulation rules, API
contract and acceptance criteria.

## How to work

1.  First inspect the existing repository and report its current
    structure, framework choices and any existing code that should be
    preserved.
2.  Identify missing information or architectural conflicts. Ask only
    questions that genuinely block implementation; otherwise state
    reasonable assumptions and proceed.
3.  Propose a concise implementation sequence, then implement the
    project end to end.
4.  Build the Python simulation engine first and test it independently
    of the frontend.
5.  Implement the Django REST API around the tested engine.
6.  Build the Three.js frontend and connect it to the API.
7.  Run backend tests and frontend/build checks. Fix errors rather than
    merely reporting them.
8.  Finish with exact local setup/run commands, implemented features,
    tests performed and known limitations.

## Non-negotiable requirements

-   Django and Python own simulation state and all robotics logic.
-   Three.js renders the warehouse and robot state; it must not
    independently calculate authoritative robot movement.
-   Use a discrete grid, four-directional movement and A\* with
    Manhattan distance.
-   Implement nearest-available-robot task assignment.
-   Implement pickup-to-drop-off task lifecycle.
-   Prevent two robots from occupying the same destination cell in a
    tick. Use the conservative occupancy rule described in this
    specification.
-   Provide start, pause, resume, reset and step controls.
-   Provide a usable 3D warehouse view and a compact fleet/task/metrics
    dashboard.
-   Keep the implementation within the defined MVP. Do not add unrelated
    features or overengineer it.
-   Do not leave mock buttons or UI controls that appear functional but
    do nothing.
-   Do not fabricate test results or claim features are complete unless
    they have been implemented and verified.
-   Preserve a clean separation between Django API, simulation services
    and frontend rendering.

## Implementation priorities

**P0:** Working backend simulation, A\*, task lifecycle, collision
prevention, essential tests.\
**P1:** Three.js scene, API integration, controls and live metrics.\
**P2:** Visual polish, obstacle editing, route highlighting and
documentation.

If a deadline forces trade-offs, complete P0 and P1 before optional
polish.

Start by inspecting the repository. Do not assume it is empty.
