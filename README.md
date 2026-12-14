# Commercial airframes

[AE-10 · Alternative commercial configurations](studies/AE-10/README.md)
compares tube-and-wing, slender-wing and blended-body concepts under equal
transport demand. The main screen combines four routes, four structural
or airport scenarios and three propulsion options. It uses a thrust-work
model for large transports separate from the AE-03 shaft simulations.

## Replay

Run `python3.12 -B studies/AE-10/run.py --verify` from the repository root.
It checks mass closure and the complete archived comparison offline.
The simplified geometry and propulsion cards support sensitivity analysis
only.
