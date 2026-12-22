"""G1–G3, extending the pinned v0.2 travel and combat follow-up."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from statistics import mean

import travel_followup as F
import travel_v02 as T
import travel_v02_stabilization as S
import travel_v02_validation as V

START, TRIALS = 260208, 600
SEEDS = range(START, START + TRIALS)
PHASES = {"out": range(1, 10), "site": range(10, 13), "back": range(13, 22)}
EXPECTED = {"field": {"completed": 212, "travel_collapse": 348, "wipe": 40},
            "sanctuary": {"completed": 230, "travel_collapse": 338, "wipe": 32}}
FLOORS = (T.FLOOR_THRESHOLDS, (8, 16, 24), (10, 20, 30))


def take_block(travelers, dc):
    return max(t.fatigue for t in travelers) < 2 and dc <= 10 + min(t.bonus for t in travelers)


class Route:
    def __init__(self, seed, sanctuary, policy):
        self.seed = seed
        self.sanctuary = sanctuary
        self.policy = policy
        self.distance = {name: Fraction(0) for name in PHASES}
        self.targets = {"site": Fraction(0)}
        for phase in ("out", "back"):
            days = [V.itinerary(slot, False) for slot in PHASES[phase]]
            self.targets[phase] = sum(T.progress(day.hours, day.pace) for day in days)

    @staticmethod
    def is_added(slot):
        return isinstance(slot, str)

    @staticmethod
    def phase_for(slot):
        if Route.is_added(slot):
            return slot.split("-")[0]
        return next(name for name, slots in PHASES.items() if slot in slots)

    def days(self):
        for phase, slots in PHASES.items():
            yield from slots
            k = 0
            while self.distance[phase] < self.targets[phase]:
                k += 1
                yield f"{phase}-extra-{k}"
            assert self.distance[phase] == self.targets[phase]

    def plan(self, slot, travelers):
        if self.is_added(slot):
            phase = self.phase_for(slot)
            hours = min(8, self.targets[phase] - self.distance[phase])
            rough = S.keyed("roundtrip-camp", self.seed, slot).random() < .25
            encounter = S.keyed("roundtrip-encounter", self.seed, slot).random() < .3
            return T.Day(hours, camp=T.Camp(sleep_hours=5 if rough else 6)), encounter, None

        day, encounter = S.roundtrip_plan(self.seed, 21, slot, self.sanctuary)
        if not travelers or not day.hours or self.policy == "scripted":
            return day, encounter, None
        if self.policy == "normal8" or any(t.fatigue >= 2 for t in travelers):
            return replace(day, hours=min(day.hours, 8), pace="normal"), encounter, None
        # If the forecast already caps a Hurried day at at most 7.5 distance,
        # 8h Normal is at least as fast for the tested day's progress.
        if day.pace == "hurried":
            adjustment = T.dominant_hardship(day.hardships, {e.cause for e in day.exposures})[1]
            for hour, dc in T.march_schedule(day.hours, day.pace, adjustment):
                if dc > 10 + min(t.bonus for t in travelers):
                    if T.progress(hour - 2, "hurried") <= T.progress(min(day.hours, 8)):
                        return replace(day, hours=min(day.hours, 8), pace="normal"), encounter, None
                    break
        return day, encounter, take_block

    def advance(self, slot, hours, pace):
        phase = self.phase_for(slot)
        self.distance[phase] += T.progress(hours, pace)
        assert self.distance[phase] <= self.targets[phase]


def init():
    global ENGINE, REF
    ENGINE = F.load_engine()
    actual = sha256((F.ROOT / "roundtrip_worn_to_the_bone.py").read_bytes()).hexdigest()
    if actual != F.SOURCE_SHA:
        raise ValueError(f"Wrong round-trip source SHA: {actual}")
    REF = S.load_reference(ENGINE)


def deterministic():
    F.checks(ENGINE, REF)
    fresh = T.Traveler("scout", 2)
    wounded = replace(fresh, fatigue=1)
    callback = lambda *_: 1
    route = Route(START, False, "adaptive")
    assert route.targets == {"out": 80, "site": 0, "back": 84}

    # Fatigue from the first extension becomes visible before the next block.
    first = T.resolve_leg([wounded], T.Day(14), callback, before_block=take_block)
    assert first.hours == 10 and not first.halted and first.party[0].fatigue == 2
    assert [(c.hour, c.dc) for c in first.checks] == [(10, 10)]
    # Exposure happens before the adjacent block decision. An unvisited later hazard never rolls.
    pressure = T.Day(14, exposures=(T.Exposure("cold", 13, Fraction(8)),
                                    T.Exposure("storm", 13, Fraction(12))))
    stopped = T.resolve_leg([wounded], pressure, callback, before_block=take_block)
    assert stopped.hours == 8 and [c.cause for c in stopped.checks] == ["cold"]
    collapse = T.resolve_leg([replace(fresh, fatigue=4)], T.Day(12), callback)
    assert collapse.halted == "collapse" and collapse.hours == 10 and len(collapse.checks) == 1

    # The forecast helper sees travelers and announced DCs, without access to seed or rolls.
    choice, _, before_block = route.plan(6, (fresh,))
    assert choice.hours == 8 and choice.pace == "normal" and before_block is None
    day, _, block = route.plan(7, (fresh,))
    success = T.resolve_leg([fresh], day, lambda *_: 20, before_block=block)
    assert success.hours == 10 and len(success.checks) == 1
    strong = (replace(fresh, bonus=4), T.Traveler("guide", 4))
    fast = T.resolve_leg(strong, T.Day(8, "hurried"), lambda *_: 20, before_block=take_block)
    assert [(c.name, c.hour) for c in fast.checks] == [
        ("scout", 6), ("guide", 6), ("scout", 8), ("guide", 8)]
    choice, _, _ = route.plan(17, (replace(fresh, fatigue=2),))
    assert choice.hours == 8 and choice.pace == "normal"

    for policy in ("scripted", "adaptive", "normal8"):
        route = Route(START, True, policy)
        slots = []
        for slot in route.days():
            day, _, block = route.plan(slot, (fresh,))
            leg = T.resolve_leg([fresh], day, lambda *_: 20, before_block=block)
            route.advance(slot, leg.hours, day.pace)
            slots.append(slot)
        assert route.distance == route.targets
        if policy == "normal8":
            assert slots[9:11] == ["out-extra-1", 10] and slots[-2:] == ["back-extra-1", "back-extra-2"]
    extra = "out-extra-1"
    seed_days = [Route(seed, True, "normal8").plan(extra, (fresh,)) for seed in range(60)]
    assert all(not day.camp.secure and day.camp.food and day.camp.water for day, _, _ in seed_days)
    assert {encounter for _, encounter, _ in seed_days} == {True, False}
    prior = replace(fresh, fatigue=2, field_nights=13)
    assert T.rest(prior, 8, T.Camp()).fatigue == 2
    assert T.rest(prior, 8, T.Camp(), thresholds=FLOORS[1]).fatigue == 1
    assert T.rest(prior, 8, T.Camp(secure=True)).field_nights == 13
    assert T.rest(prior, 8, T.Camp(sleep_hours=5)).fatigue == 2

    base = REF.party()[0]
    member = S.Member(replace(fresh, fatigue=3), 1, 0, 0)
    short = T.Camp()
    for night in range(1, 3):
        old = member.hp, member.grit, member.focus, member.traveler.fatigue
        S.recover(ENGINE, member, base, short, 8, night, S.keyed("test-rest", night))
        assert 0 <= member.hp - old[0] <= ENGINE._normal_rest_hp(base)
        assert 0 <= member.grit - old[1] <= 1 and 0 <= member.focus - old[2] <= 1
        assert old[3] - member.traveler.fatigue == 1
    waiting = [S.Member(T.Traveler(name, 2), 0, 0, 0, pending="grazed") for name in "abc"]
    assert S.assign_carriers(waiting) is None
    assert S.assign_carriers(waiting + [member]) is None
    assert S.assign_carriers(waiting[:1] + [member]) == ("scout",)
    return ["leg distance and phase order", "no duplicate saves",
            "Worn before next block", "collapse stops march", "no future roll in policy",
            "added-day encounters and supplies", "floor and rest gates", "rejoin pools and wound carryover",
            "healing limited to legitimate rests", "insufficient carriers"]


def run_arm(config):
    policy, medical, camp, thresholds = config
    if "ENGINE" not in globals():
        init()
    secure = camp == "sanctuary"
    records = []
    daily = {}
    for seed in SEEDS:
        route = Route(seed, secure, policy)
        r = S.trial(ENGINE, REF, seed, 21, secure, "rejoin", "roundtrip",
                    aid_cost=medical, thresholds=thresholds, route=route)
        completed = r["outcome"] == "completed"
        if completed:
            assert route.distance == route.targets
        history = r.pop("history")
        for row in history:
            row_count = daily.setdefault(row["day"], Counter())
            row_count.update(parties=1, active=len(row["levels"]), fatigue=sum(row["levels"]),
                             floor=row["max_floor"], extra=int(row["added"]))
        records.append({"seed": seed, "outcome": r["outcome"], "days_reached": len(history),
                        "added_days_reached": sum(row["added"] for row in history),
                        "extra_encounter_opportunities": sum(row["added"] and row["encounter_scheduled"]
                                                             for row in history),
                        "fights_by_fatigue": [r["fight_levels"].get(k, 0) for k in range(6)],
                        "events": r["events"], "final": r["final"] if completed else None})
    outcomes = Counter(row["outcome"] for row in records)
    fights = [sum(row["fights_by_fatigue"][i] for row in records) for i in range(6)]
    successes = [row for row in records if row["outcome"] == "completed"]
    events = Counter()
    for row in records:
        events.update(row["events"])
    result = {"strategy": policy, "cost": "medical" if medical else "free", "camp": camp,
              "floor": thresholds, "outcomes": dict(outcomes),
              "added_days_all": dict(sorted(Counter(r["added_days_reached"] for r in records).items())),
              "added_days_completed": dict(sorted(Counter(r["added_days_reached"] for r in successes).items())),
              "mean_added_completed": mean(r["added_days_reached"] for r in successes) if successes else None,
              "mean_fights_completed": mean(sum(r["fights_by_fatigue"]) for r in successes) if successes else None,
              "completed_with_grave_wound": sum(bool(r["final"]["grave_wounded"]) for r in successes),
              "completed_with_injury": sum(bool(r["final"]["injured"]) for r in successes),
              "fight_level_histogram": fights, "events": dict(events),
              "daily": [{"day": day, "parties": values["parties"], "active": values["active"],
                         "mean_entry_fatigue": values["fatigue"]/values["active"],
                         "mean_party_floor": values["floor"]/values["parties"], "added_parties": values["extra"]}
                        for day, values in sorted(daily.items())], "seeds": records}
    print(policy, camp, medical, thresholds, dict(outcomes), flush=True)
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, default=Path("campaign-results.json"))
    ap.add_argument("--jobs", type=int, default=4)
    args = ap.parse_args()
    init()
    checks = deterministic()
    print("Deterministic checks passed", flush=True)
    camps = ("field", "sanctuary")
    baseline_configs = [("scripted", False, camp, FLOORS[0]) for camp in camps]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        baseline = list(pool.map(run_arm, baseline_configs))
        for r in baseline:
            if r["outcomes"] != EXPECTED[r["camp"]]:
                raise SystemExit(f"Baseline regression failed for {r['camp']}: {r['outcomes']}")
        print("Both historical baselines reproduced exactly", flush=True)
        configs = [(policy, medical, camp, FLOORS[0])
                   for policy, medical, camp in product(("adaptive", "normal8"), (False, True), camps)]
        configs += [("scripted", False, camp, thresholds)
                    for thresholds, camp in product(FLOORS[1:], camps)]
        arms = baseline + list(pool.map(run_arm, configs))
    for arm in arms:
        control = next(row for row in baseline if row["camp"] == arm["camp"])
        arm["paired_outcome_transitions"] = dict(Counter(
            f"{old['outcome']} → {new['outcome']}" for old, new in zip(control["seeds"], arm["seeds"], strict=True)))
    settings = {"engine_sha256": F.ENGINE_SHA, "roundtrip_sha256": F.SOURCE_SHA, "MED_POLICY": ENGINE.MED_POLICY,
                "seed_list": list(SEEDS), "shove": False, "momentum": False, "engine_stabilize": False,
                "fight": "fight_pos, 4 original travelers vs 3 original raiders; starts at 60 ft",
                "rejoin": "approved: next qualifying Short Rest; actual pools, Ebb, Injury, Grave Wound and Fatigue",
                "stabilization_free": "automatic after victory with a conscious ally",
                "stabilization_medical": "post-victory: one bandage to highest overkill; other casualties each Tend 45%; failure is death",
                "carrying": "free in main arms; insufficient carrier stop checked deterministically",
                "camp_chores_hours": 0, "food_water": "adequate", "rough_field_night_rate": .25,
                "encounters": {"travel": .3, "site": .6}, "sanctuary_base_slots": [4, 5, 16, 17],
                "relative_distance_targets": {"out": 80, "site": 0, "back": 84},
                "starting_fortitude": {c.name: ENGINE.mod(c.A["Might"]) + ENGINE.mod(c.A["Vigor"])
                                       for c in REF.party()},
                "keyed_rng": "Original slot keys unchanged; extra days use phase-extra-N. Calendar day determines elapsed time only.",
                "adaptive": "Worn gates pace and every extension; DC cap 10+lowest active Fortitude; use Normal if forecast beats truncated Hurried."}
    args.output.write_text(json.dumps({"settings": settings, "checks": checks, "regression": EXPECTED, "arms": arms},
                                      sort_keys=True, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
