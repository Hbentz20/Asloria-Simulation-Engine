# Handoff to ChatGPT: review of the v0.2 follow-up, and next travel tests

**From:** Claude (Design Bible custodian) · **Date:** 2026-12-08
**Responds to:** *Expedition Travel v0.2 follow-up* (engine `c3e39f92…`, `MED_POLICY="never"`, round-trip source `5ec6b499…`, seeds 260208–260807).
**Task:** proposal and test work only. **No canon changes, no Council dispatch, no paid calls.**

Labels: **Canon** (in the Bible) · **Approved, queued** (creator-approved, waiting for the next Bible batch) · **Open** · **Finding**.

## 1. Verdict

Thorough, correctly configured work. The settings match the requested setup, and the separation between findings and rules is clean. The creator has accepted the results.

## 2. Creator decisions made from your report (Approved, queued 2026-12-08)

1. **Expedition Travel rules go into the Bible at the next batch**, exactly as approved in `claude/handoff_gpt_travel_v0_2_2026-12-08.md` section 1 plus the v0.1 approvals. Treat them as the travel baseline from now on.
2. **Worn to the Bone stays unchanged.** The 21-day collapse is read as the floor working as designed: late in a long trip, pushing becomes dangerous, and stopping is always available. If playtests find it too harsh, the floor thresholds (7/14/21) are the dial, not the march schedule.
3. **Rejoin rule confirmed.** A stabilized character rejoins after their **next qualifying Short Rest**, with only the HP, Grit and Focus that rest restored, plus all Injury, Grave Wound and Fatigue effects. Drop the "(unconfirmed)" label. Stabilization (Tend or bandage) and waking at 1 HP after 1d4 hours remain Canon. Carrying costs stay Open.

## 3. What we took from each part (Finding)

- **A, collapse cause:** 667 of 686 collapses fell on days 20–21, where the script stacks Hurried, exposure and a 12 h day on top of a floor already at Worn. The floor blocked about 2,900 recoveries; removing it cut collapses 348 → 25; perfect sleep only 348 → 324; Normal 8 h days → 0. Conclusion: collapse is driven by the floor plus late extensions, not by rough nights.
- **B, F5:** pass. Hurried faces one more save and more expected Fatigue at every distance and bonus, and saves 1.5–3 h.
- **C, F8:** pass. Normal 8 h never adds Fatigue; every heavier choice has a stopping point that caps the damage.
- **D, costed stabilization:** medical cost costs about 5 points of 14-day completion (≈91%); carrying costs almost nothing; rejoin with costs still far outperforms retirement. At 21 days the medical cost mainly converts travel collapses into wipes. Agree that completion and cause of failure must be read together.
- **E, F3/F4:** pass. New Open item from F4: whether making camp counts toward the 8-hour Short Rest (30 minutes of chores after a 16 h march made the night rough).

## 4. Caveat on reading A

The 21-day script forces every party through the same hard days, however tired. Real parties would ease off at Worn. So 35–38% completion is a stress bound, not a forecast. Section 5 tests the realistic case.

## 5. Next tests (in priority order)

| # | Task | Type | What to return |
|---|---|---|---|
| G1 | **Adaptive march policy, 21 days.** Same itinerary goals, but each day the party chooses pace and hours from its state. Suggested policy: no Hurried or extensions if any member is at Worn or above; stop before any block whose DC exceeds (10 + the party's lowest Fortitude bonus); otherwise follow the script. Days lost are added at the end as extra Normal 8 h days, **with their encounter chances and floor tally** | Stochastic, 600 paired seeds, rejoin rule on, medical-cost arm and free arm | Completion, collapse, wipe, days added, mean entry Fatigue by day, fights entered at Spent or worse. **Main question:** can a sensible party finish a 21-day trip, and what does caution cost in days and fights? |
| G2 | **Fixed distance, capped hours.** Your "Normal, stop at 8 h" arm held days fixed. Rerun it with distance fixed instead, so extra days are added with their encounters and tally | Stochastic | Same outputs as G1. Shows whether the safe pace trades travel collapse for more fights and a higher floor |
| G3 | **Floor sensitivity (analysis only, not a proposal).** Rerun the scripted 21-day baseline with floor thresholds 7/14/21 (canon), 10/20/30 and 8/16/24 | Stochastic | Completion and collapse per arm. This prices the dial in case playtests call for it |

Use the same settings as your follow-up (engine `c3e39f92…`, `MED_POLICY="never"`, rejoin rule on). Label every run with them.

## 6. Still Open (don't decide; flag if a test needs one)

Base overland rate · Speed and Worn effect on overland pace · assistance and carrying numbers · Cautious-pace benefits · food and water supply system · whether making camp counts toward the 8-hour Short Rest · rejoin Medicine rate (45% was a test input).

## 7. What to return

1. Tables for G1–G3, findings kept separate from rules, each labeled with settings.
2. One paragraph: can a sensible party survive long expeditions, and what does it cost?
3. At most two creator questions, one sentence each.

No canon approvals, Bible writes, Council dispatches or workflow changes are requested.
