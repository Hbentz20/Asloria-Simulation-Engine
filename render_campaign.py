"""Render the campaign report, handoff and configuration from the pinned run."""
from collections import Counter
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT / "campaign-results.json").read_text())
settings = data["settings"]
arms = data["arms"]
trials = len(settings["seed_list"])
assert trials == 600 and len(arms) == 14
camps = ("field", "sanctuary")
gate = "VALIDATED FOR CURRENT SCOPE"


def arm(strategy, camp, cost="free", floor=(7, 14, 21)):
    return next(row for row in arms if (row["strategy"], row["camp"], row["cost"], tuple(row["floor"]))
                == (strategy, camp, cost, floor))


def table(header, rows):
    return ["| " + " | ".join(header) + " |", "| " + " | ".join(["---"] * len(header)) + " |",
            *["| " + " | ".join(map(str, row)) + " |" for row in rows]]


def pct(n, denom=trials):
    return f"{n / denom:.1%}" if denom else "—"


def count(o, key):
    return o["outcomes"].get(key, 0)


def endpoints(a):
    outs = a["outcomes"]
    return [f"{outs.get('completed', 0)} ({pct(outs.get('completed', 0))})",
            outs.get("travel_collapse", 0), outs.get("wipe", 0),
            sum(v for k, v in outs.items() if k not in ("completed", "travel_collapse", "wipe"))]


def counts(d):
    return ", ".join(f"{n}d × {count}" for n, count in sorted(d.items(), key=lambda p: int(p[0])))


def paired_cost(a):
    control = arm("scripted", a["camp"])
    deltas = [sum(cur["fights_by_fatigue"]) - sum(base["fights_by_fatigue"])
              for base, cur in zip(control["seeds"], a["seeds"], strict=True)
              if cur["outcome"] == base["outcome"] == "completed"]
    return f"{mean(deltas):+.2f} ({len(deltas)})"


assert all(arm("scripted", camp)["outcomes"] == data["regression"][camp] for camp in camps)
practical = [a for a in arms if a["strategy"] in ("adaptive", "normal8")]
assert all(count(a, "travel_collapse") == 0 for a in practical)
data_regression = {camp: {"prior": data["regression"][camp], "replay": arm("scripted", camp)["outcomes"],
                          "matched": True} for camp in camps}
(ROOT / "campaign-settings.json").write_text(json.dumps(settings, indent=2, sort_keys=True) + "\n")
(ROOT / "baseline-regression.json").write_text(json.dumps(data_regression, indent=2, sort_keys=True) + "\n")

lines = [
    "# Expedition Travel v0.2 campaign validation", "",
    f"**Development gate · {gate}**", "",
    "The campaign tests used the creator-approved travel and rejoin rules. Their approval is recorded as queued in Claude’s December 8, 2026 handoff. Worn to the Bone retains the canonical 7/14/21 thresholds. Other thresholds appear only in G3.", "",
    "## Provenance and settings", "",
    f"- Combat engine SHA-256 `{settings['engine_sha256']}`. `MED_POLICY=\"never\"`. Shove AI, Momentum and in-fight stabilization are off. Combat uses `fight_pos`, the four source travelers, three source raiders and a 60 ft start.",
    f"- Round-trip source SHA-256 `{settings['roundtrip_sha256']}`. Every campaign arm uses the same {trials} seeds, {settings['seed_list'][0]}–{settings['seed_list'][-1]}.",
    "- G1 and G2 compare free and costed post-victory stabilization. G3 uses free stabilization. Rejoin is on throughout. A qualifying Short Rest gates reentry and carries forward the HP, Grit, Focus, Ebb effects, Injuries, Grave Wounds and Fatigue represented in the pinned harness.",
    "- **Test assumptions.** Use the original 80-unit outbound leg, three site days and 84-unit return leg. Extra Normal days go at the end of the leg that lost progress, before the site or trip end. Each covers up to eight hours and the last may be shorter to reach the exact target. Original hazards and two available sanctuary nights per leg stay on their itinerary slots. Each added day is a field day with a 30% encounter chance, a 25% rough-night chance and adequate food and water. Original travel and site slots keep 30% and 60% encounter chances.",
    "- **Test assumptions.** Camp chores consume zero separately charged hours. The eight-hour Short Rest must still fit. The route uses one common relative terrain scale. The model gives temporary carrying and tending through travel for free in the main arms. A deterministic edge check exercises the transport halt with insufficient eligible carriers.",
    "- **Medical-cost test assumptions.** One shared bandage per won fight goes to the highest-overkill casualty. Each remaining fallen traveler receives one Tend at 45% Medicine. Failed Tend is death. Access to the fallen is granted after victory.",
    "- G1 consults current active travelers and the announced DC at each two-hour block boundary. If the day's announced schedule truncates Hurried to 7.5 distance or less, it chooses Normal 8 h when that covers at least as much. This tie-break is a test assumption. At the start the roster’s Fortitude bonuses are −1, +3, +3 and +4, so the initial DC cap is 9.", "",
    "## Regression before the stochastic comparisons", "",
]
lines += table(("Camp", "Prior complete / collapse / wipe", "Replay complete / collapse / wipe", "Result"), [
    (camp.title(), " / ".join(str(data_regression[camp]["prior"][key]) for key in ("completed", "travel_collapse", "wipe")),
     " / ".join(str(count(arm("scripted", camp), key)) for key in ("completed", "travel_collapse", "wipe")), "Exact")
    for camp in camps
])
lines += ["", "Pre-run deterministic checks passed for " + ", ".join(data["checks"]) + ".", "",
          "## G1 and G2 · Fixed-distance campaigns", "",
          "**Settings:** engine `c3e39f92…`, `MED_POLICY=\"never\"`, rejoin on, 600 seeds per row, floor 7/14/21. G1 scripted rows are shared with the regression and G3.", ""]
