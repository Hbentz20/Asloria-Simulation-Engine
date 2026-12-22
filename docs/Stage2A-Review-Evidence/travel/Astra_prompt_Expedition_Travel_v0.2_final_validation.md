# ASTRA: Asloria Expedition Travel v0.2, final campaign validation and development gate

**Date:** 2026-12-08 · **Requested by:** the creator · **Reviewed by:** Claude (Design Bible custodian)

## Mission

Finish the campaign-level validation of Asloria's Expedition Travel v0.2. Claude has reviewed the earlier travel, stabilization and medical-policy tests, and the creator has accepted them, approved the travel rules and kept Worn to the Bone unchanged.

One question remains: **can a party that makes sensible travel decisions finish a long expedition without an unavoidable Fatigue collapse, and what does caution cost in days, encounters and lasting harm?**

This is a focused validation, not permission to redesign mechanics.

## Restrictions

- No paid Council dispatches or agent previews.
- No Design Bible or Decision log changes.
- No publishing or modifying production n8n workflows.
- No speculative rule changes. Label every assumption you add as a **test assumption**.
- Don't repeat completed tests (F1–F8, the stabilization reruns, the medical-policy rerun) except to reproduce a baseline.
- Preserve historical engines, scripts, fixtures and output data. Add new files; don't overwrite old ones.
- Run deterministic checks before stochastic runs.
- **Build on the existing harness** (`travel_followup.py`). Don't rebuild the travel simulator from scratch.

## 1. Sources (attached)

| File | Role |
|---|---|
| `handoff_gpt_travel_v0_3_review_2026-12-08.md` | **Controlling spec for G1–G3** and the creator's latest decisions |
| `handoff_gpt_travel_v0_2_2026-12-08.md` | Approved travel rulings (section 1) and build rules (section 2) |
| `expedition_travel_v0_1_review_2026-12-08.md` | Full rules draft (section 3). **Its section 3.4 is superseded:** Hurried moves the schedule two blocks earlier, not one |
| `calibration_engine_c3e39f92.py` | Combat engine, already patched. Rename to `calibration_engine.py` before importing. **Don't apply any patch to it** |
| `roundtrip_worn_to_the_bone.py` | Party builds, raider roster and encounter model |
| `travel_followup.py` and its report *Expedition Travel v0.2 follow-up* | GPT's existing travel and stabilization harness and results. Extend this |

**Verify before running:**

- Engine SHA-256 `c3e39f926892cdc163df0c0153848e76a10a0fa648c6128c890ebb50d5018ec6`
- Round-trip SHA-256 `5ec6b4991725ca900f6035e78a2c8e00b5079de736885552914948b70a931461`

If either hash differs, stop and report why. Never substitute or mix engine versions.

**Run settings:** `MED_POLICY = "never"` for every combat. Shove AI, Momentum and the engine's in-fight `STABILIZE` stay off. Seeds 260208–260807 (600), matched to the earlier runs. Label every table with the engine SHA, `MED_POLICY`, camp arm and cost arm.

## 2. Rules to use

**Approved, queued for the Bible (use as written):**

- 8 hours of marching at Normal pace need no save. Each further 2-hour block requires a Fortitude save from every traveler: DC 10 at hour 10, then +3 per block (13, 16, 19…).
- Hurried pace moves that schedule two blocks earlier: DC 10 at hour 6, 13 at hour 8, 16 at hour 10, and so on. One schedule per day; no hour is checked twice.
- The GM announces the next block's DC before travelers commit to it.
- A failed travel save (forced march or exposure) adds 1 Fatigue level, with no daily cap.
- No automatic success on a natural 20. Save bonuses run −4 to +4 for new characters, capped at +7.
- Pace distance: Cautious 75%, Normal 100%, Hurried 125%.
- Dominant hardship adjusts the DC once: −2 / +0 / +2 / +4. Hardships don't stack. A cause counts only once (weather used as exposure is not also the hardship).
- Terrain multiplies progress only: road 1.00, open country 0.90, forest or hills 0.75, mountains, swamp or dense wilderness 0.50.
- Exposure: one Fortitude save per hazard per day on the Hazard DC ladder (10 / 13 / 16 / 19).
- Deprivation: a traveler who begins a day 24 hours without water or 48 hours without food gains 1 Fatigue level total at dawn, with no save, each dawn until resupplied. Resupplied means one full day of adequate food and water.
- Individual saves; groups may split.
- **Rejoin rule:** a stabilized character rejoins after their next qualifying Short Rest, with only the HP, Grit and Focus that rest restored, plus every Injury, Grave Wound and Fatigue effect. Until then they must be carried or tended.

**Canon (already in the Bible):**

- Five-level Fatigue ladder: Weary; Worn (Speed −10); Spent (−2 attacks); Faltering (−2 Defense); Collapsing (unconscious).
- A Short Rest takes 8 hours and needs sleep, shelter, food and water, and no active threat. Failing any of these makes it a rough night: no HP or Fatigue recovers.
- A Short Rest recovers 1 Fatigue level, never below the Worn to the Bone floor.
- **Worn to the Bone:** the tally of Short Rests and rough nights since the last Long Rest sets a Fatigue floor: Weary at 7, Worn at 14, Spent at 21. Nights at a place passing the Long Rest safety test don't count.
- Stabilizing uses Tend or a bandage; a stabilized character wakes at 1 HP after 1d4 hours.

