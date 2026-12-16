# Warehouse Robot Fleet Simulator — Mechanical Engineering Basis

## 1. Purpose and engineering scope

This document defines the mechanical-engineering interpretation of the Warehouse Robot Fleet Simulator. It explains what the simulated robots, warehouse grid, shelves, payloads, routes, and conflicts represent in physical terms. It also identifies the calculations and validation work that would be required before translating the simulation into a real autonomous mobile robot (AMR) system.

The simulator is intentionally a discrete, software-only abstraction. A robot occupies one grid cell and can move to one orthogonally adjacent cell during a simulation tick. That abstraction is useful for studying fleet flow, route availability, task allocation, aisle congestion, and high-level collision avoidance. It is not a rigid-body, multibody, tyre-contact, structural, or vehicle-dynamics model.

Accordingly, the simulation can answer questions such as:

- Can the proposed warehouse layout provide connected routes between stations?
- How does shelf placement affect travel distance and congestion?
- How many robots are simultaneously active, idle, or waiting?
- Where do route conflicts occur under a given dispatch policy?
- How efficiently are pickup-and-delivery tasks completed?

It cannot, without additional engineering models and measured parameters, establish:

- whether a motor has sufficient torque;
- whether a chassis or shelf is structurally adequate;
- whether a payload will remain stable during braking or cornering;
- whether wheels will maintain traction on a particular floor;
- whether stopping distances satisfy an applicable safety standard;
- whether sensors can detect all relevant obstacles;
- whether a proposed machine is safe to manufacture or operate.

The model should therefore be treated as a material-flow and kinematic planning environment, not as evidence of physical design certification.

---

## 2. Physical system represented

The conceptual system consists of a fleet of compact, low-profile AMRs operating on a level warehouse floor. Each robot transports a package or load carrier between a pickup cell and a drop-off cell while navigating around fixed storage racks and other blocked areas.

A representative real machine could use one of several mechanical architectures:

1. **Differential-drive AMR:** two independently driven wheels on a common axle, supported by one or more passive castors. This is the simplest interpretation of the simulator because it can turn in place and does not require a steering radius in the planning grid.
2. **Dual-drive with stabilizing castors:** two central drive wheels and four lightly loaded swivel castors. This can provide a stable rectangular footprint, but floor unevenness and wheel-load distribution require careful suspension or compliance design.
3. **Omnidirectional platform:** mecanum or omni wheels permit lateral travel, but the present simulation does not model lateral or diagonal moves. Such a drivetrain would add cost, vibration, roller wear, and control complexity without being represented by the current movement rules.
4. **Steered vehicle or forklift-style platform:** this requires finite turning radii, swept-path analysis, heading state, reversing logic, and possibly mast/load stability calculations. The present cell-to-cell model is not sufficient for that architecture.

For consistency with the existing simulation rules, the preferred physical analogue is a differential-drive, zero-turn-capable AMR carrying a payload within its wheelbase and chassis footprint.

---

## 3. Reference coordinate system

The warehouse is represented by a horizontal Cartesian grid:

- `x` increases across the warehouse from left to right;
- `y` identifies rows from top to bottom on the plan view;
- physical height is normal to the warehouse floor;
- each grid coordinate denotes the centre of a square cell;
- robot motion is restricted to the four cardinal directions.

If one cell has physical side length \(L_c\), the centre of cell \((x,y)\) can be interpreted mechanically as:

\[
X = xL_c, \qquad Y = yL_c
\]

The selected value of \(L_c\) is one of the most important physical assumptions. It must be large enough to contain the robot footprint, localization tolerance, control error, obstacle-position tolerance, and the required safety clearance.

For a robot with overall width \(W_r\) and length \(L_r\), a basic cell-size condition is:

\[
L_c \geq \max(W_r,L_r) + 2C_s
\]

where \(C_s\) is the minimum static clearance on each side. In a real facility, \(C_s\) is not merely visual spacing; it must include construction tolerances, rack deformation, wheel-slip error, localization uncertainty, load overhang, floor markings, protective guarding, and the required operational safety margin.