main = [a for a in arms if a["floor"] == [7, 14, 21]]
name = {"scripted": "Scripted", "adaptive": "G1 adaptive", "normal8": "G2 Normal ≤8h"}

lines += table(("Strategy", "Camp", "Aid", "Complete", "Travel collapse", "Combat wipe", "Other halt",
                "Mean extra days¹", "Extra days among completions", "Mean fights²", "Spent+ fights³"), [
    (name[a["strategy"]], a["camp"].title(), a["cost"], *endpoints(a),
     f'{a["mean_added_completed"]:.2f}', counts(a["added_days_completed"]),
     f'{sum(a["fight_level_histogram"]) / trials:.2f} / {a["mean_fights_completed"]:.2f}',
     f'{sum(a["fight_level_histogram"][3:])} ({pct(sum(a["fight_level_histogram"][3:]), sum(a["fight_level_histogram"]))})')
    for a in main
])
lines += ["", "¹ Per completed trip. ² Per started trip / per completed trip. ³ A fight is Spent+ if any active traveler enters at level 3 or higher.", "",
          "### Added encounters, rejoin and lasting harm", ""]
lines += table(("Strategy", "Camp", "Aid", "Added days reached, all seeds", "Added-day fight opportunities¹", "Paired extra fights²",
                "Rejoins", "Aid deaths", "First-fight impairment³", "Completers with Grave Wound⁴", "Completers with Injury⁴"), [
    (name[a["strategy"]], a["camp"].title(), a["cost"], counts(a["added_days_all"]),
     f'{mean(s["extra_encounter_opportunities"] for s in a["seeds"]):.2f}', paired_cost(a),
     a["events"].get("returns", 0), a["events"].get("stabilization_deaths", 0),
     f'{a["events"].get("returned_fighters_with_impairment", 0)} / {a["events"].get("returned_fighters", 0)}',
     f'{a["completed_with_grave_wound"]} ({pct(a["completed_with_grave_wound"],count(a,"completed"))})',
     f'{a["completed_with_injury"]} ({pct(a["completed_with_injury"],count(a,"completed"))})')
    for a in main
])
lines += ["", "¹ Mean sampled opportunities per started trip, before the combat resolution gate. ² Mean actual fight difference vs the free scripted baseline for seeds that completed both trips, with the matched count in parentheses. ³ Distinct returning fighters who had a later fight, with the subset mechanically impaired by an Injury or Grave Wound shown first. ⁴ A completion is counted if any surviving party member has the indicated condition after the last night. Grave Wounds with no mechanical effect are excluded. The completion groups differ across arms.", "",
          "### Mean entry Fatigue by calendar day", "",
          "Each cell shows mean Fatigue among active travelers after travel checks and before combat or overnight recovery, followed by the number of parties reaching that day. Later cells describe the parties still in the expedition.", ""]
for camp in camps:
    camp_arms = [a for a in main if a["camp"] == camp]
    by_day = [{r["day"]: f'{r["mean_entry_fatigue"]:.2f} ({r["parties"]})' for r in a["daily"]} for a in camp_arms]
    lines += [f"**{camp.title()}**", ""] + table(
        ("Day", "Scripted free", "G1 free", "G1 medical", "G2 free", "G2 medical"),
        [(d, *(rows.get(d, "—") for rows in by_day)) for d in range(1, max(map(max, by_day)) + 1)])
    lines += [""]
lines += ["## G3 · Scripted floor sensitivity", "",
          "**Settings:** engine `c3e39f92…`, `MED_POLICY=\"never\"`, rejoin on, free stabilization, 600 seeds per row. Alternative thresholds are analytical comparisons.", ""]
