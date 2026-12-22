# Expedition Travel Rules v0.1: Claude's review, draft and next steps

**Date:** 2026-12-08 · **For:** the creator and ChatGPT · **Status:** development document, not canon. Nothing here changes the Bible; no Council work requested.

**Baseline checked:** the live Design Bible after tonight's batch (applied 2026-12-08: Core Rules rev 8, Clarity and Conditions rev 3, Combat rev 52, Decision log rev 19). The batch queue is now empty, so every 2026-12-07 approval is **Canon**, not "queued".

Labels: **Canon** (in the Bible) · **Approved** (creator-approved in the v0.1 handoff, not yet in the Bible) · **Proposed** (needs a creator decision) · **Open** (deferred) · **Finding** (test result).

## 1. Headline assessment

- The approved pieces fit together well and mostly reuse existing rules. **Fortitude already covers fatigue in the Bible**, so the open question "which save" is answered.
- **ChatGPT's two returns contradict each other.** The "Travel Fatigue Proposal and Fixtures" caps travel at one Fortitude save per day and raises the DC one rung when two pressures stack. The creator-approved v0.1 decisions use a save after **each** two-hour extension and a **dominant-hardship** adjustment instead of stacking. The approved structure wins. The proposal's two creator questions are therefore already answered by approved principles (see 4), and its fixture script models a superseded rule; keep it as history.
- **Two existing rules give natural limits for free:**
  - No automatic success on a natural 20 (Canon). Save bonuses run −4 to +4 for new characters (cap +7), so DC 22+ is a near-certain failure and DC 28 can't be passed. No hard cap on marching hours is needed.
  - A Short Rest takes 8 hours (Canon). A day with more than 16 hours of marching can't fit one, so it ends in a rough night under the existing rule. No new rule is needed.
- **Fatigue's combat bite starts at Spent and sharpens at Faltering** (Finding, 3,000 fights per row, party of four vs four raiders): fresh 98.6% wins, 14.1 party HP lost; Worn 98.6%, 14.4; Spent 96.2%, 16.7; **Faltering 90.3%, 20.6** (46% more damage taken). A forced march that reaches Faltering is the main way travel makes the next fight dangerous.

## 2. Reconciliation table

| Item | Status and locator | Notes |
|---|---|---|
| Fatigue ladder, five stacking levels | Canon: Clarity and Conditions, Fatigue paragraph (2026-12-07) | Worn −10 ft Speed, Spent −2 attacks, Faltering −2 Defense, Collapsing unconscious |
| Short Rest conditions, rough night, interruptions | Canon: Core Rules rest table and the paragraph after it | 8 hours; rough night gives no HP or Fatigue recovery |
| Long Rest safety test, wilderness bases | Canon: Core Rules rest table | 7 qualifying days |
| Worn to the Bone floor | Canon: Core Rules, paragraph after the rest table | A floor, never a daily +1 |
| Fortitude save for fatigue | Canon: Core Rules saving throws table | Might + Vigor; Providence substitution applies |
| No natural-20 auto-success on saves | Canon: Core Rules (rejected 2026-10-15) | Makes very long marches self-limiting |
| Hazard DC ladder 10/13/16/19 | Canon: Core Rules (2026-10-15) | Reused for exposure; the forced-march schedule extends past 19 by design |
| Capability floor | Approved principle | Already true of the ladder: only Collapsing removes actions |
| Hybrid accumulation (deprivation predictable, exertion and hazards saved) | Approved principle | Replaces ChatGPT's basic-needs save |
| Support is not Fatigue transfer | Approved principle | No conflict |
| Individual saves; split parties; carrying and supporting | Approved principles | Costs and pace penalties Open |
| 8-hour day; 2-hour extensions at DC 10 +3 | Approved | Save type = Fortitude (Canon) |
| Dominant hardship −2 / +0 / +2 / +4 | Approved | Replaces ChatGPT's one-rung stacking |
| Pace 75 / 100 / 125% | Approved | Hurried risk Open (Decision 2) |
| Terrain 1.00 / 0.90 / 0.75 / 0.50; road precedence | Approved | Progress only, not Fatigue |
| Save failure = +1 Fatigue | **Proposed** | Decision 1 |
| Hurried pace risk | **Proposed** | Decision 2 |
| Deprivation consequence | **Proposed** | Decision 3 |
| Base overland rate; Speed to overland; assistance numbers; Cautious benefits | Open | Not needed for the Fatigue validation |

**Contradictions found:** only between ChatGPT's two returns (save count and stacking), resolved above. **No contradictions with the Bible.**

## 3. Expedition Travel Rules v0.1 (playable draft)

### 3.1 Plan the day