The default 16-by-12 grid therefore describes topology, not a fixed building size. For example, choosing a 1.0 m cell would represent a nominal 16 m by 12 m operating region, while a 1.5 m cell would represent 24 m by 18 m. No dimensional conclusion should be drawn until the cell scale is explicitly assigned.

---

## 4. Robot mechanical envelope

### 4.1 Footprint

Although the simulator stores a robot at one point, a real robot occupies an area. The mechanical footprint includes:

- chassis bodywork;
- wheels and castors throughout steering motion;
- bumpers and protective skirts;
- payload and any payload overhang;
- lifting, conveyor, roller, or docking hardware;
- sensor housings and protruding connectors;
- deformation and manufacturing tolerances.

The planning envelope should be based on the largest swept footprint in normal operation, not only the bare chassis outline. If a load can be misaligned on the deck, its worst credible offset must also be included.

For a rectangular robot turning in place, a conservative circular swept radius about its geometric centre is:

\[
R_{swept} = \frac{1}{2}\sqrt{L_r^2 + W_r^2} + C_s
\]

The corresponding turning area must remain clear even if the destination cell itself appears unoccupied. The current point-cell model does not test corner sweep, so diagonally adjacent racks could be physically struck during an in-place rotation unless the layout is inflated by the swept radius.

### 4.2 Height envelope

Robot height matters at rack undersides, conveyors, fire doors, lifts, mezzanines, and other overhead restrictions. The maximum operating height should include:

- chassis height;
- fully loaded payload height;
- maximum lift stroke, if fitted;
- antennae, beacons, and sensors;
- suspension travel and floor variation;
- a defined overhead clearance.

The current grid has no vertical-clearance state. Every traversable cell implicitly assumes unlimited and uniform usable height. Any real deployment would require a separate clearance map if overhead constraints exist.

### 4.3 Mass properties

The fundamental mass cases are:

- unladen robot mass \(m_r\);
- nominal payload mass \(m_p\);
- maximum payload mass;
- off-centre payload cases;
- raised-payload cases, if a lifting mechanism is present.

Total operating mass is:

\[
m = m_r + m_p
\]

The centre of gravity (CoG) must be evaluated for each significant load case. Payload position can change wheel normal forces, available traction, steering response, castor stability, structural stress, and rollover margin. A payload-centred assumption is acceptable for the simulator but must not become an unexamined mechanical-design assumption.

---

## 5. Locomotion and drivetrain interpretation

### 5.1 Differential-drive kinematics

For a differential-drive robot with wheel radius \(r\), left and right wheel angular speeds \(\omega_L\) and \(\omega_R\), and drive-wheel track \(b\):

\[
v = \frac{r}{2}(\omega_R + \omega_L)
\]

\[
\dot{\theta} = \frac{r}{b}(\omega_R - \omega_L)
\]

Equal wheel speeds produce straight motion. Equal and opposite wheel speeds produce an ideal turn about the midpoint of the drive axle. Real performance is affected by tyre deformation, floor friction, wheel-radius mismatch, gearbox backlash, castor forces, and payload distribution.

The simulator omits heading and treats a ninety-degree change of travel direction as immediately feasible. Physically, that transition requires either an in-place rotation or a curved manoeuvre. Time, energy, swept area, and tyre scrub associated with turning are therefore absent from route cost.

### 5.2 Tractive force

On a level floor, a first-order drive-force estimate is:

\[
F_{drive} = ma + C_{rr}mg + F_{misc}
\]

where:

- \(a\) is commanded acceleration;
- \(C_{rr}\) is the rolling-resistance coefficient;
- \(g\) is gravitational acceleration;
- \(F_{misc}\) includes bearing drag, seals, cable carriers, and other losses.

On a slope of angle \(\alpha\), include the grade force:

\[
F_{grade} = mg\sin\alpha
\]

The required continuous wheel torque, before applying service factors, is approximately:

