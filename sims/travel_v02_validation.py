#!/usr/bin/env python3
"""F3–F8 validation runner. F1, F2 and F6 are deliberately out of scope."""
import argparse
from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import random
from statistics import mean

import travel_v02 as T

BASE_SHA = "1ce0db17bb2684fecd0f83357bd276f73ee3b6ad48da3085edbdbf7ff34b7e14"
PATCHED_SHA = "7d22bcb032f758dda25fc3239ab3c490f4028c5d56c729207178a77f85f3af06"
BONUSES = (-2, 0, 2, 4, 7)
HORIZONS = (3, 7, 14, 21)
FIGHT_DAYS = {3, 7, 10, 14, 17, 21}
SANCTUARY_DAYS = {5, 12, 19}
# Remaining scheduled pressures are scenario inputs, not general hazard frequencies.
MARCH = {3: (10, "normal"), 6: (8, "hurried"), 7: (12, "normal"),
         10: (14, "normal"), 14: (10, "normal"), 17: (12, "normal"),
         20: (8, "hurried"), 21: (12, "normal")}


def all_fail(_name, _kind, _cause, _hour):
    return 1


def deterministic():
    # F3. A severe hardship and an exposure naming the same cold spell
    # must leave a single cold event, plus the independent burden.
    a = T.Traveler("A", 0, food_hours=48)
    cold = T.Exposure("cold", 13, Fraction(4))
    day = T.Day(Fraction(10), hardships=(("cold", 4), ("burden", 2)),
                exposures=(cold,), camp=T.Camp(food=False))
    audit = T.resolve_leg([a], day, all_fail)
    assert audit.dominant == ("burden", 2)
    assert [(event.kind, event.cause, event.dc) for event in audit.checks] == [
        ("exposure", "cold", 13), ("march", "burden", 12)]
    assert audit.dawn_gains == ("A",) and audit.party[0].fatigue == 3
    assert T.rest(audit.party[0], audit.hours, day.camp).fatigue == 3
    resupplied = T.rest(replace(a, fatigue=0), 0, T.Camp())
    relief = T.resolve_leg([resupplied], T.Day(Fraction(8)), all_fail)
    assert relief.party[0].fatigue == 0 and not relief.checks
    both = T.dawn(T.Traveler("A", 0, food_hours=48, water_hours=24))
    assert both.fatigue == 1
    assert T.dawn(T.rest(both, 0, T.Camp(food=True, water=False))).fatigue == 2
    assert T.dawn(T.rest(both, 0, T.Camp())).fatigue == 0
    assert T.dawn(T.Traveler("A", 0, food_hours=24, water_hours=23)).fatigue == 0
    assert T.dawn(T.Traveler("A", 0, food_hours=48), T.Deprivation(food_cadence=2)).fatigue == 1
    assert T.dawn(T.Traveler("A", 0, food_hours=72, food_dawns=1), T.Deprivation(food_cadence=2)).fatigue == 0

    # F4. Hold all night conditions constant to isolate the time window.
    b = T.Traveler("B", 0, fatigue=3)
    rests = [
        {"march_hours": hours, "maximum_rest_hours": 24 - hours,
         "reasons": T.rest_failures(hours, T.Camp()),
         "before": b.fatigue, "after": T.rest(b, hours, T.Camp()).fatigue}
        for hours in (16, 18)
    ]
    assert not rests[0]["reasons"] and rests[0]["after"] == 2
    assert rests[1]["reasons"] == ("under_8h_available",) and rests[1]["after"] == 3
    assert T.rest_failures(16, T.Camp(other_hours=Fraction(1, 2)))

    # F5. Exact arithmetic over both hours and d20 outcomes.
    comparisons = []
    for distance in map(Fraction, ("7.5", "10", "12.5", "15")):
        by_pace = {}
        for pace in ("normal", "hurried"):
            hours = distance / T.PACE[pace]
            checks = T.march_schedule(hours, pace)
            assert T.progress(hours, pace) == distance
            assert len({hour for hour, _ in checks}) == len(checks)
            expected = [sum((T.failure_probability(dc, bonus) for _, dc in checks), Fraction())
                        for bonus in BONUSES]
            by_pace[pace] = {"hours": float(hours), "checks": checks,
                             "expected": [float(value) for value in expected]}
        normal, hurried = by_pace["normal"], by_pace["hurried"]
        assert hurried["hours"] < normal["hours"]
        assert len(hurried["checks"]) >= len(normal["checks"])
        assert all(h >= n for h, n in zip(hurried["expected"], normal["expected"], strict=True))
        comparisons.append({"distance": float(distance), **by_pace})
    assert T.march_schedule(8, "hurried") == ((6, 10), (8, 13))
    assert T.march_schedule(16, "normal")[-1] == (16, 19)
    assert T.failure_probability(26, 7) == Fraction(9, 10)
    assert T.failure_probability(29, 7) == 1

    # F8. Forced failures show the reachable maximum for each approach.
    options = (
        ("ordinary", 8, "normal", False, False, 8, False, "Keep the normal leg and secure camp"),
        ("hurried", 8, "hurried", False, False, 8, False, "Stay Normal for the day"),
        ("two_extensions", 12, "normal", False, False, 10, False, "Stop at 10h before DC 13"),
        ("three_extensions", 14, "normal", False, False, 12, False, "Stop at 12h before DC 16"),
        ("four_extensions", 16, "normal", False, False, 14, False, "Stop at 14h before DC 19"),
        ("four_plus_exposure", 16, "normal", True, False, 14, False, "Stop at 14h"),
        ("three_plus_exposure_and_deprivation", 14, "normal", True, True, 14, True, "Resupply the preceding day"),
        ("five_extensions", 18, "normal", False, False, 16, False, "Stop by 16h to preserve the Short Rest window"),
    )
    worst = []
    for name, hours, pace, exposed, deprived, relief_hours, prior_resupply, relief_note in options:
        state = T.Traveler("A", 0, water_hours=24 if deprived else 0)
        events = (cold,) if exposed else ()
        leg = T.resolve_leg([state], T.Day(Fraction(hours), pace, exposures=events), all_fail)
        high = leg.party[0].fatigue
        alternative = T.resolve_leg([T.Traveler("A", 0) if prior_resupply else state],
                                    T.Day(Fraction(relief_hours), "normal", exposures=events), all_fail)
        current = leg.party[0]
        # Recovery branch assumes a reachable protected, supplied camp and
        # ability to assist a collapsed companion. These nights do not add tally.
        protected = T.Camp(secure=True)
        first_night = T.rest(current, leg.hours, protected)
        nights = 0
        restored = current
        while restored.fatigue:
            restored = T.rest(restored, 0, protected)
            nights += 1
        worst.append({"case": name, "peak": high, "halt_hour": int(leg.hours) if leg.halted else None,
                      "night_rough_even_if_other_conditions_met": bool(T.rest_failures(leg.hours, protected)),
                      "after_earliest_protected_night": first_night.fatigue,
                      "qualifying_short_rests_from_peak": nights, "relief": relief_note,
                      "alternate_peak": alternative.party[0].fatigue})
    assert [entry["peak"] for entry in worst] == [0, 2, 2, 3, 4, 5, 5, 5]
    assert [entry["alternate_peak"] for entry in worst] == [0, 0, 1, 2, 3, 4, 4, 4]
    b = T.Traveler("B", 0, fatigue=5, field_nights=21)
    for _ in range(6):
        b = T.rest(b, 0, T.Camp(secure=True))
    assert b.fatigue == 3 and b.field_nights == 21
    assert T.long_rest(b, 7).fatigue == T.long_rest(b, 7).field_nights == 0
    # No unconscious traveler makes another save; companions can still make
    # their own checks at the collapse timestamp.
    group = T.resolve_leg([T.Traveler("A", 0, 4), T.Traveler("B", 7)],
                          T.Day(Fraction(16)), all_fail)
    assert group.hours == 10 and [x.name for x in group.checks] == ["A", "B"]
    return {
        "engine_sha": None, "settings": {"engine": "not loaded", "uncapped": True,
                                        "hurried_first_hour": 6, "food_hours": 48, "water_hours": 24},
        "F3": {"checks": [[event.kind, event.cause, event.dc] for event in audit.checks],
               "dawn_gains": list(audit.dawn_gains), "peak": audit.party[0].fatigue,
               "after_rough": 3, "after_prevention_branch": relief.party[0].fatigue,
               "both_deprivation_triggers_total": both.fatigue},
        "F4": rests, "F5": comparisons,
        "F8": {"cases": worst, "level_after_6_safe_short_rests_with_21_night_floor": b.fatigue,
               "level_after_completed_long_rest": T.long_rest(b, 7).fatigue},
    }


