# AE-10 · Are alternative commercial airframes more efficient?

**The blended body cleared a 5% energy reduction in 11 of 12 matched
kerosene comparisons. The slender wing cleared it in four.** Neither
cleared every matched comparison. Each additionally missed four airport
gate comparisons when unfolding was required. This is a decision boundary
for hypothetical designs, with no calibrated geometry or fleet prediction.

## What moved the result

Every concept serves 180 passengers with bags over the same route, plus
a 350 km flown reserve. The conventional reference uses L/D 17. The
slender design trades additional structural and folding mass for L/D 19.2.
The blended concept assumes L/D 21.5 with a larger base mass penalty.
These values encode hypotheses about aerodynamics and structure.

| Comparison | Slender wing | Blended body |
|---|---:|---:|
| Pilot savings at 1,200 km | 7.82% | 15.30% |
| Range of savings across matched main cases | −3.36% to 9.49% | 4.21% to 18.22% |
| Matched kerosene cases | 12 / 16 | 12 / 16 |
| Met 5% target | 4 / 12 | 11 / 12 |

At 500 km, increasing blended base mass by 5% and reducing its assumed
L/D by 8% lowers estimated savings from 13.55% to 4.21%. An unfolded
wing spans 44 or 47 m against the assumed 36 m gate. These sensitivities
show how aerodynamic benefits can compete with structural weight and
airport compatibility. No global optimum or historical cause of
tube-and-wing persistence follows. The [NASA blended-wing history](https://www.nasa.gov/aeronautics/beyond-tube-and-wing/)
describes wind-tunnel and flight investigations. [NASA's slender-wing structural work](https://www.nasa.gov/centers-and-facilities/armstrong/nasa-pushes-new-wing-design-to-find-structural-limits/)
illustrates a distinct validation requirement. Neither supplies our input numbers.

Of 48 cases for each carrier, 40 kerosene, 13 hydrogen and zero battery
cases passed. Hydrogen exceeded the tank envelope in 31, sometimes together
with other limits. This commercial volume penalty differs from the mass
limitation in AE-03-H2's regional shaft profiles. Twenty-four battery
cases had no positive mass solution. The remaining 24 exceeded mass
limits. These branches assume equal installed propulsion hardware mass
within airframe plus a carrier-specific storage penalty. They omit
technology-dependent equipment and cooling changes, so use them as
screening bounds only.

## Model and next evidence

Net thrust times distance gives cruise work. With constant lift-to-drag
ratio, fuel mass falls exponentially with distance. For a jet, the burn
fraction is 1 − (1 − c) exp(−r), where c = gh/(ηLHV) models climb and
r = gD/(L/D × ηLHV) models cruise plus reserve. The battery instead
retains mass and spends the fraction c + r using usable specific energy.
The same departure-mass reference and passenger count apply throughout.
The solver iterates until the airframe, payload, storage and containment
ledger closes, then checks the result against a Decimal closed form.
Reported energy per passenger-km includes the reserve and divides by
scheduled service distance. Expense covers purchased mission energy only.

The next discriminating evidence would be matched aerodynamic polars,
primary-structure mass and cabin pressure loads. No handling qualities,
aeroelasticity, evacuation, pressurization, folded-wing certification,
airport integration, acquisition costs or route-specific noise limits
have been validated. Matching nominal cruise efficiency alone cannot
resolve those questions.

## Reproduction

From this directory, run `python3.12 -B run.py --verify`. The command recomputes
the pilot and main results, checks the registered invariants and compares all
bytes with [the first capture](result.json). The [protocol](protocol.json)
precedes that capture. The result records SHA-256 digests of the local inputs.
The calculations use the Python standard library offline. Each sensitivity case
is a point in the specified grid. Repeated conditions provide no additional
independent measurements.