\[
T_{wheel} = \frac{F_{drive}r}{n_d\eta_d}
\]

where \(n_d\) is the number of driven wheels sharing the load and \(\eta_d\) is drivetrain efficiency. Peak torque must cover acceleration, breakaway resistance, threshold crossings, turning scrub, and credible overloads. Motor, gearbox, shaft, key, bearing, and wheel-interface ratings must all be checked separately.

### 5.3 Traction limit

Commanded drive or braking force cannot exceed available tyre-floor friction:

\[
F_{traction,max} = \mu N_d
\]

where \(\mu\) is the effective friction coefficient and \(N_d\) is the total normal load carried by the driven wheels. This relationship makes weight distribution critical. If passive castors carry too much load, the drive wheels may spin even when the motors provide adequate torque.

Friction should be established for the actual wheel material and worst credible floor condition, including dust, moisture, packaging debris, surface coatings, joints, and wear. A dry, clean-floor catalogue value is not a sufficient design basis.

### 5.4 Wheels and floor interaction

Wheel selection affects rolling resistance, vibration, noise, traction, wear, and transmitted shock. Relevant parameters include:

- wheel diameter and width;
- tread material and hardness;
- allowable wheel load;
- floor contact pressure;
- bearing type and sealing;
- tolerance to expansion joints and small debris;
- electrical conductivity or antistatic requirements;
- resistance to oils and cleaning chemicals.

Larger wheels generally cross joints and imperfections more easily but increase package height or drivetrain volume. Small hard wheels reduce deformation losses on smooth floors but transmit greater shocks into the chassis and payload.

The discrete grid assumes a perfectly flat, uniform surface. It does not model thresholds, slopes, drainage channels, floor waviness, local damage, or changes in friction.

---

## 6. Speed, acceleration, and stopping

One simulation tick permits at most one-cell translation. This is a logical movement limit, not a claim that every cell transition takes one physical second. If cell length is \(L_c\) and nominal tick duration is \(\Delta t\), the implied average translational speed is:

\[
v_{cell} = \frac{L_c}{\Delta t}
\]

That average hides acceleration, steady travel, deceleration, turning, docking, and dwell time. A physically meaningful time model should separately represent these phases.

For constant deceleration magnitude \(a_b\), an idealized braking distance from speed \(v\) is:

\[
d_b = \frac{v^2}{2a_b}
\]

Total stopping distance must also include detection, processing, communication, and actuator-response delays:

\[
d_{stop} = v(t_{sense}+t_{process}+t_{actuate}) + \frac{v^2}{2a_b} + C_{stop}
\]

where \(C_{stop}\) accounts for uncertainty and margin. The braking capability must be checked at maximum operating mass, minimum traction, maximum permitted speed, worst downhill grade, reduced battery voltage, and credible component degradation.

The simulator's conflict prevention reserves cells logically before applying moves. It therefore prevents modeled overlap but does not demonstrate that a physical robot could perceive a hazard and stop before contact.

---

## 7. Chassis and structural design

A physical robot chassis must provide:

- adequate strength under payload, drive, braking, lifting, and impact loads;
- sufficient stiffness to preserve wheel alignment and sensor geometry;
- fatigue resistance over the intended duty cycle;
- protected mounting for batteries, controllers, sensors, and connectors;
- maintainable access without weakening primary load paths;
- safe edges, guards, and covers;
- suitable corrosion and surface protection for the environment.

### 7.1 Primary load cases

At minimum, structural analysis should consider:

1. **Static maximum payload:** full load centred on the deck.
2. **Eccentric payload:** load displaced to the worst permitted position.
3. **Emergency braking:** payload and chassis inertia acting longitudinally.
4. **Cornering:** lateral inertial force and torsional chassis loading.
5. **Single-wheel obstacle:** one wheel climbing a joint or obstruction, twisting the frame.
6. **Caster or wheel load concentration:** uneven floor causing temporary load redistribution.
7. **Docking contact:** repeated low-speed impact or alignment force.
8. **Handling and maintenance:** jacking, lifting, tie-down, towing, and transport loads.
9. **Abnormal impact:** bumper engagement or collision at the defined design speed.