@dataclass
class Member:
    travel: T.Traveler
    hp: int | None = None
    grit: int | None = None
    focus: int | None = None
    lost: bool = False


# Reference builds used in the available Asloria calibration fixtures, with
# spear and mace roles for this explicit campaign sensitivity.
# Names, Might/Acuity/Poise/Vigor, weapon, armor, shield.
PARTY = (
    ("Sword", (60, 55, 55, 55), "sword", "light", False),
    ("Shield", (55, 55, 55, 60), "sword", "medium", True),
    ("Spear", (55, 60, 55, 55), "spear", "light", False),
    ("Mace", (60, 50, 55, 60), "mace", "light", False),
)
RAIDERS = tuple((f"Raider-{i}", (52, 50, 50, 50), "mace", "light", False) for i in range(4))


def make_fighter(engine, build, member=None):
    name, attrs, weapon, armor, shield = build
    level = member.travel.fatigue if member else 0
    if level == T.COLLAPSING:
        raise ValueError("Unconscious travelers cannot enter as active fighters")
    args = dict(zip(("Might", "Acuity", "Poise", "Vigor"), attrs, strict=True))
    fighter = engine.Fighter(name, args, weapon, armor, shield=shield, grit="vigor",
                             speed=30 - 10 * int(level >= 2),
                             atk_bonus=-2 * int(level >= 3), def_bonus=-2 * int(level >= 4))
    if member:
        fighter.hp_pool, fighter.grit_pool, fighter.focus_pool = member.hp, member.grit, member.focus
    return fighter