**Open (don't decide; use the labeled test assumptions below):** base overland rate · Speed and Worn effect on overland pace · carrying and assistance costs · Cautious-pace benefits · supply system · whether making camp counts toward the 8-hour Short Rest.

**Test assumptions carried over from the follow-up:**

- 9 travel days out, 3 site days, 9 back.
- Encounter chance 30% per travel day and 60% per site day.
- 25% chance of a rough field night.
- Up to two sanctuary nights per leg in the sanctuary arm.
- Supplies adequate unless a fixture says otherwise.
- **Medical-cost arm:**
  - One shared bandage per won fight, for the worst casualty.
  - Every other casualty gets one Tend at 45% Medicine.
  - A failed Tend is a death.
  - These are post-victory costs, separate from `MED_POLICY`, and 45% is a test input.
- **Carrying arm:** each pending traveler needs one carrier, and that carrier's march hardship becomes +4.

**State how your harness treats camp chores** within the 8-hour rest window, and label it a test assumption.

## 3. G1: Adaptive marching, 21 days

Same itinerary goals and destination distance as the scripted baseline. Each day the party decides from what it can know: current Fatigue levels, announced DCs and its own save bonuses. Never use future dice rolls.

**Policy (test assumption):**

- If any active traveler is Worn or worse, don't choose Hurried or any extension.
- Before each extension, compare the announced DC with 10 + the party's lowest Fortitude bonus. If the DC is higher, stop for the day.
- Otherwise follow the original itinerary.

**Lost distance** is made up with extra Normal 8-hour travel days, added before the next phase (outbound distance before the site days, return distance before the trip ends). Each added day has:

- the 30% encounter chance
- a night that counts toward Worn to the Bone, with the 25% rough-night chance
- daily supply needs

**Arms:** (1) the scripted baseline; (2) adaptive with free post-victory stabilization; (3) adaptive with the medical-cost arm. Run each in the field and sanctuary camp arms.

**Return for each arm:**

- Completion, travel collapse, combat wipe, other halts
- Days added (mean and distribution) and encounters (mean)
- Mean entry Fatigue by day
- Share of fights entered at Spent or worse
- Rejoins, aid deaths, and impairment at the first later fight

**Main question:** does adaptive travel prevent an avoidable Fatigue spiral, and what does it cost?

## 4. G2: Fixed distance, Normal pace, 8 hours a day

Same destination distance. Normal pace, never more than 8 hours of marching (so no march saves). **Calendar days are not fixed:** add as many days as the distance requires, each with its encounters, nights, tally and supplies, under the same rules as G1's added days. Run the free and medical-cost arms, field and sanctuary.

Return the same table as G1, matched to the same seeds.

**Main question:** once the extra days and encounters are counted, does the conservative pace still improve survival, or does it trade travel collapse for more fights and a higher floor?

## 5. G3: Worn to the Bone sensitivity (analysis only)

Use the scripted 21-day baseline with the free stabilization arm, field and sanctuary. Compare floor thresholds:

- **7/14/21** (Canon, the default)
- **8/16/24**
- **10/20/30**

These are **not proposed rule changes**.

Return completion, travel collapse, combat wipes and Fatigue at fight entry for each.

Don't recommend changing the thresholds just because a looser setting raises survival. The creator has kept 7/14/21. G3 only prices the dial in case playtests call for it.

## 6. Checks before the stochastic runs

**Reproduce first:** the scripted 21-day baseline must reproduce the follow-up's row (field 212 complete, 348 collapse, 40 wipes; sanctuary 230 / 338 / 32). If it doesn't, stop and explain why.

**Deterministic checks:**

- Distance and added-day accounting are correct, and no forced-march save is duplicated.
- Added days advance the Worn to the Bone tally and include encounter chances.
- Qualifying rests, rough nights and sanctuary nights behave as the rules say.
- Stabilization and rejoin preserve actual HP, Grit, Focus and injuries.
- A longer itinerary gives no extra healing beyond its legitimate extra rests.
- Adaptive decisions use only information the characters have.

**Edge cases:**

- Reaching Worn just before an extension
- Reaching Collapsing during a march
- A party with no one able to carry a fallen companion

**Draw order:** document any change in random draw order that makes matched seeds diverge.

## 7. Interpretation

Report these four parts separately:

- **Gameplay consequences:** does slowing down trade time for safety? Does more than one strategy stay viable? Can a party always stop before exhaustion becomes irreversible?
- **Simulation artifacts:** results distorted by automated medical decisions, the encounter model, free transport or scripted behavior.
- **Mechanical balance:** does the Worn to the Bone floor create meaningful pressure or unavoidable failure?
- **Remaining design gaps:** only those that materially affect this validation (base overland rate, carrying, camp chores).

Don't infer player enjoyment from completion rates, and don't treat scripted behavior as real player decision-making.

## 8. Deliverables

1. **Validation report:** G1–G3 tables, engine provenance, settings, assumptions and interpretation.
2. **Reproducibility package:** runnable scripts, deterministic checks, seed list, configuration manifest and machine-readable results, with one command to replay everything.
3. **Regression comparison** against the follow-up's baseline rows.
4. **Claude handoff:** what passed, what remains uncertain, and whether Expedition Travel v0.2 can close its current validation stage.
5. **Development gate**, one of:
   - VALIDATED FOR CURRENT SCOPE
   - TARGETED CORRECTION REQUIRED
   - INCONCLUSIVE: SPECIFIC FOLLOW-UP REQUIRED

At most two creator-facing questions, one sentence each, and only if they change the next development step.

## 9. Stop condition

Stop when G1–G3 are reproducible, documented and the gate is assessed. Don't expand into environmental exposure, supply systems, character progression, action economy or new Council research. The creator will send your results to Claude for independent review.