For a payload under longitudinal acceleration \(a_x\), the ideal inertial restraint force is:

\[
F_x = m_p a_x
\]

Real restraint design should apply suitable dynamic amplification and safety factors. The load deck, stops, fasteners, welds, and payload interface must carry this force without allowing the package to slide into personnel, racks, or the robot's sensors.

### 7.2 Stress, stiffness, and fatigue

Simple hand calculations can establish initial member sizes, but joints, cut-outs, wheel brackets, lifting points, and battery trays often govern. Analysis should check:

- yield and ultimate strength;
- local bearing and tear-out;
- bolt preload and slip;
- weld throat stress and fatigue category;
- frame torsion and deck deflection;
- buckling of thin plates or columns;
- repeated stress from starts, stops, turns, and floor impacts.

Deflection can be as important as stress. Excessive chassis twist can unload a drive wheel, disturb sensor calibration, cause caster flutter, or prevent accurate docking even when the frame remains below yield.

No structural capacity is represented in the current simulator.

---

## 8. Payload handling and retention

The simulation treats package pickup and drop-off as instantaneous state transitions. A physical system requires a defined payload-transfer concept, such as:

- passive deck with manual loading;
- roller or belt conveyor;
- lift table;
- pin, hook, or latch interface;
- rack-under-run lifting module;
- tote-handling mechanism;
- forklift or fork-style engagement.

Each mechanism changes the robot envelope, mass, CoG, cycle time, power demand, pinch hazards, and docking tolerances.

The payload interface should define:

- maximum mass and dimensions;
- acceptable CoG region;
- permitted overhang;
- support and contact surfaces;
- friction or positive retention;
- loading orientation;
- alignment tolerance;
- confirmation that the load is present and correctly seated;
- containment of loose or deformable packages.

For friction-only retention on a horizontal deck, resistance to sliding is approximately:

\[
F_f = \mu_p m_p g
\]

where \(\mu_p\) is the payload-to-deck friction coefficient. Positive stops or restraints are generally preferable when braking, collision, incline, or low-friction conditions could overcome this resistance.

Pickup and drop-off stations must also be mechanically compatible with the robot. Their height, stiffness, guarding, approach clearance, alignment features, and allowable contact forces should be specified. Repeated docking can cause wear and misalignment, so replaceable wear surfaces or compliant features may be appropriate.

---

## 9. Stability

### 9.1 Static stability

The combined centre-of-gravity projection must remain inside the support polygon formed by wheel-ground contact points. Stability margin decreases when:

- the payload is raised;
- the payload is offset;
- the robot travels across a slope;
- one wheel crosses an obstacle;
- braking or cornering adds inertial load;
- the floor drops away at an edge or dock.

For a simplified lateral tip model with effective support half-width \(w_s/2\) and CoG height \(h_{cg}\), the approximate lateral acceleration at incipient tip is:

\[
a_{tip} = g\frac{w_s/2}{h_{cg}}
\]

The allowable acceleration must be materially below this ideal limit and should account for suspension compliance, tyre deformation, payload movement, floor irregularity, and uncertainty.

### 9.2 Longitudinal stability

Emergency braking transfers load forward. Excessive deceleration can unload rear support points, overload front castors, destabilize a tall load, or cause payload sliding. Acceleration produces the opposite transfer. The wheelbase, CoG location, load height, and braking profile must be evaluated together.

### 9.3 Raised or cantilevered loads

If a lifting device or forks are introduced, stability becomes a primary design constraint. Load moment, mast or lift deflection, chain or actuator capacity, wheel reactions, and derated travel speed at elevation must be evaluated. The present simulator assumes no raised-load dynamics.

---

## 10. Warehouse layout and clearance engineering

### 10.1 Aisle width

An aisle must accommodate more than nominal robot width. A preliminary one-way aisle width may be expressed as:

\[
W_{aisle} \geq W_{envelope} + 2(C_{loc}+C_{control}+C_{facility}+C_{safety})
\]

where the clearance terms represent localization uncertainty, motion-control deviation, rack/building tolerance, and safety margin. Two-way passing requires the envelopes of both robots plus separation and wall clearances.

The simulator's one-robot-per-cell rule does not automatically prove that an aisle is physically wide enough. A single cell can represent an aisle only after cell dimensions and inflated obstacle boundaries are defined.

### 10.2 Obstacle inflation

Point-based route planning can be converted to finite-body planning by expanding every obstacle by the robot's effective radius. This is the configuration-space approach:

\[
R_{inflate} = R_{robot} + C_s
\]

Any grid cell intersecting the inflated obstacle region should be treated as blocked. For a non-circular robot, the turning sweep or orientation-dependent footprint may require a heading-aware model rather than one fixed inflation distance.

### 10.3 Racks and shelves

Storage racks are represented as immovable blocked cells. Real racks introduce additional concerns:

- baseplates, anchors, uprights, diagonal braces, and pallet overhang;
- rack deflection and impact damage;
- floor-level beams that may be difficult for sensors to detect;
- goods protruding beyond the nominal rack face;
- protective bollards and end-of-aisle barriers;
- pedestrian access and emergency egress;
- tolerances between drawing location and as-built position.

Blocked geometry should reflect the largest credible occupied envelope, including stored goods and guarding, rather than only the rack centreline.

### 10.4 Intersections and blind corners

Grid intersections are common conflict points. Physically, they also reduce sight lines and create simultaneous approach hazards. A robust layout may require reduced-speed zones, stop lines, mirrors, warning indicators, wider corner clearances, or traffic priority. The simulator records logical waits but does not model visibility or braking approach distance.

### 10.5 Floor requirements

The facility survey should record:

- flatness and levelness;
- slopes and transitions;
- expansion joints, drains, thresholds, and cracks;
- surface material, coating, friction, and contamination;
- allowable floor loading and point loading;
- electrical grounding or antistatic needs;
- environmental temperature, humidity, dust, and washdown exposure.

Floor defects affect vibration, traction, wheel wear, odometry, localization, payload stability, and chassis fatigue.

---

## 11. Collision and conflict mechanics

The simulator prevents two robot reference points from occupying the same destination cell in one tick. When multiple robots request that cell, a deterministic priority allows one to move while the others wait. It also conservatively prevents entry into a cell occupied at the beginning of the tick.

Mechanically, collision avoidance requires a wider set of conditions:

- robot bodies and payloads must not overlap at any time between cell centres;
- robots must not collide while rotating in adjacent cells;
- opposing robots must have adequate braking separation;
- a stationary robot must remain detectable under degraded lighting or sensor conditions;
- payload overhang and dynamic sway must remain within the protected envelope;
- humans, forklifts, pallets, fallen goods, and moving doors must be considered;
- loss of traction, actuator faults, or communication delays must not create uncontrolled motion.

A path that is conflict-free in the grid can still have a swept-volume collision. Before physical deployment, routes should be checked using continuous trajectories, vehicle footprints, velocity profiles, stopping envelopes, and the actual facility geometry.

The simulator's `WAITING` state represents a traffic hold, not an emergency stop or physical jam. Repeated waiting at one location is nevertheless useful evidence of a mechanically constrained bottleneck, narrow aisle, poorly placed station, or insufficient passing space.

---

## 12. Docking and positional repeatability

Task completion at an exact grid coordinate assumes that the robot can interface successfully with a pickup or drop-off station. Real docking accuracy depends on:

- global localization accuracy;
- wheel slip and odometry drift;
- sensor resolution and mounting stiffness;
- station geometry and installation tolerance;
- approach direction and speed;
- controller settling behavior;
- payload-transfer alignment requirements;
- chassis and station compliance.

It is useful to distinguish:

- **navigation accuracy:** ability to reach the vicinity of a station;
- **docking accuracy:** ability to achieve the final relative pose needed for transfer;
- **repeatability:** variation over repeated approaches;
- **absolute accuracy:** error relative to the facility coordinate system.

Mechanical guides such as tapered rails, chamfers, lead-ins, funnels, rollers, or compliant mounts can reduce the control precision required. These guides must be designed for expected contact force and repeated-cycle wear.

The current simulation models neither robot heading nor sub-cell position, so it cannot assess docking alignment.

---

## 13. Energy and thermal considerations

Although battery state is optional or display-only in the MVP, a physical robot requires an energy budget. Mechanical energy demand arises from:

- acceleration of robot and payload mass;
- rolling resistance;
- grade climbing;
- tyre scrub during turning;
- payload lifting or conveying;
- repeated docking contacts;
- cooling fans and auxiliary mechanisms.

Mechanical work over a travel segment is approximately:

\[
E_{mech} = \int F\,ds
\]

Electrical energy will be higher because motor, drive, gearbox, battery, and power-electronic efficiencies are below unity. Regenerative braking may recover some energy, subject to drive capability and battery acceptance limits.

Duty-cycle evaluation should include the fraction of time spent accelerating, cruising, turning, waiting, lifting, and idle. Motors and gearboxes must be checked for both peak demand and thermal RMS demand. A machine may satisfy peak torque requirements yet overheat during sustained high-throughput service.

The simulator's distance and task metrics can eventually support an energy estimator, but distance alone is insufficient because turning, acceleration, payload mass, floor condition, and auxiliary mechanisms materially affect consumption.

---

## 14. Reliability, wear, and maintainability

A fleet system accumulates cycles quickly. Mechanical design should consider:

- wheel and tread wear;
- castor bearing wear and flutter;
- gearbox and drive-bearing life;
- fastener loosening under vibration;
- cable flex life;
- bumper and docking-interface cycles;
- lift-chain, belt, roller, or actuator life;
- contamination ingress;
- corrosion and cleaning exposure;
- fatigue at welded brackets and frame discontinuities.

Maintainability provisions should include safe access to wear parts, batteries, wheels, brakes, and sensors; lifting and jacking points; towing or manual-recovery features; lockout provisions; clear inspection criteria; and replacement procedures that preserve alignment.

Fleet availability depends on more than mean component life. Recovery time and the ability to remove a failed robot without blocking an aisle are also mechanical layout concerns. Designated pull-off bays or recovery routes may prevent one failure from immobilizing the fleet.

---

## 15. Mechanical safety considerations

The simulator provides traffic-conflict prevention, not a complete safety function. A real AMR requires a formal risk assessment covering the full machine lifecycle: transport, installation, commissioning, automatic operation, loading, cleaning, maintenance, fault recovery, decommissioning, and foreseeable misuse.

Mechanical hazards can include:

- crushing between the robot and racks, walls, or other vehicles;
- trapping feet beneath a low chassis;
- shear and pinch points in lifts, conveyors, rollers, or linkages;
- impact from the robot or a shifting payload;
- payload fall or ejection;
- overturning on slopes or edges;
- stored mechanical energy in springs, raised mechanisms, or suspended loads;
- unintended motion during maintenance or towing;
- sharp edges and hot surfaces;
- structural failure following rack or vehicle impact.

Risk reduction should follow the established hierarchy: inherently safe design, engineered protective measures, and then information for use. Examples of mechanical risk reduction include rounded and compliant bodywork, limited gaps, guarded mechanisms, stable load placement, positive payload retention, speed reduction near hazards, accessible emergency stops, safety-rated protective fields, and energy isolation for service.

Applicable laws, standards, facility rules, and conformity-assessment requirements depend on jurisdiction and machine classification. They must be identified by a competent safety engineer for the actual deployment. The simulator and this document do not provide compliance certification.

---

## 16. Mechanical interpretation of simulator metrics

The simulator's metrics can inform mechanical design when interpreted carefully:

| Simulator metric | Mechanical meaning | Important limitation |
|---|---|---|
| Distance travelled | Relative wheel/chassis duty and potential wear | Omits turn distance, wheel scrub, slip, and recovery motion |
| Tick count | Discrete sequence duration | Not physical time until a validated tick duration and motion profile are defined |
| Wait/conflict events | Congestion and traffic-control demand | Does not describe braking severity or collision probability |
| Completed tasks | Payload-handling throughput | Pickup/drop-off cycle time is idealized |
| Active robots | Concurrent mechanical utilization | Does not capture motor load, payload mass, or thermal state |
| Failed tasks | Inaccessible routes or planning failure | Does not include mechanical breakdown or transfer failure |
| Robot position | Cell-level location | Does not include orientation, footprint, positioning error, or swept volume |

For early layout comparison, relative results may be more meaningful than absolute values. A proposed layout with fewer waits and shorter routes is likely mechanically preferable, but final conclusions require realistic dimensions, speeds, dwell times, and vehicle envelopes.

---

## 17. Assumptions in the present mechanical abstraction

Unless a future model explicitly states otherwise, the simulator assumes:

- a rigid, level, uniform warehouse floor;
- fixed, perfectly known obstacle geometry;
- one robot fitting entirely within one cell;
- instantaneous ninety-degree direction changes;
- no vehicle heading or turning radius;
- no acceleration, braking, momentum, slip, or vibration;
- no slope, threshold, joint, debris, or surface contamination;
- rigid and perfectly retained payloads;
- instantaneous pickup and drop-off;
- unlimited structural capacity and traction;
- identical travel cost for all traversable cells;
- no mechanical degradation, tyre wear, or component failure;
- no humans, manual vehicles, moving doors, or dynamic obstacles;
- perfect execution of every accepted grid movement;
- collision prevention based on cell occupancy rather than continuous swept volume.

These assumptions are appropriate for the stated fleet-routing MVP. They should remain visible so that high-level simulation results are not mistaken for validated machine behavior.

---

## 18. Recommended path toward physical fidelity

Mechanical fidelity should be added in controlled stages rather than by introducing arbitrary realism.

### Stage 1 — Dimensional model

- Assign physical cell dimensions.
- Define robot length, width, height, and payload envelope.
- Inflate obstacles by the robot's swept envelope and clearance.
- Identify one-way and two-way aisle requirements.
- Add station approach zones and no-turn regions.

### Stage 2 — Kinematic model

- Add robot heading.
- Represent ninety-degree turns explicitly.
- Add turn duration and orientation-dependent footprint.
- Model docking approach direction and sub-cell alignment.
- Replace point routes with continuous or piecewise-continuous paths.

### Stage 3 — Motion model

- Add maximum speed, acceleration, deceleration, and jerk.
- Use trapezoidal or S-curve velocity profiles.
- Calculate stopping envelopes.
- Assign reduced speeds to intersections, turns, docking zones, and congested areas.

### Stage 4 — Load and energy model

- Track payload mass and CoG class.
- Estimate rolling, acceleration, grade, and lifting energy.
- Add traction and stability constraints.
- Derate motion for raised, tall, eccentric, or heavy loads.

### Stage 5 — Mechanical availability model

- Add charging and maintenance downtime.
- Represent wheel, drive, or payload-transfer faults.
- Include recovery routes and blocked-robot scenarios.
- Evaluate fleet throughput with realistic availability.

### Stage 6 — Validation against hardware

- Measure acceleration, braking, turning, docking, and energy consumption.
- Characterize wheel slip and floor friction.
- Compare predicted and measured cycle times.
- Calibrate model parameters using controlled tests.
- Maintain separate parameter sets for different payload and floor conditions.

---

## 19. Mechanical verification and validation plan

Before using the model to support a physical deployment, the following evidence should be developed.

### 19.1 Dimensional verification