def load_engine(path, permit_base):
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != PATCHED_SHA and not (permit_base and digest == BASE_SHA):
        raise ValueError("Supply the handoff's patched engine or explicitly opt in to the verified-base diagnostic")
    spec = importlib.util.spec_from_file_location("asloria_travel_v02_engine", path)
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    engine.HP_MODE = "mult"
    engine.MOMENTUM = False
    engine.APPLY_COMBAT_INJURIES = False
    engine.STABILIZE = False
    engine.BANDAGES = 0
    engine.START_DIST = 30
    if digest == PATCHED_SHA:
        assert engine.SHOVE_AI is False and engine.MOM_SHOVE_TRIGGER is False
    return engine, digest


def itinerary(day, sanctuary):
    hours, pace = MARCH.get(day, (8, "normal"))
    secure = day in SANCTUARY_DAYS and sanctuary
    camp = T.Camp(food=secure or day not in (4, 5, 11, 12, 18),
                  water=secure or day not in (5, 12, 19),
                  sheltered=secure or day not in (6, 13, 20),
                  no_active_threat=secure or day not in (9, 16),
                  secure=secure, sleep_hours=5 if day in (13, 20) else 6)
    cold_days = {6: 13, 13: 10, 20: 13}
    exposures = (T.Exposure("weather", cold_days[day], Fraction(4)),) if day in cold_days else ()
    hardship = (("burden", 2),) if day in (3, 10, 17) else ()
    return T.Day(Fraction(hours), pace, hardship, exposures, camp)


