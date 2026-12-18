"""Evaluate conceptual commercial transports under identical service assumptions."""

from collections import Counter
from decimal import Decimal
from itertools import product
from math import exp, isclose
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PLAN = json.loads((HERE / "protocol.json").read_bytes())
INPUTS = [Path(__file__).resolve(), HERE / "protocol.json"]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encode(data):
    return (json.dumps(data, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()



def mass_check(fixed, climb_fraction, exponent, tank, battery, departure):
    # Independent closed expression for the fixed point, with Decimal arithmetic.
    def d(x):
        return Decimal(str(x))

    burn = (d(climb_fraction) + d(exponent) if battery else
            1 - (1 - d(climb_fraction)) * (-d(exponent)).exp())
    solution = d(fixed) / (1 - burn * (1 + d(tank)))
    require(isclose(float(solution), departure, rel_tol=1e-8), "mass solution")


def assess(km, scenario, body, carrier):
    shell = PLAN["geometry"][body]
    tech = PLAN["technology"][carrier]
    stress = PLAN["scenarios"][scenario]
    novel = body != "tube"
    unfold = scenario == "no_fold"
    gate = shell["span_m"] if unfold else shell["gate_m"]
    base = shell["base_kg"] * (stress["novel_structure_factor"] if novel else 1)
    dry = base + (0 if unfold else shell["fold_kg"])
    fixed = dry + PLAN["passengers"] * PLAN["kg_per_passenger"]
    ld = shell["ld"] * (stress["novel_ld_factor"] if novel else 1)
    battery = carrier == "battery_fan"
    energy = tech["usable_MJ_kg" if battery else "LHV_MJ_kg"]
    specific = tech["efficiency"] * energy * 1e6
    climb = 9.80665 * PLAN["climb_m"] / specific
    trip = 9.80665 * 1000 * (km + PLAN["reserve_km"]) / (ld * specific)
    burn = climb + trip if battery else 1 - (1 - climb) * exp(-trip)
    tank = tech["tank_kg_kg"]
    row = dict(km=km, scenario=scenario, airframe=body, carrier=carrier, gate_span_m=gate,
               ld=round(ld, 5), dry_kg=round(dry, 3))
    if (1 + tank) * burn >= 1:
        return row | {"failed": ["no_positive_mass_solution"]}
    departure = fixed
    for step in range(1, 2001):
        next_mass = fixed + departure * burn * (1 + tank)
        if abs(next_mass - departure) < 1e-11 * next_mass:
            departure = next_mass
            break
        departure = next_mass
    else:
        return row | {"failed": ["iteration_limit"]}
    mass_check(fixed, climb, trip, tank, battery, departure)
    fuel = departure * burn
    volume = fuel * (1 + tech["volume_fraction"]) / tech["density_kg_m3"]
    reserve_fraction = PLAN["reserve_km"] / (km + PLAN["reserve_km"])
    reserve = (trip * reserve_fraction if battery else
               (1 - climb) * (exp(-trip * (1 - reserve_fraction)) - exp(-trip)))
    require(0 < reserve < burn, "reserve inside gross mission")
    cost = energy * fuel / 3.6 * tech["EUR_kWh"] if battery else fuel * tech["EUR_kg"]
    failed = []
    if departure > PLAN["mass_limit_kg"]:
        failed.append("mass")
    if volume > PLAN["installed_storage_m3"]:
        failed.append("volume")
    if gate > PLAN["gate_limit_m"]:
        failed.append("gate")
    return row | dict(departure_kg=round(departure, 3), storage_kg=round(fuel, 3),
                      storage_m3=round(volume, 4), reserve_MJ=round(reserve * departure * energy, 3),
                      MJ_passenger_km=round(fuel * energy / (km * PLAN["passengers"]), 7),
                      energy_cost_EUR=round(cost, 2), failed=failed, iterations=step)


def campaign(pilot):
    routes = PLAN["pilot_routes_km" if pilot else "main_routes_km"]
    scenarios = ["design"] if pilot else PLAN["scenarios"]
    rows, pairs = [], []
    pass_counts = Counter()
    for km, scenario, carrier in product(routes, scenarios, PLAN["technology"]):
        group = {k: assess(km, scenario, k, carrier) for k in PLAN["geometry"]}
        rows.extend(group.values())
        pass_counts[carrier] += sum(not r["failed"] for r in group.values())
        reference = group["tube"]
        for key in ("slender", "blended"):
            other = group[key]
            reduction = None
            if not (other["failed"] or reference["failed"]):
                reduction = 100 * (1 - other["MJ_passenger_km"] / reference["MJ_passenger_km"])
            pairs.append({"km": km, "scenario": scenario, "carrier": carrier, "airframe": key,
                          "savings_pct": round(reduction, 4) if reduction is not None else None})
    require(len(rows) == (9 if pilot else 144), "scheduled denominator")
    contrasts = {}
    for key in ("slender", "blended"):
        arm = [p for p in pairs if p["carrier"] == "jet" and p["airframe"] == key]
        matched = [p["savings_pct"] for p in arm if p["savings_pct"] is not None]
        contrasts[key] = {"scheduled": len(arm), "matched": len(matched),
                          "at_least_5pct": sum(x >= 5 for x in matched),
                          "range_pct": [min(matched), max(matched)] if matched else None}
    return {"summary": {"scheduled": len(rows), "passes": dict(pass_counts),
                        "jet_comparisons": contrasts}, "rows": rows, "comparisons": pairs}

def main():
    parser = argparse.ArgumentParser(description=PLAN["hypothesis"])
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("pilot", "capture", "verify"):
        mode.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    bindings = {str(f.relative_to(REPO)): digest(f) for f in INPUTS}
    data = {"study": PLAN["study"], "version": PLAN["version"], "inputs_sha256": bindings,
            "evidence": PLAN["evidence"], "pilot": campaign(True)}
    if args.pilot:
        print(json.dumps(data["pilot"]["summary"], sort_keys=True))
        return
    data["main"] = campaign(False)
    require(bindings == {str(f.relative_to(REPO)): digest(f) for f in INPUTS}, "inputs changed")
    path = HERE / "result.json"
    payload = encode(data)
    if args.capture:
        with path.open("xb") as file:
            file.write(payload)
    require(path.read_bytes() == payload, "replay differs from first capture")
    print(json.dumps(data["main"]["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