- Survey aisle widths, rack positions, corners, overhead restrictions, and station geometry.
- Measure robot and payload envelopes, including tolerances and deformation.
- Verify that the grid and obstacle-inflation method conservatively represent the facility.
- Perform swept-path checks for turns, intersections, docking, and recovery manoeuvres.

### 19.2 Chassis and load verification

- Verify maximum payload, eccentric load, braking, cornering, and wheel-obstacle cases by calculation or analysis.
- Conduct proof-load testing where appropriate.
- Measure chassis deflection and wheel-load distribution.
- Validate payload retention and docking contact loads.
- Inspect critical joints after representative endurance cycling.

### 19.3 Mobility verification

- Measure maximum sustainable tractive effort.
- Test starting, turning, and braking at maximum mass.
- Test worst-case slope and floor surface.
- Cross representative joints and thresholds.
- Confirm that drive wheels retain adequate normal load throughout operating cases.

### 19.4 Stability verification

- Determine combined CoG for defined payload cases.
- Check static margins on level and sloped surfaces.
- Test braking and cornering below the calculated limits.
- Validate raised-load restrictions if lifting hardware is fitted.
- Confirm protection against edges, docks, stairs, and floor openings.

### 19.5 Endurance verification

- Run repeated mission cycles with representative payloads.
- Monitor wheel wear, fastener condition, temperatures, noise, vibration, and alignment.
- Exercise docking and payload-transfer mechanisms for the intended lifecycle.
- Record failure modes and maintenance time.

### 19.6 Correlation with simulation

- Compare measured travel and turn times against modeled values.
- Compare actual stop-and-wait behavior at intersections.
- Compare route distance with wheel-encoder distance.
- Compare task throughput and docking dwell times.
- Update model parameters only from traceable measurements.

---

## 20. Mechanical design data required for a real AMR

The following parameters are intentionally not fixed by the current project and must be specified before detailed mechanical design:

### Vehicle

- overall length, width, height, and ground clearance;
- unladen mass and CoG;
- maximum payload and allowable CoG envelope;
- wheel arrangement, wheel diameter, tread, and track width;
- wheelbase and support polygon;
- maximum speed, acceleration, deceleration, and jerk;
- maximum grade and threshold height;
- operating and storage environment;
- target life, duty cycle, and availability.

### Payload interface

- package dimensions, mass distribution, and fragility;
- deck, conveyor, lift, fork, or towing interface;
- transfer height and alignment tolerance;
- restraint method and maximum transfer force;
- pickup/drop-off dwell time.

### Facility

- physical cell scale;
- minimum aisle and intersection dimensions;
- floor flatness, friction, loading, joints, and slopes;
- rack and guard geometry;
- overhead and edge hazards;
- pedestrian and manual-vehicle interactions;
- docking-station details and utility connections.

### Design criteria

- required structural safety factors;
- braking and stopping requirements;
- permissible contact and impact forces;
- noise and vibration limits;
- ingress protection and corrosion resistance;
- applicable safety and machinery regulations;
- inspection and maintenance intervals.

Without these inputs, motor sizing, frame sizing, stability limits, aisle clearances, and stopping distances can only be illustrative.

---

## 21. Summary

The Warehouse Robot Fleet Simulator represents the operational logic of multiple AMRs moving payloads through a gridded warehouse. Its mechanical value lies in layout evaluation, route connectivity, congestion identification, approximate duty estimation, and comparison of fleet operating strategies.

Its central abstraction—one robot moving between adjacent cells per tick—deliberately removes vehicle dimensions, heading, force, acceleration, traction, compliance, payload dynamics, structural capacity, and continuous collision geometry. Those omissions are acceptable for an MVP focused on fleet coordination, provided they are not interpreted as physical validation.

For translation to hardware, the next mechanical steps are to establish dimensions and load cases, define a drivetrain and payload interface, inflate obstacles using the true swept envelope, introduce velocity and stopping models, assess structure and stability, and validate the resulting model against measured prototype behavior. Only then can the simulator evolve from a fleet-flow demonstration into a mechanically grounded digital representation of a warehouse transport system.
