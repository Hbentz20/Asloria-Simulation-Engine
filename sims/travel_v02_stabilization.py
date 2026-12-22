"""Paired F7 recovery diagnostic. The combat engine and source scripts remain unchanged."""

import argparse
from collections import Counter
from dataclasses import dataclass, field, replace
from fractions import Fraction
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import random
from statistics import mean
import sys

import travel_v02 as T
import travel_v02_validation as V

ROOT = Path(__file__).resolve().parent
HORIZONS = {3: (1, 1), 7: (3, 1), 14: (6, 2), 21: (9, 3)}
LOCATIONS = ("head", "head", "torso", "torso", "torso",
             "weapon_arm", "weapon_arm", "off_arm", "legs", "legs")


@dataclass
class Member:
    traveler: T.Traveler
    hp: int
    grit: int
    focus: int
    injuries: dict[str, int] = field(default_factory=dict)
    grave: dict[str, str] = field(default_factory=dict)
    retired: bool = False
    pending: str | None = None
    wake_delay: int = 0
    fall_day: int = 0
    returned: bool = False
    returned_to_fight: bool = False

    @property
    def active(self):
        return not self.retired and self.pending is None and self.hp > 0


def load_reference(engine):
    path = ROOT / "roundtrip_worn_to_the_bone.py"
    spec = importlib.util.spec_from_file_location("asloria_roundtrip_reference", path)
    reference = importlib.util.module_from_spec(spec)
    previous = sys.modules.get("calibration_engine")
    argv, path_before = sys.argv[:], sys.path[:]
    try:
        sys.modules["calibration_engine"] = engine
        sys.argv[:] = [str(path), str(ROOT)]
        spec.loader.exec_module(reference)
    finally:
        sys.argv[:] = argv
        sys.path[:] = path_before
        if previous is None:
            del sys.modules["calibration_engine"]
        else:
            sys.modules["calibration_engine"] = previous
    return reference


def rank(severity):
    return {"scar": 0, "ruin": 1, "lingering": 2, "loss": 2}[severity]


def grave_wound(member, location, roller, bonus=20):
    result = roller.randint(1, 100) + bonus
    old = member.grave.get(location, "scar")
    if result <= 40:
        new = "scar"
    elif result <= 75:
        new = "lingering"
    else:
        new = "loss" if old in ("ruin", "loss") or roller.randint(1, 6) == 6 else "ruin"
    # Only the strongest active mechanical effect in a location is charged.
    if location not in member.grave or rank(new) > rank(old):
        member.grave[location] = new


def add_injury(member, roller, margin, extra=0):
    location = LOCATIONS[roller.randint(1, 10) - 1]
    result = roller.randint(1, 100) + 5 * margin + extra
    severity = 1 if result <= 65 else 2 if result <= 95 else 3
    old = member.injuries.get(location)
    if old == 3 or rank(member.grave.get(location, "scar")) >= 2:
        member.injuries.pop(location, None)
        grave_wound(member, location, roller)
    else:
        member.injuries[location] = old + 1 if old else severity


def impair(engine, fighter, member):
    for location in sorted(set(member.injuries) | set(member.grave)):
        injury = member.injuries.get(location, 0)
        grave = member.grave.get(location, "scar")
        worst = max(injury, rank(grave))
        if worst:
            engine.apply_injury(fighter, location, "light" if worst == 1 else "serious")
    if member.traveler.fatigue >= 2:
        fighter.speed = max(0, fighter.speed - 10)
    if member.traveler.fatigue >= 3:
        fighter.atk -= 2
    if member.traveler.fatigue >= 4:
        fighter.df -= 2
    fighter.hp_pool = min(member.hp, fighter.hpmax)
    fighter.grit_pool = min(member.grit, fighter.gritmax)
    fighter.focus_pool = min(member.focus, fighter.focusmax)
    return fighter


