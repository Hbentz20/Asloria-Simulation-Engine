"""Travel v0.2 A–E validation against the hash-pinned medical-policy engine."""

import argparse
from collections import Counter
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
from statistics import mean

import travel_v02 as T
import travel_v02_stabilization as S
import travel_v02_validation as V

ENGINE_SHA = "7c284a202e14e037870fca1ad70f39974cfac490f9f990d2ec11e2dd15c79051"
SOURCE_SHA = "5ec6b4991725ca900f6035e78a2c8e00b5079de736885552914948b70a931461"
ROOT = Path(__file__).resolve().parent
ARMS = {"free": (False, False), "medical_cost": (True, False),
        "carrying_cost": (False, True), "both_costs": (True, True)}
RELIEF = ("all_short_rests", "no_floor", "normal_8h")


def load_engine():
    path = ROOT / "calibration_engine.py"
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != ENGINE_SHA:
        raise ValueError(f"Wrong travel engine SHA: {digest}")
    spec = importlib.util.spec_from_file_location("asloria_followup_engine", path)
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    assert engine.MED_POLICY == "legacy"
    assert engine.SHOVE_AI is False and engine.MOM_SHOVE_TRIGGER is False
    engine.MED_POLICY = "never"
    engine.MOMENTUM = False
    engine.APPLY_COMBAT_INJURIES = False
    engine.STABILIZE = False
    engine.HP_MODE = "mult"
    return engine


def recovery_matrix():
    table = []
    for level in range(6):
        row = {"initial": level}
        for tally in (0, 7, 14, 21):
            if level < T.floor_for(tally):
                continue
            base = T.Traveler("A", 0, fatigue=level, field_nights=tally)
            row[str(tally)] = {}
            for name, secure in (("field", False), ("sanctuary", True)):
                q = base
                nights = 0
                while q.fatigue > T.floor_for(q.field_nights):
                    q = T.rest(q, 0, T.Camp(secure=secure))
                    nights += 1
                assert nights <= 5
                row[str(tally)][name] = [nights, q.fatigue]
            assert T.long_rest(base, 7).fatigue == 0
        row["long_rest_days"] = 7
        table.append(row)
    return table


def affects_fighter(wound):
    return bool(wound["injuries"] or any(S.rank(w) for w in wound["grave"].values()))


def night_groups(history):
    groups = {}
    for row in history:
        for night in row["rests"].values():
            stats = groups.setdefault(night["type"], Counter())
            stats["traveler_nights"] += 1
            stats.update({key: night[key] for key in ("recovered", "rough_blocked", "floor_gain", "floor_blocked")})
    return {name: dict(stats) for name, stats in sorted(groups.items())}


def traveler_balance(history, name):
    result = Counter()
    for day in history:
        for check in day["failed"]:
            if check["name"] == name:
                result[check["source"]] += check["after"] - check["before"]
        result["deprivation"] += name in day["dawn_gains"]
        if night := day["rests"].get(name):
            result.update({key: night[key] for key in ("recovered", "rough_blocked", "floor_gain", "floor_blocked")})
        if wounds := day["wounds"].get(name):
            result["days_with_wound"] += affects_fighter(wounds)
    return dict(result)


def breakdown(records, seeds):
    ledger, dates, first_causes, summed = [], Counter(), Counter(), Counter()
    for seed, record in zip(seeds, records, strict=True):
        if record["outcome"] != "travel_collapse":
            continue
        history = record["history"]
        last = history[-1]
        dates[last["day"]] += 1
        victims = {}
        for name in last["collapsed"]:
            balance = traveler_balance(history, name)
            gains = sum(balance.get(x, 0) for x in
                        ("normal_march", "hurried_march", "cautious_march", "exposure", "deprivation", "floor_gain"))
            assert gains - balance["recovered"] == 5, (seed, name, history)
            cause = next((x["source"] for x in last["failed"] if x["name"] == name and x["after"] == 5
                          and x["before"] < 5), "deprivation")
            first_causes[cause] += 1
            summed.update(balance)
            victims[name] = {"balance": balance, "terminal_source": cause, "wounds": last["wounds"][name]}
        ledger.append({"seed": seed, "day": last["day"], "hour": last["hours"],
                       "victims": victims, "night_totals": night_groups(history), "history": history})
    rows = []
    for day in range(1, 22):
        data = [x for r in records for x in r["history"] if x["day"] == day]
        levels = [v for entry in data for v in entry["levels"]]
        rows.append({"day": day, "parties": len(data), "travelers": len(levels),
                     "mean_entry_fatigue": mean(levels) if levels else None})
    return {"collapse_days": dict(sorted(dates.items())), "victim_terminal_sources": dict(first_causes),
            "victim_fatigue_balance": dict(summed), "nights_by_type": night_groups(
                [x for record in records for x in record["history"]]),
            "collapse_campaign_nights_by_type": night_groups(
                [x for record in records if record["outcome"] == "travel_collapse" for x in record["history"]]),
            "daily_mean": rows, "ledger": ledger}