def recover(engine, member, camp, hours, rolls):
    old = member.travel
    member.travel = T.rest(old, hours, camp)
    reasons = T.rest_failures(hours, camp)
    if not member.lost:
        normal = make_fighter(engine, next(build for build in PARTY if build[0] == old.name))
        if member.hp is not None and not reasons:
            member.hp = min(normal.hpmax, member.hp + max(1, normal.A["Vigor"] // 10 // 2))
        if member.grit is not None and rolls[0] <= normal.A["Vigor"]:
            member.grit = min(normal.gritmax, member.grit + 1)
        if member.focus is not None and rolls[1] <= normal.A["Acuity"]:
            member.focus = min(normal.focusmax, member.focus + 1)
    return max(0, old.fatigue - member.travel.fatigue)


def trial(engine, seed, horizon, sanctuary, *, snapshot_only=False):
    party = [Member(T.Traveler(build[0], sum(engine.mod(s) for s in (build[1][0], build[1][3]))))
             for build in PARTY]
    trace, fights = [], []
    stop = "completed"
    for day_index in range(1, horizon + 1):
        day = itinerary(day_index, sanctuary)
        live = [member for member in party if not member.lost]
        def roll(name, kind, cause, hour):
            # Match rolls by day, traveler, cause, and timestamp across the paired arms.
            return random.Random(f"travel:{seed}:{day_index}:{name}:{kind}:{cause}:{hour}").randint(1, 20)

        leg = T.resolve_leg([member.travel for member in live], day, roll)
        for member, traveler in zip(live, leg.party, strict=True):
            member.travel = traveler
        entry = [member.travel.fatigue for member in live]
        trace_row = {"day": day_index, "entry": entry, "end": None, "rough": None,
                     "fatigue_recovered": 0, "dawn_gains": len(leg.dawn_gains), "secure": day.camp.secure}
        trace.append(trace_row)
        if leg.halted:
            stop = "travel_collapse"
            break
        if day_index in FIGHT_DAYS:
            allies = [make_fighter(engine, next(build for build in PARTY if build[0] == member.travel.name), member)
                      for member in live]
            enemies = [make_fighter(engine, build) for build in RAIDERS]
            random.seed(f"fight:{seed}:{day_index}")
            won, stats = engine.fight_pos(allies, enemies, maxr=60)
            if not snapshot_only:
                for member, fighter in zip(live, allies, strict=True):
                    member.hp, member.grit, member.focus = max(0, fighter.hp), fighter.grit, fighter.focus
                    member.lost = fighter.down or fighter.hp <= 0
            fights.append({"day": day_index, "levels": entry, "won": won,
                           "timeout": bool(stats.get("timeout", False)),
                           "downed": sum(fighter.down or fighter.hp <= 0 for fighter in allies)})
            if all(member.lost for member in party):
                stop = "wipe"
                break
            if not won and not snapshot_only:
                stop = "timeout" if stats.get("timeout", False) else "fight_lost"
                break
        surviving = [member for member in live if not member.lost]
        for member in surviving:
            rollers = random.Random(f"rest:{seed}:{day_index}:{member.travel.name}")
            trace_row["fatigue_recovered"] += recover(engine, member, day.camp, leg.hours,
                                                       (rollers.randint(1, 100), rollers.randint(1, 100)))
        trace_row["end"] = [member.travel.fatigue for member in surviving]
        trace_row["rough"] = bool(T.rest_failures(leg.hours, day.camp))
    return {"outcome": stop, "trace": trace, "fights": fights}


def summarize(trials, horizon):
    outcomes = Counter(trial["outcome"] for trial in trials)
    fights = [fight for trial in trials for fight in trial["fights"]]
    fight_levels = Counter(max(fight["levels"]) for fight in fights)
    entries = Counter(level for fight in fights for level in fight["levels"])
    traces = [row for trial in trials for row in trial["trace"]]
    daily = []
    for day in range(1, horizon + 1):
        rows = [row for row in traces if row["day"] == day]
        entry = Counter(level for row in rows for level in row["entry"])
        night = Counter(level for row in rows if row["end"] is not None for level in row["end"])
        daily.append({"day": day, "reached": len(rows), "entry": [entry[i] for i in range(6)],
                      "night": [night[i] for i in range(6)], "rough_nights": sum(row["rough"] is True for row in rows),
                      "recoveries": sum(row["fatigue_recovered"] for row in rows)})
    return {"outcomes": dict(outcomes), "fights": len(fights), "snapshot_wipes": sum(fight["downed"] == 4 for fight in fights),
            "fight_max_levels": [fight_levels[i] for i in range(6)],
            "fight_participant_levels": [entries[i] for i in range(6)],
            "rough_nights_mean": mean(sum(row["rough"] is True for row in trial["trace"]) for trial in trials),
            "recovered_levels_mean": mean(sum(row["fatigue_recovered"] for row in trial["trace"]) for trial in trials),
            "dawn_levels_mean": mean(sum(row["dawn_gains"] for row in trial["trace"]) for trial in trials),
            "completed_final_mean": (mean(mean(trial["trace"][-1]["end"]) for trial in trials
                                          if trial["outcome"] == "completed") if outcomes["completed"] else None),
            "daily": daily}


def campaign(engine, digest, seeds):
    rows, paired = [], []
    for horizon in HORIZONS:
        field = [trial(engine, seed, horizon, False) for seed in seeds]
        refuge = [trial(engine, seed, horizon, True) for seed in seeds]
        for is_secure, records in ((False, field), (True, refuge)):
            rows.append({"horizon": horizon, "sanctuary": is_secure, **summarize(records, horizon)})
        table = Counter(f"{a['outcome']}/{b['outcome']}" for a, b in zip(field, refuge, strict=True))
        for a, b in zip(field, refuge, strict=True):
            assert a["trace"][:4] == b["trace"][:4]
        paired.append({"horizon": horizon, "field_sanctuary_outcomes": dict(table)})
    snapshots = []
    for sanctuary in (False, True):
        records = [trial(engine, seed, 21, sanctuary, snapshot_only=True) for seed in seeds]
        snapshots.append({"horizon": 21, "sanctuary": sanctuary, **summarize(records, 21)})
    return {"engine_sha": digest,
            "status": "patched-fixture" if digest == PATCHED_SHA else "verified-base diagnostic",
            "settings": {"engine": "fight_pos", "original_roundtrip_script_used": False, "hp_mode": "mult",
                         "apply_combat_injuries": False, "momentum": False, "bandages": 0,
                         "shove_ai": getattr(engine, "SHOVE_AI", None),
                         "momentum_shove_trigger": getattr(engine, "MOM_SHOVE_TRIGGER", None),
                         "stabilize": False, "start_dist_ft": 30, "max_rounds": 60,
                         "horizons": HORIZONS, "encounter_days": sorted(FIGHT_DAYS),
                         "sanctuary_days": sorted(SANCTUARY_DAYS), "seed_first": seeds.start,
                         "seed_last": seeds.stop - 1, "trials_per_cell": len(seeds),
                         "save_bonuses": [sum(engine.mod(s) for s in (attrs[0], attrs[3]))
                                          for _, attrs, *_ in PARTY]},
            "rows": rows, "paired": paired, "snapshot_only_sensitivity": snapshots}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", type=Path)
    parser.add_argument("--allow-verified-base", action="store_true")
    parser.add_argument("--seed-start", type=int, default=260208)
    parser.add_argument("--trials", type=int, default=600)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.trials < 1:
        parser.error("--trials must be positive")
    results = {"deterministic": deterministic()}
    if args.engine:
        engine, digest = load_engine(args.engine, args.allow_verified_base)
        results["F7"] = campaign(engine, digest, range(args.seed_start, args.seed_start + args.trials))
    output = json.dumps(results, indent=2) + "\n"
    if args.output:
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