Each traveling group chooses its **route, pace and hours**. Groups may split and travel separately; each resolves its own day (Approved). Before the group commits, the GM names the known pressures, the likely DCs and what a safer choice would cost (Proposed procedure, from ChatGPT's draft). When the outcome of a precaution is uncertain, one d100 test resolves it: Survival for a sheltered route or a water source, Athletics for a hard crossing.

### 3.2 Progress

Progress = base hourly rate × hours × pace × terrain (Approved; base rate Open).

| Pace | Distance | Risk |
|---|---|---|
| Cautious | 75% | None of its own; benefits Open |
| Normal | 100% | None within 8 hours |
| Hurried | 125% | See 3.4 (Proposed) |

| Route | Multiplier |
|---|---|
| Road or clear trail | 1.00 |
| Open countryside | 0.90 |
| Forest, hills, uneven ground | 0.75 |
| Mountains, swamp, dense wilderness | 0.50 |
| Extreme obstruction | GM ruling |

A road through a forest uses the road value. Terrain slows progress; it never adds Fatigue by itself (Approved).

### 3.3 Forced marching

The first 8 hours of travel at normal pace need no save (Approved). Each further 2-hour block requires every traveler in it to make a **Fortitude save** at the end of the block (Approved; Fortitude is Canon):

| Hours marched | 10 | 12 | 14 | 16 | 18 | 20 | 22 |
|---|---|---|---|---|---|---|---|
| Save DC | 10 | 13 | 16 | 19 | 22 | 25 | 28 |

Adjust the DC once, by the **dominant** hardship (Approved): −2 favorable conditions or effective preparation, +0 ordinary, +2 significant burden or difficult terrain, +4 severe burden or exceptional difficulty. Hardships don't stack.

**On a failed save, gain 1 Fatigue level** (Proposed, Decision 1). There is no automatic success, so long marches limit themselves.

**After the march:** a Short Rest needs 8 hours. Marching more than 16 hours leaves no room for one, so that night is a rough night under the existing rule (Canon consequence).

### 3.4 Hurried pace (Proposed, Decision 2)

Hurrying moves the forced-march schedule one block earlier: a hurried day makes its first Fortitude save at hour 8 at DC 10, then DC 13 at hour 10, and so on. One schedule, so the same hours are never checked twice.

### 3.5 Exposure and other hazards

A distinct environmental danger (dangerous cold, heat, storm) calls for **one Fortitude save per hazard per day** against the Hazard DC ladder (10 Minor, 13 Serious, 16 Grave, 19 Deadly), after precautions. Suitable gear, a sheltered route or a protected stop can remove or lower it. On a failure, gain 1 Fatigue level (same consequence as Decision 1). **A cause counts once:** weather used as an exposure hazard is not also the dominant hardship for a forced march that day.

### 3.6 Deprivation (Proposed, Decision 3)

Missing food, water or sleep already makes the night a rough night, with no HP or Fatigue recovery (Canon). The approved principle makes sustained deprivation predictable, with no save. Recommended draft: **a traveler who begins a day already a full day without water, or two days without food, gains 1 Fatigue level at dawn, and again each dawn until resupplied.** Sleep loss stays covered by the rough-night rule alone.

### 3.7 Capability, help and carrying

Fatigue's effects are only those on the ladder; a conscious character keeps their actions and defining capabilities. A **Collapsing** character is unconscious: companions may carry them or use a stretcher or sled, but they can't travel or act on their own (Approved). Supporting or carrying costs the helpers time, pace or burden, never a free bonus, and helpers don't stack without limit (Approved). Fatigue is never transferred (Approved).

**Placeholder for testing only (not a decision):** supporting a walking companion counts as significant burden (+2) for the helper; carrying an unconscious one counts as severe burden (+4) and the group moves at Cautious pace.

### 3.8 Recovery

Unchanged and Canon: a Short Rest recovers one level, never below the Worn to the Bone floor; a rough night recovers none; a completed 7-day Long Rest clears Fatigue and the tally; nights at a place passing the Long Rest safety test don't add to the tally.

## 4. Decisions needed before mechanical validation (in order)

1. **Failure consequence.** Does each failed travel Fortitude save (forced march or exposure) add 1 Fatigue level, with no daily cap? *Recommendation: yes.* The DC schedule already limits it; an uncapped 16-hour march costs an average traveler about 2.7 levels (see 5). This supersedes ChatGPT's one-save-per-day cap.
2. **Hurried pace.** Does hurrying shift the forced-march schedule one block earlier (first save at hour 8, DC 10)? *Recommendation: yes;* one schedule avoids double checks.
3. **Deprivation.** Does a traveler gain 1 Fatigue at dawn after a full day without water, or two days without food, until resupplied, with no save? *Recommendation: yes,* as the predictable consequence the hybrid principle calls for.

ChatGPT's two questions (one-rung stacking; a basic-needs save) need no vote: the approved dominant-hardship and predictable-deprivation principles answer both.

**Deferred until after validation** (needed for route and campaign tests, not for Fatigue math): base overland rate; whether combat Speed or Worn affects overland pace (*suggest:* a group moves at its slowest member's pace, and Worn bars Hurried pace instead of converting feet to miles); assistance numbers; Cautious-pace benefits.

## 5. Validation plan

Travel arithmetic needs no combat engine; a small deterministic harness does it. The calibration engine (`fight_pos`) supplies the fight cost of each Fatigue level.

| # | Fixture | Type | Output | Status |
|---|---|---|---|---|
| F1 | Forced-march odds by save bonus (−2 to +7) for 10–18 hours and each hardship | Exact arithmetic | Expected levels, chance of 2+ levels | **Executed** (below) |
| F2 | Fight cost by Fatigue level | Stochastic, calibration engine | Win %, HP lost, PCs down | **Executed** (section 1) |
| F3 | Same-cause audit: a cold, burdened, underfed day | Deterministic | Each cause applied once, with its own relief | Not executed |
| F4 | Long-day/rest interaction: 16 vs 18 hours marched | Deterministic | 18 hours forces a rough night | Not executed |
| F5 | Hurried vs forced-march equivalence (Decision 2) | Deterministic | No hour checked twice | Not executed |
| F6 | Route choice: road vs mountain shortcut; split groups at different paces | Deterministic, relative distance units | Arrival time, Fatigue, rough nights | Not executed (needs base rate for absolute times) |
| F7 | Campaign: 3-, 7-, 14- and 21-day journeys, with and without sanctuary, fights at entry Fatigue | Stochastic; extend `sims/roundtrip_worn_to_the_bone.py` | Fatigue by day, fights at Spent/Faltering, wipes, recovery | Not executed |
| F8 | Anti-spiral: worst one-day Fatigue reachable, and recovery paths | Deterministic | Highest level per choice set; days to recover | Not executed |

**F1 results (executed; ordinary hardship; expected Fatigue levels from the march, chance of 2 or more in brackets):**

| Save bonus | 10 h | 12 h | 14 h | 16 h | 18 h |
|---|---|---|---|---|---|
| −2 | 0.55 (0%) | 1.25 (38%) | 2.10 (79%) | 3.10 (98%) | 4.10 (100%) |
| +0 | 0.45 (0%) | 1.05 (27%) | 1.80 (65%) | 2.70 (92%) | 3.70 (99%) |
| +2 | 0.35 (0%) | 0.85 (18%) | 1.50 (50%) | 2.30 (81%) | 3.25 (97%) |
| +4 | 0.25 (0%) | 0.65 (10%) | 1.20 (35%) | 1.90 (66%) | 2.75 (90%) |
| +7 | 0.10 (0%) | 0.35 (2%) | 0.75 (15%) | 1.30 (39%) | 2.00 (69%) |

Hardship moves a 16-hour march for an average traveler from 2.3 levels (−2) to 3.1 (+2) and 3.4 (+4). **Reading:** a 10–12 hour day is sustainable (about one level, recovered by a Short Rest); 14 hours costs about two; 16 or more is a deliberate sprint that usually ends Spent or Faltering. That matches "escalating risk imposes practical limits", if that is the intended feel.

**Tabletop playtest (not simulatable):** route choice clarity, GM bookkeeping per day, split-party manageability, and whether players read the risk before committing.

## 6. Is the existing research enough?

Yes. The 2026-12-07 study (WFRP4e for physical fatigue and exposure, Only War for logistics and scarcity, Dark Heresy 2e for fear versus lasting harm, Ars Magica for sanctuary and recovery clocks) covers the design space this draft uses: foreseeable deprivation, exertion resisted by saves, preparation as mitigation, and sanctuary-gated recovery. The numbers are creator prototypes and are validated by the fixtures above, not by more source research. No new Council dispatch is needed unless F3–F8 expose a specific gap.

## 7. Sync notes for ChatGPT

- **The Bible now holds all 2026-12-07 approvals** (applied 2026-12-08). Treat them as Canon, and the batch queue as empty. Also new in Canon: Momentum's universal gain list is hit 1, shove 1, drop 2 (grapple and knock Prone removed); a basic Shove uses the Footing save, with attack-roll Shoves from abilities.
- **Supersede** the one-save-per-day travel proposal and its `travel_fatigue_fixtures.py` with this draft; keep both as history.
- **Engine:** `sims/calibration_engine.py` is still SHA `1ce0db17…` in the project. The Shove change (new SHA `7d22bcb0…`, defaults off, regression-identical) is in `sims/calibration_engine_shove_2026-12-07.patch`; apply it rather than replacing your file. The `MED_POLICY` medical-binding correction and the targeted Bleeding rerun are **not executed** yet by either side; confirm who runs them before starting.
- Build the travel harness as a separate module (`sims/travel_*.py`) that imports the engine only for fights; don't add travel rules to the engine.
- No canon writes, Council dispatch or workflow changes are requested.

## 8. Recommended next action

The creator answers Decisions 1–3. Then build the deterministic travel harness and run F3, F4, F5 and F8 (fast, no randomness), followed by the F7 campaign run. F6 waits for a base overland rate.