def stabilize(member, fighter, day, roller):
    result = (roller.randint(1, 100) + 5 * fighter.overkill
              + 20 * int(fighter.fall_ow) - 3 * (fighter.A["Vigor"] // 10))
    severity = "grazed" if result <= 40 else "bleeding" if result <= 70 else "grievous" if result <= 90 else "mortal"
    member.pending, member.fall_day = severity, day
    member.wake_delay = roller.randint(1, 4) if severity != "mortal" else 0
    member.hp = 0
    if severity in ("bleeding", "grievous"):
        add_injury(member, roller, fighter.overkill, 30 if severity == "grievous" else 0)
    if severity == "mortal":
        location = LOCATIONS[roller.randint(1, 10) - 1]
        grave_wound(member, location, roller)
    return severity


def recover(engine, member, base, camp, hours, day, roller, *, ignore_floor=False,
            thresholds=T.FLOOR_THRESHOLDS):
    old = member.traveler.fatigue
    rough = bool(T.rest_failures(hours, camp))
    if ignore_floor:
        traveler = member.traveler
        member.traveler = replace(T.rest(replace(traveler, field_nights=0), hours, camp),
                                  field_nights=traveler.field_nights + int(not camp.secure))
    else:
        member.traveler = T.rest(member.traveler, hours, camp, thresholds=thresholds)
    pending = member.pending
    # Short Rest is the test's threshold for rejoining. Waking and rejoining
    # are separate, so rough-night waking can still leave the member pending.
    time_left = max(0, 24 - hours - camp.other_hours)
    if pending:
        if pending == "mortal" and not rough:
            member.hp = max(1, member.hp)
        elif pending != "mortal":
            member.wake_delay = max(0, member.wake_delay - time_left)
            if not member.wake_delay:
                member.hp = max(1, member.hp)
        if not rough and member.hp > 0:
            member.pending = None
            member.returned = True
    if not rough:
        for location in tuple(member.injuries):
            if member.injuries[location] == 3:
                grave_wound(member, location, roller)
                del member.injuries[location]
    if member.hp > 0:
        fighter = impair(engine, base, member)
        suppress_hp = ((pending == "bleeding" and day == member.fall_day)
                       or pending == "mortal")
        if not rough and not suppress_hp:
            member.hp = min(fighter.hpmax, member.hp + engine._normal_rest_hp(fighter))
        member.grit = min(fighter.gritmax, member.grit + int(roller.randint(1, 100) <= fighter.A["Vigor"]))
        member.focus = min(fighter.focusmax, member.focus + int(roller.randint(1, 100) <= fighter.A["Acuity"]))
    return max(0, old - member.traveler.fatigue), pending is not None and member.pending is None


def keyed(*fields):
    return random.Random(":".join(map(str, fields)))


def roster(engine, ref, scenario):
    return ref.party() if scenario == "roundtrip" else [V.make_fighter(engine, build) for build in V.PARTY]


def roundtrip_plan(seed, horizon, day_index, sanctuary):
    leg, site = HORIZONS[horizon]
    at_site = leg < day_index <= leg + site
    offset = leg + site if day_index > leg + site else 0
    first_safe = max(1, leg // 2)
    last_safe = min(leg, first_safe + 1)
    safe = sanctuary and not at_site and first_safe <= day_index - offset <= last_safe
    day = V.itinerary(day_index, False)
    # The historical source had no daily water or food shortfall system.
    # Sample its rough-night chance as lost sleep and keep its sanctuary pattern.
    rough = not safe and keyed("roundtrip-camp", seed, day_index).random() < 0.25
    camp = T.Camp(secure=safe, sleep_hours=5 if rough else 6)
    if at_site:
        day = T.Day(Fraction(0))
    encounter = keyed("roundtrip-encounter", seed, day_index).random() < (0.6 if at_site else 0.3)
    return T.Day(day.hours, day.pace, day.hardships, day.exposures, camp), encounter


def assign_carriers(party):
    waiting = sum(member.pending is not None and not member.retired for member in party)
    eligible = sorted((member for member in party if member.active),
                      key=lambda member: (-member.traveler.bonus, member.traveler.name))
    if waiting > len(eligible):
        return None
    return tuple(member.traveler.name for member in eligible[:waiting])


def trial(engine, ref, seed, horizon, sanctuary, policy, scenario, *, aid_cost=False,
          carry_cost=False, medicine=45, relief=None, audit=False, route=None,
          thresholds=T.FLOOR_THRESHOLDS):
    prior = scenario == "fixed"
    engine.BANDAGES = 0 if prior else 1
    engine.START_DIST = 30 if prior else 60
    party = [Member(T.Traveler(c.name, engine.mod(c.A["Might"]) + engine.mod(c.A["Vigor"])),
                    c.hpmax, c.gritmax, c.focusmax) for c in roster(engine, ref, scenario)]
    count, events, history = Counter(), Counter(), []
    outcome = "completed"
    days = route.days() if route else range(1, horizon + 1)
    for calendar_day, day_index in enumerate(days, 1):
        before_block = None
        if route:
            day, encounter, before_block = route.plan(
                day_index, tuple(member.traveler for member in party if member.active))
        elif prior:
            day, encounter = V.itinerary(day_index, sanctuary), day_index in V.FIGHT_DAYS
        else:
            day, encounter = roundtrip_plan(seed, horizon, day_index, sanctuary)
        if relief == "all_short_rests":
            day = replace(day, camp=replace(day.camp, sleep_hours=6))
        elif relief == "normal_8h" and day.hours:
            day = replace(day, hours=min(day.hours, 8), pace="normal")
        live = [member for member in party if member.active]
        if not live:
            outcome = "recovery_halt"
            break

        def roll(name, kind, cause, hour):
            return keyed("travel", seed, day_index, name, kind, cause, hour).randint(1, 20)

        carriers = ()
        if carry_cost and day.hours:
            carriers = assign_carriers(party)
            if carriers is None:
                outcome = "transport_halt"
                break
            events["carrier_days"] += len(carriers)
        leg = T.resolve_leg([member.traveler for member in live], day, roll,
                            carriers=carriers, before_block=before_block)
        for member, traveler in zip(live, leg.party, strict=True):
            member.traveler = traveler
        row = {"day": calendar_day, "levels": [x.fatigue for x in leg.party], "rough": None}
        if route:
            route.advance(day_index, leg.hours, day.pace)
            row.update(slot=day_index, added=route.is_added(day_index),
                       encounter_scheduled=encounter, hours=float(leg.hours), pace=day.pace,
                       max_floor=max(T.floor_for(member.traveler.field_nights, thresholds)
                                     for member in live))
        if audit:
            row.update(hours=float(leg.hours), planned_hours=float(day.hours), pace=day.pace, camp_secure=day.camp.secure,
                       dawn_gains=list(leg.dawn_gains), rests={},
                       failed=[{"name": c.name, "source": "exposure" if c.kind == "exposure" else day.pace + "_march",
                                "cause": c.cause, "hour": float(c.hour), "dc": c.dc, "total": c.total,
                                "before": c.before, "after": c.after} for c in leg.checks if c.failed],
                       wounds={m.traveler.name: {"injuries": dict(m.injuries), "grave": dict(m.grave)} for m in live},
                       collapsed=[x.name for x in leg.party if x.fatigue >= T.COLLAPSING])
        history.append(row)
        if leg.halted:
            outcome = "travel_collapse"
            break
        if encounter:
            bases = {fighter.name: fighter for fighter in roster(engine, ref, scenario)}
            allies = [impair(engine, bases[member.traveler.name], member) for member in live]
            for member in live:
                if member.returned and not member.returned_to_fight:
                    events["returned_fighters"] += 1
                    events["returned_fighters_with_impairment"] += bool(
                        member.injuries or any(rank(wound) for wound in member.grave.values()))
                    member.returned_to_fight = True
            random.seed(f"fight:{seed}:{day_index}")
            enemies = [V.make_fighter(engine, build) for build in V.RAIDERS] if prior else ref.foes(3)
            won, stats = engine.fight_pos(allies, enemies, maxr=60)
            count[max(member.traveler.fatigue for member in live)] += 1
            ok = any(fighter.hp > 0 and not fighter.down for fighter in allies)
            events["falls"] += sum(fighter.hp <= 0 or fighter.down for fighter in allies)
            if not ok or not won:
                outcome = "wipe" if not ok else "timeout" if stats.get("timeout") else "fight_lost"
                break
            pairs = list(zip(live, allies, strict=True))
            bandage_target = next((f.name for _, f in sorted(pairs, key=lambda pair: (-pair[1].overkill, pair[1].name))
                                   if f.down or f.hp <= 0), None)
            for member, fighter in pairs:
                roller = keyed("injury", seed, day_index, fighter.name)
                member.hp = max(0, fighter.hp)
                member.grit, member.focus = fighter.grit, fighter.focus
                for margin in fighter.thr_sizes:
                    add_injury(member, roller, margin)
                if fighter.down or fighter.hp <= 0:
                    if policy == "retire":
                        member.retired = True
                    else:
                        if aid_cost and fighter.name == bandage_target:
                            events["stabilization_bandages"] += 1
                        elif aid_cost:
                            events["stabilization_tend_attempts"] += 1
                            if keyed("tend", seed, day_index, fighter.name).randint(1, 100) > medicine:
                                events["stabilization_deaths"] += 1
                                member.retired = True
                                continue
                        severity = stabilize(member, fighter, calendar_day, roller)
                        events["stabilized"] += 1
                        events[f"stabilized_{severity}"] += 1
        bases = {fighter.name: fighter for fighter in roster(engine, ref, scenario)}
        for member in party:
            if member.retired:
                continue
            before = member.traveler.fatigue
            rested, rejoined = recover(engine, member, bases[member.traveler.name], day.camp, leg.hours,
                                       calendar_day, keyed("rest", seed, day_index, member.traveler.name),
                                       ignore_floor=relief == "no_floor", thresholds=thresholds)
            events["fatigue_recovered"] += rested
            if audit:
                after = member.traveler.fatigue
                floor = T.floor_for(member.traveler.field_nights, thresholds)
                rough = bool(T.rest_failures(leg.hours, day.camp))
                row["rests"][member.traveler.name] = {
                    "type": "rough" if rough else "sanctuary_short_rest" if day.camp.secure else "field_short_rest",
                    "before": before, "after": after, "floor": floor, "recovered": rested,
                    "floor_gain": max(0, after - before), "rough_blocked": int(rough and before > floor),
                    "floor_blocked": int(not rough and 0 < before <= floor),
                }
            if rejoined:
                events["returns"] += 1
                events["return_hp_total"] += member.hp
                events["return_grit_total"] += member.grit
                events["return_focus_total"] += member.focus
        history[-1]["rough"] = bool(T.rest_failures(leg.hours, day.camp))
        events["rough_nights"] += history[-1]["rough"]
    survivors = [member for member in party if not member.retired]
    final = {"grave_wounded": sum(any(rank(wound) for wound in m.grave.values()) for m in survivors),
             "injured": sum(bool(m.injuries) for m in survivors)}
    return {"outcome": outcome, "fight_levels": dict(count), "events": dict(events),
            "history": history, "final": final}


def summarize(records, horizon):
    outcomes, levels, events = Counter(), Counter(), Counter()
    daily = [Counter() for _ in range(horizon)]
    for record in records:
        outcomes[record["outcome"]] += 1
        levels.update(record["fight_levels"])
        events.update(record["events"])
        for day in record["history"]:
            daily[day["day"] - 1].update(day["levels"])
    assert sum(outcomes.values()) == len(records)
    return {"outcomes": dict(outcomes), "fights_by_max_fatigue": [levels[i] for i in range(6)],
            "events": dict(events), "daily_entry_fatigue": [[day[i] for i in range(6)] for day in daily]}


def validate_recovery(engine, ref):
    c = ref.party()[0]
    member = Member(T.Traveler(c.name, 3, fatigue=2), 0, 0, c.focusmax,
                    {"weapon_arm": 2, "head": 2},
                    pending="bleeding", wake_delay=2, fall_day=1)
    a = impair(engine, ref.party()[0], member)
    assert not member.active and a.atk == c.atk - 2 and a.speed == c.speed - 10
    rough = T.Camp(sleep_hours=5)
    assert recover(engine, member, ref.party()[0], rough, 10, 1, random.Random(7)) == (0, False)
    assert not member.active and member.hp == 1 and member.focus <= c.focusmax - 2
    assert recover(engine, member, ref.party()[0], T.Camp(), 8, 2, random.Random(7)) == (1, True)
    assert member.active and member.hp == 1 + engine._normal_rest_hp(c)
    for severity, hp in (("bleeding", 1), ("grievous", 3), ("mortal", 1)):
        member = Member(T.Traveler(c.name, 3), 0, 0, 0, pending=severity, wake_delay=2, fall_day=1)
        assert recover(engine, member, ref.party()[0], T.Camp(), 10, 1, random.Random(7))[1]
        assert member.active and member.hp == hp
    class FixedRolls:
        def __init__(self, sequence):
            self.results = iter(sequence)
        def randint(self, low, high):
            value = next(self.results)
            assert low <= value <= high
            return value

    member = Member(T.Traveler(c.name, 3), 0, 0, 0)
    c.overkill, c.fall_ow = 2, False
    assert stabilize(member, c, 1, FixedRolls((75, 2, 6, 50))) == "bleeding"
    assert member.injuries == {"weapon_arm": 1} and member.hp == 0
    add_injury(member, FixedRolls((6, 2)), 0)
    assert member.injuries == {"weapon_arm": 2}
    add_injury(member, FixedRolls((6, 2)), 0)
    assert member.injuries == {"weapon_arm": 3}
    assert recover(engine, member, ref.party()[0], T.Camp(), 10, 1,
                   FixedRolls((55, 100, 100)))[1]
    assert not member.injuries and member.grave == {"weapon_arm": "lingering"}
    assert impair(engine, ref.party()[0], member).atk == c.atk - 2


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--trials", type=int, default=600)
    parser.add_argument("--seed-start", type=int, default=260208)
    args = parser.parse_args()
    if args.trials < 1:
        parser.error("--trials must be positive")
    engine, digest = V.load_engine(ROOT / "calibration_engine.py", False)
    reference = load_reference(engine)
    validate_recovery(engine, reference)
    rows = []
    for scenario in ("roundtrip", "fixed"):
        for horizon in HORIZONS:
            for sanctuary in (False, True):
                arms = {policy: [] for policy in ("retire", "rejoin")}
                paired = Counter()
                for seed in range(args.seed_start, args.seed_start + args.trials):
                    control = trial(engine, reference, seed, horizon, sanctuary, "retire", scenario)
                    test = trial(engine, reference, seed, horizon, sanctuary, "rejoin", scenario)
                    arms["retire"].append(control)
                    arms["rejoin"].append(test)
                    paired[f"{control['outcome']}/{test['outcome']}"] += 1
                rows.append({"scenario": scenario, "horizon": horizon, "sanctuary": sanctuary,
                             **{key: summarize(value, horizon) for key, value in arms.items()},
                             "paired_outcomes": dict(paired)})
    result = {"engine_sha": digest, "roundtrip_source_sha": sha256(
                  (ROOT / "roundtrip_worn_to_the_bone.py").read_bytes()).hexdigest(),
              "trials_per_arm": args.trials, "seed_range": [args.seed_start, args.seed_start + args.trials - 1],
              "deterministic_recovery_checks_passed": True, "results": rows}
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