lines += table(("Floor thresholds", "Camp", "Complete", "Travel collapse", "Combat wipe", "Other halt",
                "Fights by highest entry Fatigue, level 0/1/2/3/4/5", "Spent+"), [
    (" / ".join(map(str, a["floor"])), a["camp"].title(), *endpoints(a),
     " / ".join(map(str, a["fight_level_histogram"])),
     pct(sum(a["fight_level_histogram"][3:]), sum(a["fight_level_histogram"])))
    for a in arms if a["strategy"] == "scripted"
])
lines += ["", "## Interpretation", "",
          "**Gameplay consequences.** Both caution policies reached the exact distance with zero travel collapses, completed 79.5–95.0% of runs, and usually took three additional calendar days. Among seeds that finished both policies, the cautious trip added about 0.85–0.89 fights versus the scripted trip. Around six in ten completed cautious expeditions ended with at least one mechanically relevant Grave Wound. The decision to stop trading travel hours for Fatigue was effective under this route’s supplies and campsite assumptions.", "",
          "**Simulation artifacts.** G1 and G2 produced the same endpoint counts. The lowest Fortitude bonus is −1, so the opening G1 DC cap is 9. A member absent from the active roster can loosen that cap, which is why some completion calendars and individual outcomes differ. This party gives little evidence that G1 saves time at its save bonuses. The earlier travel-only screen used a lowest bonus of +2 and appended the added days after the return. Here the pinned builds and phase-specific distance targets control those inputs. Fights remain tied to itinerary slots and encounter probabilities. Assistance is free in the main arms and the medical test assumes post-victory reach and a fixed 45% Medicine chance. Rejoin retains the prior harness’s Grit and Focus recovery for conscious characters, including on rough nights.", "",
          "**Mechanical balance.** The field floor reaches Spent on late added days while sanctuary keeps its minimum at Worn over the tested calendar. The G2 free arm entered Spent+ in 14.2% of field fights and 4.5% of sanctuary fights. No added-distance arm reached Collapsing from travel. The threshold sensitivity depends on where the nights and late checks land. The 8/16/24 field arm completed the same 212 trips as the canonical arm by count. In sanctuary it completed 448. The canonical floor remains the baseline.", "",
          "**Remaining design gaps.** Absolute overland rate determines how many hours a real route requires. Carrying could change pace, hardship, and the capacity to choose a stop. Camp chores could make borderline nights rough. This route and its stop options do not establish that every route can be made safe.", "",
          "## Replay and random draws", "",
          "Run `python3 replay.py` from the extracted package with Python 3.10 or newer. The command verifies the input hashes, executes the deterministic checks and reproduces the two baseline rows before other campaign runs. It writes the report, handoff, configuration and raw results. The full seed list is in the settings manifest.", "",
          "Original travel, camp, encounter, combat, injury, rest and medical draws retain the original itinerary-slot keys. Added days use phase-specific keys such as `out-extra-1`. Their dice do not shift draws for original slots. Prior fights and recovery still change party state, eligible saves and branch-level combat draw order. The gate compares matched scenario opportunities, with actual divergence kept in the per-seed records.", ""]
(ROOT / "Expedition-Travel-Campaign-Validation.md").write_text("\n".join(lines), encoding="utf-8")

handoff = [
    "# Claude handoff · Expedition Travel campaign validation", "",
    f"**Development gate · {gate}**", "",
    f"Engine `{settings['engine_sha256']}`, `MED_POLICY=\"never\"`, source `{settings['roundtrip_sha256']}`, 600 paired seeds 260208–260807. Rejoin is on. Shove, Momentum and in-fight stabilization are off.", "",
    "| Check | Finding |", "| --- | --- |",
    "| Regression | Field 212 complete / 348 travel collapse / 40 wipes. Sanctuary 230 / 338 / 32. Both rows reproduced exactly. |",
    "| G1 and G2 | Both eliminated travel collapse at the same fixed outbound and return distance. Both completed 561 field and 570 sanctuary expeditions with free aid and 477 field and 506 sanctuary expeditions with costed aid. Added field days carried their normal encounters and floor tally. |",
    "| Time cost | Three additional days for most G1 completions and every G2 completion. Among seeds that completed both compared trips, about 0.85–0.89 additional fights over the scripted itinerary. |",
    "| Harm | About six in ten completed cautious trips ended with an active Grave Wound effect in at least one survivor. Medical cost produces substantial additional combat attrition even though travel collapse stays at zero. |",
    "| G3 | 8/16/24 changed field collapse from 348 to 344 and sanctuary collapse from 338 to 120. At 10/20/30 the corresponding counts were 125 and 120. Canonical thresholds remain 7/14/21. |", "",
    "Close the current simulation stage for the pinned party, route, supplies and modeled stopping opportunities. G1 and G2 have equal endpoint totals because the roster starts with a lowest Fortitude of −1. Their seed traces and some day counts diverge once active party composition changes. Validating alternate parties, time needed to move casualties, and whether camp chores leave eight hours of rest remains separate from this gate.", "",
    "The attached report contains entry Fatigue by day, fights by Fatigue level, aid deaths, rejoin impairment and recovery assumptions. The archive carries the pinned engine, sources, exact inputs, raw seed results and replay command.", "",
]
(ROOT / "Claude-Handoff-Expedition-Travel-Campaign.md").write_text("\n".join(handoff), encoding="utf-8")
