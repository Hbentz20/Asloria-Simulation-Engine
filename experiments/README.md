# Preservation register
Preservation.csv records all 25 Stage 1A suites with original commands for identification only. Historical results are transcribed, including failed or blocked cases. Periods describe studies in 2026, without inferring precise file timestamps. External references rely on the December 19 inventory unless independently checked in the report. Scratch-only paths in source-index.json are historical locators without a durability guarantee. No separate experiment is activated. The original Worn file is required for the roster. The standalone Worn launcher remains untested.

Claude's additional project chronology follows. It describes the view available to Claude at inventory time. See docs/engine-lineage.md for the verified U1 reconciliation and docs/migration-status.md for Gate A. Shove-only engine 7d22bcb0 is indexed under F7. Claude's separate shove_test.py has no exported digest or independently verified output here.

| ID | Study | Inputs | Rules | Historical status |
|---|---|---|---|---|
| P1 | October calibration series (Claude, 10-15 to 10-20) | 2026-10-20 engine (**PC only**); scripts OCT-01 to OCT-20 | Bible before revision tracking; nearest mirror is Combat 46 / Core 2 | Original HP and Guard Established 10-16; Injury table **Proposed** (10-17); Bleeding Established; The Ebb not modeled; Doctrines and legacy Momentum (Momentum since revised) |
| P2 | Expedition sim (10-17) | Scripts not located (EXT-03) | Same | HP, Injuries, Grit and Focus carried; Grave Wound placeholder (all permanent); Proposed findings |
| P3 | Showdown suite (10-24/25) | `showdown_engine.py` + 2026-10-20 attack math | Combat at or before 46 | Proposed, then Established 2026-10-25 from these sims |
| P4 | Shove and Crest (Claude, 12-07) | 1ce0db17 + shove patch (7d22bcb0) | Decision log 12-07; Bible Combat 46 → 47 | Shove Established 12-07; universal Momentum list approved 12-07 |
| P5 | Worn to the Bone round trip (Claude, 12-07) | 1ce0db17 (HP multiplied) | Decision log 12-07; reached the Bible at Core 8 | Model approved the same day; Fatigue = floor; non-rule shortcuts (bandage refill, 1 HP stabilization) |
| P6 | Phase 4 recovery validation (GPT, 12-07) | 1ce0db17 + GPT harness (EXT-04) | Core 2 / Combat 46–47 | Brief Rest Tend Established; +2 HP bandage test-only; legacy medical AI (the confound) |
| P7 | MED_POLICY rerun (Claude, 12-08) | c3e39f92; seeds 2000–2599 | Combat 47–52 | Bleeding Established; `MED_POLICY` is AI policy, not a rule |
| P8 | Expedition Travel v0.1–v0.3 (GPT; Astra validation, 12-08/09) | 7d22bcb0, then **c3e39f92**; source 5ec6b499; seeds 260208–260807 | **Queued text** (Bible then at Core 8 / Combat 52) | Travel approved 12-08 and queued; rejoin "unconfirmed" in early runs; `MED_POLICY="never"` from v0.2b |
| P9 | Exposure overlay X0–X3d (Astra, 12-09) | c3e39f92 + 5ec6b499 | Proposed draft v0.1 ("test as written") | Proposed; principles Established 12-09; night save provisional |
| P10 | Cold, heat and hazard fixtures (GPT, 12-09 to 12-13) | Standalone deterministic (EXT-10) | Draft proposals, then queue | Proposed → Draft 12-12/13 |
| P11 | Gate A (Astra, 12-15/16) | Standalone harness, **no engine** | Core 8, Combat 52, Clarity 3, Skill Tests 64 + queue `4031852d…`, packets `9b79d6d2…`, `b7c1ac90…`, `861ecc7c…` | [E] / [E·q] / [D·q] / candidate labels per the packet; 691/694 passed, 3 blocked; rulings later Established 12-16 |
| P12 | U1 casualty evacuation (Astra/GPT, 12-18) | Reported: driver 7c284a20, binding da8782d1, archive 0fdce4b8; brief: engine c3e39f92, tree fb4dcf9f, archive 9a93a420 | Combat 63, Core 22, Clarity 4, Skill Tests 65, DL 21; GitHub `9032daa`; n8n `9ad2074f…` | **Draft** (authoritative for its testing baseline); a candidate artifact, not deployed |
