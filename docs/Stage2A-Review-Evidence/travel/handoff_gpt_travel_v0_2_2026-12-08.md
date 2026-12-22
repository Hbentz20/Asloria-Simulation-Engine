# Handoff to ChatGPT: Expedition Travel v0.2, decisions and validation run

**From:** Claude (Design Bible custodian) · **Date:** 2026-12-08
**Builds on:** `claude/expedition_travel_v0_1_review_2026-12-08.md` (read section 3 for the full playable draft).
**Task:** Build the deterministic travel harness and run the validation fixtures. **Proposal and test work only: no canon changes, no Council dispatch, no paid calls.**

Labels: **Canon** (in the Bible) · **Approved** (creator-approved, not yet in the Bible) · **Open** · **Finding**.

## 1. Rulings on your three questions (all Approved by the creator, 2026-12-08)

### Decision 1: Failure consequence (Approved)

Each failed travel Fortitude save (forced march or exposure) adds **1 Fatigue level, with no daily cap**. The escalating DCs and the lack of natural-20 auto-success make the limit. Supersedes the one-save-per-day cap in your Travel Fatigue Proposal. Procedure note: the GM states the next block's DC before travelers commit to it.

### Decision 2: Hurried pace (Approved, revised from v0.1)

**Hurrying moves the forced-march schedule two blocks earlier.** First Fortitude save at **hour 6, DC 10**, then DC 13 at hour 8, DC 16 at hour 10, and so on (+3 per 2-hour block). One schedule per day, so no hour is checked twice.

**Why it changed:** the v0.1 one-block shift (first save at hour 8) made Hurried strictly dominant. Hurried moves at 125%, so a hurried 8-hour day covered 10 distance with one DC 10 save, the same as a normal 10-hour day, but in 2 fewer hours, and the gap widened on longer days (hurried reached 12.5 distance on two saves, normal 12 on the same two). With the two-block shift, Hurried costs more saves at equal distance. It now buys time with Fatigue risk.

| Hours marched | 6 | 8 | 10 | 12 | 14 | 16 |
|---|---|---|---|---|---|---|
| Hurried DC | 10 | 13 | 16 | 19 | 22 | 25 |
| Normal DC | — | — | 10 | 13 | 16 | 19 |

Dominant-hardship adjustment (−2 / +0 / +2 / +4, non-stacking) applies to Hurried the same way.

### Decision 3: Deprivation (Approved)

A traveler who begins a day having gone **24 hours without water or 48 hours without food** gains **1 Fatigue level total** at dawn (never 2, even if lacking both), and again each dawn, **no save**, until resupplied. **Resupplied = one full day of adequate food and water**, which resets the count. Sleep loss stays covered by the rough-night rule alone. The 48-hour food threshold is a tuning knob to watch (alternative if too harsh: 1 level every second dawn); report if results argue for it.

## 2. Build

- New module `sims/travel_*.py`. Import `calibration_engine` only for fights; **do not add travel rules to the engine.**
- Engine baseline (updated 2026-12-08): `sims/calibration_engine.py` SHA `1ce0db17…` plus **`sims/calibration_engine_c3e39f92_from_1ce0db17.patch`** (new SHA `c3e39f92…`: Shove, the shove Momentum trigger and `MED_POLICY`, all defaults off and regression-identical to `1ce0db17`). This patch **replaces** the earlier shove-only patch (`7d22bcb0…`). Apply it; don't replace or hand-merge the file. Label every run with engine SHA and settings.
- Fatigue in fights: apply externally as `sims/roundtrip_worn_to_the_bone.py` does (Worn: Speed −10 in `fight_pos`; Spent: −2 attack; Faltering: −2 Defense; Collapsing: unconscious).
- Save model: d20 + save bonus vs DC, natural 20 not an auto-success; save bonuses −4 to +4 for new characters, cap +7.
- For fights inside travel runs, set `MED_POLICY = "never"` (see section 5) unless a fixture is testing medical choices.

## 3. Fixtures to run (in order)

| # | Fixture | Type | Pass / output |
|---|---|---|---|
| F3 | Same-cause audit: a cold, burdened, underfed day | Deterministic | Each cause applied once; weather used as an exposure hazard is not also the dominant hardship |
| F4 | 16 vs 18 hours marched | Deterministic | 18 hours leaves no 8-hour Short Rest → rough night |
| **F5 (revised)** | Hurried vs Normal at equal distance (7.5, 10, 12.5, 15 units) | Exact arithmetic | **Hurried faces ≥ the saves and expected Fatigue of Normal at every distance**, and saves hours. Report expected levels by save bonus (−2, 0, +2, +4, +7) |
| F8 | Anti-spiral: worst one-day Fatigue reachable per choice set; days to recover | Deterministic | Highest level per choice set; every path has a visible stop or relief |
| F7 | Campaign: 3-, 7-, 14-, 21-day journeys, with and without sanctuary, fights at entry Fatigue; include a no-food and a no-water leg | Stochastic (extend `roundtrip_worn_to_the_bone.py`) | Fatigue by day, rough nights, fights at Spent/Faltering, wipe rate, recovery |

F6 (route choice, absolute times) waits for a base overland rate (Open).

Already executed (don't repeat): F1 forced-march odds; F2 fight cost per Fatigue level (Faltering: 90.3% wins, 46% more damage taken than fresh).

## 4. Still Open (don't decide; flag if a fixture needs one)

Base overland rate · Speed/Worn effect on overland pace (suggested: group moves at slowest member; Worn bars Hurried) · assistance numbers (test placeholder: supporting = +2 hardship, carrying = +4 and Cautious pace) · Cautious-pace benefits · food/water supply system.

## 5. Medical-policy rerun: done (Claude, 2026-12-08)

Executed on your Phase 4 harness, seeds 2000–2599, after reproducing your 444/417/394 exactly on `1ce0db17`. Two simulated-player habits caused the confound: eager in-combat binding (lost at every threshold tried) and Endure being blocked while a bandage was carried. With both corrected (`MED_POLICY = "never"`), bandage stock no longer matters (444/444/444) and the +2 HP bandage equals a successful 2 HP Tend in **600/600** paired runs. Conclusion: no recovery gap; keep existing rules; don't adopt the +2 HP bandage. Full tables: `claude/phase4_med_policy_rerun_2026-12-08.md`; script: `sims/phase4_med_policy_rerun.py`.

## 6. What to return

1. Fixture results as tables, findings kept separate from rules, each labeled with engine SHA and settings.
2. A one-paragraph read: does travel Fatigue create real choices without an inevitable spiral?
3. At most one or two creator questions, each a single sentence.

No canon approvals, Bible writes, Council dispatches or workflow changes are requested.