def checks(engine, ref):
    S.validate_recovery(engine, ref)
    load = T.Day(10)
    t = T.Traveler("A", 0)
    assert T.resolve_leg([t], load, lambda *_: 13).party[0].fatigue == 0
    c = T.resolve_leg([t], load, lambda *_: 13, carriers=("A",))
    assert c.party[0].fatigue == 1 and c.checks[0].dc == 14 and c.checks[0].cause == "carrying"
    assert not T.resolve_leg([t], T.Day(8), lambda *_: 1, carriers=("A",)).checks


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--output", type=Path, required=True)
    cli.add_argument("--trials", type=int, default=600)
    cli.add_argument("--seed-start", type=int, default=260208)
    cli.add_argument("--medicine", type=int, default=45)
    cli.add_argument("--deterministic-only", action="store_true")
    args = cli.parse_args()
    if args.trials < 1 or not 0 <= args.medicine <= 100:
        cli.error("Use a positive trial count and Medicine from 0 to 100")
    settings = {"mechanics": "v0.2", "deterministic_engine": None,
                "deterministic_MED_POLICY": None, "deterministic_rejoin_and_stabilization": "not applicable",
                "engine": ENGINE_SHA, "MED_POLICY": "never", "roundtrip_source": SOURCE_SHA,
                "rejoin": "unconfirmed test arm; qualifying Short Rest; actual recovered pools and wound penalties",
                "stabilization": "post-victory conscious ally; free in A; bandage or Tend in medical-cost arms",
                "medical_cost": {"medicine_percent": args.medicine, "party_bandages_per_won_fight": 1,
                                 "bandage_priority": "highest overkill then name", "failed_tend": "death"},
                "carry_cost": {"hardship": 4, "carrier_rule": "one active carrier per pending traveler, highest Fortitude first",
                               "effect": "adds +4 as dominant hardship only on that carrier's scheduled march saves",
                               "insufficient_carriers": "transport_halt"},
                "travel": {"NPC_wound_penalty_to_saves": False, "food_and_water": "adequate",
                           "site_starts": {14: 7, 21: 10}, "sanctuary": "up to two source-pattern camps per leg",
                           "overnight": "25% rough field nights as sleep loss"},
                "fight": {"engine_function": "fight_pos", "start_dist_ft": 60,
                          "opponents": "3 original roundtrip raiders", "shove_ai": False, "momentum": False,
                          "engine_stabilization": False, "wounds": "external"},
                "seeds": [args.seed_start, args.seed_start + args.trials - 1], "trials_per_arm": args.trials}
    deterministic = V.deterministic()
    deterministic["F8"]["recovery_matrix"] = recovery_matrix()
    output = {"settings": settings, "deterministic": deterministic}
    if not args.deterministic_only:
        engine = load_engine()
        assert sha256((ROOT / "roundtrip_worn_to_the_bone.py").read_bytes()).hexdigest() == SOURCE_SHA
        ref = S.load_reference(engine)
        checks(engine, ref)
        seeds = range(args.seed_start, args.seed_start + args.trials)
        rows, audit, relief_rows = [], {}, []
        for horizon in (14, 21):
            for secure in (False, True):
                label = "sanctuary" if secure else "field"
                records_by_arm = {}
                for arm, (medical, carrying) in ARMS.items():
                    records = [S.trial(engine, ref, seed, horizon, secure, "rejoin", "roundtrip",
                                       aid_cost=medical, carry_cost=carrying, medicine=args.medicine,
                                       audit=horizon == 21 and arm == "free") for seed in seeds]
                    rows.append({"horizon": horizon, "camp": label, "arm": arm, **S.summarize(records, horizon)})
                    records_by_arm[arm] = records
                    print(horizon, label, arm, rows[-1]["outcomes"], flush=True)
                free = records_by_arm["free"]
                for row in rows[-len(ARMS):]:
                    variants = records_by_arm[row["arm"]]
                    row["paired_free_outcomes"] = dict(Counter(
                        f'{base["outcome"]}/{variant["outcome"]}' for base, variant in zip(free, variants, strict=True)))
                if horizon == 21:
                    audit[label] = breakdown(free, seeds)
                    for alternative in RELIEF:
                        records = [S.trial(engine, ref, seed, horizon, secure, "rejoin", "roundtrip", relief=alternative)
                                   for seed in seeds]
                        relief_rows.append({"camp": label, "change": alternative,
                                            **S.summarize(records, horizon)})
                        print(horizon, label, alternative, relief_rows[-1]["outcomes"], flush=True)
        output.update(A=audit, D=rows, A_sensitivity=relief_rows,
                      itinerary=[{"day": day, "hours": float(plan.hours), "pace": plan.pace,
                                  "exposures": [x.dc for x in plan.exposures], "hardships": plan.hardships,
                                  "sanctuary": S.roundtrip_plan(args.seed_start, 21, day, True)[0].camp.secure}
                                 for day in range(1, 22) for plan in [S.roundtrip_plan(args.seed_start, 21, day, False)[0]]])
    args.output.write_text(json.dumps(output, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
