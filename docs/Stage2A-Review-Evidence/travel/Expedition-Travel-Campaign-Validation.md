# Expedition Travel v0.2 campaign validation

**Development gate · VALIDATED FOR CURRENT SCOPE**

The campaign tests used the creator-approved travel and rejoin rules. Their approval is recorded as queued in Claude’s December 8, 2026 handoff. Worn to the Bone retains the canonical 7/14/21 thresholds. Other thresholds appear only in G3.

## Provenance and settings

- Combat engine SHA-256 `c3e39f926892cdc163df0c0153848e76a10a0fa648c6128c890ebb50d5018ec6`. `MED_POLICY="never"`. Shove AI, Momentum and in-fight stabilization are off. Combat uses `fight_pos`, the four source travelers, three source raiders and a 60 ft start.
- Round-trip source SHA-256 `5ec6b4991725ca900f6035e78a2c8e00b5079de736885552914948b70a931461`. Every campaign arm uses the same 600 seeds, 260208–260807.
- G1 and G2 compare free and costed post-victory stabilization. G3 uses free stabilization. Rejoin is on throughout. A qualifying Short Rest gates reentry and carries forward the HP, Grit, Focus, Ebb effects, Injuries, Grave Wounds and Fatigue represented in the pinned harness.
- **Test assumptions.** Use the original 80-unit outbound leg, three site days and 84-unit return leg. Extra Normal days go at the end of the leg that lost progress, before the site or trip end. Each covers up to eight hours and the last may be shorter to reach the exact target. Original hazards and two available sanctuary nights per leg stay on their itinerary slots. Each added day is a field day with a 30% encounter chance, a 25% rough-night chance and adequate food and water. Original travel and site slots keep 30% and 60% encounter chances.
- **Test assumptions.** Camp chores consume zero separately charged hours. The eight-hour Short Rest must still fit. The route uses one common relative terrain scale. The model gives temporary carrying and tending through travel for free in the main arms. A deterministic edge check exercises the transport halt with insufficient eligible carriers.
- **Medical-cost test assumptions.** One shared bandage per won fight goes to the highest-overkill casualty. Each remaining fallen traveler receives one Tend at 45% Medicine. Failed Tend is death. Access to the fallen is granted after victory.
- G1 consults current active travelers and the announced DC at each two-hour block boundary. If the day's announced schedule truncates Hurried to 7.5 distance or less, it chooses Normal 8 h when that covers at least as much. This tie-break is a test assumption. At the start the roster’s Fortitude bonuses are −1, +3, +3 and +4, so the initial DC cap is 9.

## Regression before the stochastic comparisons

| Camp | Prior complete / collapse / wipe | Replay complete / collapse / wipe | Result |
| --- | --- | --- | --- |
| Field | 212 / 348 / 40 | 212 / 348 / 40 | Exact |
| Sanctuary | 230 / 338 / 32 | 230 / 338 / 32 | Exact |

Pre-run deterministic checks passed for leg distance and phase order, no duplicate saves, Worn before next block, collapse stops march, no future roll in policy, added-day encounters and supplies, floor and rest gates, rejoin pools and wound carryover, healing limited to legitimate rests, insufficient carriers.

## G1 and G2 · Fixed-distance campaigns

**Settings:** engine `c3e39f92…`, `MED_POLICY="never"`, rejoin on, 600 seeds per row, floor 7/14/21. G1 scripted rows are shared with the regression and G3.

| Strategy | Camp | Aid | Complete | Travel collapse | Combat wipe | Other halt | Mean extra days¹ | Extra days among completions | Mean fights² | Spent+ fights³ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Scripted | Field | free | 212 (35.3%) | 348 | 40 | 0 | 0.00 | 0d × 212 | 6.70 / 7.21 | 762 (19.0%) |
| Scripted | Sanctuary | free | 230 (38.3%) | 338 | 32 | 0 | 0.00 | 0d × 230 | 6.74 / 7.27 | 571 (14.1%) |
| G1 adaptive | Field | free | 561 (93.5%) | 0 | 39 | 0 | 3.01 | 3d × 553, 4d × 8 | 7.88 / 7.97 | 671 (14.2%) |
| G1 adaptive | Sanctuary | free | 570 (95.0%) | 0 | 30 | 0 | 3.00 | 3d × 570 | 7.89 / 8.00 | 212 (4.5%) |
| G1 adaptive | Field | medical | 477 (79.5%) | 0 | 123 | 0 | 3.01 | 2d × 1, 3d × 471, 4d × 5 | 7.56 / 7.66 | 586 (12.9%) |
| G1 adaptive | Sanctuary | medical | 506 (84.3%) | 0 | 94 | 0 | 2.99 | 1d × 2, 3d × 504 | 7.63 / 7.73 | 180 (3.9%) |
| G2 Normal ≤8h | Field | free | 561 (93.5%) | 0 | 39 | 0 | 3.00 | 3d × 561 | 7.88 / 7.97 | 670 (14.2%) |
| G2 Normal ≤8h | Sanctuary | free | 570 (95.0%) | 0 | 30 | 0 | 3.00 | 3d × 570 | 7.89 / 8.00 | 212 (4.5%) |
| G2 Normal ≤8h | Field | medical | 477 (79.5%) | 0 | 123 | 0 | 3.00 | 3d × 477 | 7.57 / 7.66 | 586 (12.9%) |
| G2 Normal ≤8h | Sanctuary | medical | 506 (84.3%) | 0 | 94 | 0 | 3.00 | 3d × 506 | 7.63 / 7.74 | 180 (3.9%) |

¹ Per completed trip. ² Per started trip / per completed trip. ³ A fight is Spent+ if any active traveler enters at level 3 or higher.

### Added encounters, rejoin and lasting harm

| Strategy | Camp | Aid | Added days reached, all seeds | Added-day fight opportunities¹ | Paired extra fights² | Rejoins | Aid deaths | First-fight impairment³ | Completers with Grave Wound⁴ | Completers with Injury⁴ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Scripted | Field | free | 0d × 600 | 0.00 | +0.00 (212) | 2713 | 0 | 577 / 1066 | 127 (59.9%) | 175 (82.5%) |
| Scripted | Sanctuary | free | 0d × 600 | 0.00 | +0.00 (230) | 2677 | 0 | 573 / 1071 | 137 (59.6%) | 189 (82.2%) |
| G1 adaptive | Field | free | 0d × 4, 1d × 28, 2d × 4, 3d × 556, 4d × 8 | 0.83 | +0.89 (209) | 3273 | 0 | 639 / 1168 | 367 (65.4%) | 457 (81.5%) |
| G1 adaptive | Sanctuary | free | 0d × 3, 1d × 26, 3d × 571 | 0.83 | +0.89 (226) | 3217 | 0 | 633 / 1166 | 365 (64.0%) | 460 (80.7%) |
| G1 adaptive | Field | medical | 0d × 12, 1d × 86, 2d × 17, 3d × 480, 4d × 5 | 0.74 | +0.86 (184) | 2762 | 305 | 598 / 1097 | 281 (58.9%) | 344 (72.1%) |
| G1 adaptive | Sanctuary | medical | 0d × 8, 1d × 78, 2d × 4, 3d × 510 | 0.75 | +0.85 (204) | 2771 | 284 | 588 / 1095 | 291 (57.5%) | 369 (72.9%) |
| G2 Normal ≤8h | Field | free | 0d × 4, 1d × 29, 2d × 3, 3d × 564 | 0.83 | +0.89 (209) | 3278 | 0 | 638 / 1167 | 369 (65.8%) | 457 (81.5%) |
| G2 Normal ≤8h | Sanctuary | free | 0d × 3, 1d × 26, 3d × 571 | 0.83 | +0.89 (226) | 3218 | 0 | 633 / 1166 | 365 (64.0%) | 460 (80.7%) |
| G2 Normal ≤8h | Field | medical | 0d × 11, 1d × 88, 2d × 15, 3d × 486 | 0.74 | +0.86 (184) | 2766 | 305 | 598 / 1097 | 283 (59.3%) | 344 (72.1%) |
| G2 Normal ≤8h | Sanctuary | medical | 0d × 7, 1d × 77, 2d × 4, 3d × 512 | 0.76 | +0.85 (204) | 2773 | 283 | 588 / 1095 | 292 (57.7%) | 369 (72.9%) |

¹ Mean sampled opportunities per started trip, before the combat resolution gate. ² Mean actual fight difference vs the free scripted baseline for seeds that completed both trips, with the matched count in parentheses. ³ Distinct returning fighters who had a later fight, with the subset mechanically impaired by an Injury or Grave Wound shown first. ⁴ A completion is counted if any surviving party member has the indicated condition after the last night. Grave Wounds with no mechanical effect are excluded. The completion groups differ across arms.

### Mean entry Fatigue by calendar day

Each cell shows mean Fatigue among active travelers after travel checks and before combat or overnight recovery, followed by the number of parties reaching that day. Later cells describe the parties still in the expedition.

**Field**

| Day | Scripted free | G1 free | G1 medical | G2 free | G2 medical |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.00 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) |
| 2 | 0.00 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) |
| 3 | 0.42 (600) | 0.00 (600) | 0.01 (600) | 0.00 (600) | 0.00 (600) |
| 4 | 0.09 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) |
| 5 | 0.02 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) |
| 6 | 1.33 (600) | 0.52 (600) | 0.54 (599) | 0.50 (600) | 0.50 (599) |
| 7 | 1.49 (600) | 0.13 (600) | 0.16 (598) | 0.11 (600) | 0.11 (598) |
| 8 | 1.32 (590) | 1.00 (600) | 1.00 (597) | 1.00 (600) | 1.00 (597) |
| 9 | 1.14 (587) | 1.00 (598) | 1.00 (592) | 1.00 (598) | 1.00 (592) |
| 10 | 1.05 (585) | 1.00 (596) | 1.00 (589) | 1.00 (596) | 1.00 (589) |
| 11 | 1.02 (584) | 1.00 (596) | 1.00 (588) | 1.00 (596) | 1.00 (588) |
| 12 | 1.01 (578) | 1.00 (594) | 1.00 (583) | 1.00 (594) | 1.00 (583) |
| 13 | 1.35 (571) | 1.00 (589) | 1.00 (567) | 1.00 (589) | 1.00 (567) |
| 14 | 1.41 (566) | 1.34 (584) | 1.33 (560) | 1.34 (584) | 1.34 (560) |
| 15 | 2.00 (564) | 2.01 (577) | 2.00 (549) | 2.00 (577) | 2.00 (550) |
| 16 | 2.00 (564) | 2.00 (575) | 2.00 (545) | 2.00 (574) | 2.00 (545) |
| 17 | 3.02 (561) | 2.00 (573) | 2.00 (539) | 2.00 (573) | 2.00 (539) |
| 18 | 2.43 (558) | 2.00 (570) | 2.00 (530) | 2.00 (570) | 2.00 (530) |
| 19 | 2.14 (555) | 2.00 (569) | 2.00 (524) | 2.00 (569) | 2.00 (524) |
| 20 | 3.37 (554) | 2.00 (568) | 2.00 (518) | 2.00 (568) | 2.00 (518) |
| 21 | 3.30 (344) | 2.48 (568) | 2.48 (514) | 2.48 (568) | 2.48 (514) |
| 22 | — | 3.01 (567) | 3.00 (508) | 3.00 (567) | 3.00 (508) |
| 23 | — | 3.00 (567) | 3.00 (501) | 3.00 (567) | 3.00 (501) |
| 24 | — | 3.00 (564) | 3.00 (485) | 3.00 (564) | 3.00 (486) |
| 25 | — | 3.00 (8) | 3.00 (5) | — | — |

**Sanctuary**

| Day | Scripted free | G1 free | G1 medical | G2 free | G2 medical |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.00 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) |
| 2 | 0.00 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) |
| 3 | 0.42 (600) | 0.00 (600) | 0.01 (600) | 0.00 (600) | 0.00 (600) |
| 4 | 0.09 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) |
| 5 | 0.00 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) | 0.00 (600) |
| 6 | 1.33 (600) | 0.51 (600) | 0.53 (600) | 0.51 (600) | 0.50 (600) |
| 7 | 1.50 (600) | 0.12 (600) | 0.15 (600) | 0.11 (600) | 0.11 (600) |
| 8 | 0.85 (590) | 0.02 (600) | 0.04 (598) | 0.02 (600) | 0.02 (598) |
| 9 | 0.45 (587) | 0.01 (599) | 0.01 (595) | 0.01 (599) | 0.01 (595) |
| 10 | 1.06 (585) | 1.00 (597) | 1.00 (593) | 1.00 (597) | 1.00 (593) |
| 11 | 1.02 (584) | 1.00 (596) | 1.00 (591) | 1.00 (596) | 1.00 (591) |
| 12 | 1.01 (579) | 1.00 (593) | 1.00 (586) | 1.00 (593) | 1.00 (586) |
| 13 | 1.35 (573) | 1.00 (588) | 1.00 (572) | 1.00 (588) | 1.00 (572) |
| 14 | 1.41 (568) | 1.34 (584) | 1.34 (566) | 1.34 (584) | 1.34 (566) |
| 15 | 1.10 (566) | 1.08 (577) | 1.11 (555) | 1.08 (577) | 1.08 (556) |
| 16 | 1.03 (566) | 1.02 (575) | 1.02 (551) | 1.02 (575) | 1.01 (552) |
| 17 | 2.03 (561) | 2.00 (574) | 2.00 (546) | 2.00 (574) | 2.00 (547) |
| 18 | 1.26 (560) | 2.00 (572) | 2.00 (539) | 2.00 (572) | 2.00 (540) |
| 19 | 2.00 (560) | 2.00 (572) | 2.00 (536) | 2.00 (572) | 2.00 (537) |
| 20 | 3.33 (559) | 2.00 (571) | 2.00 (531) | 2.00 (571) | 2.00 (532) |
| 21 | 3.28 (369) | 2.48 (571) | 2.47 (528) | 2.48 (571) | 2.48 (528) |
| 22 | — | 2.11 (571) | 2.11 (523) | 2.11 (571) | 2.11 (523) |
| 23 | — | 2.03 (571) | 2.02 (514) | 2.03 (571) | 2.02 (516) |
| 24 | — | 2.00 (571) | 2.01 (510) | 2.00 (571) | 2.01 (512) |

## G3 · Scripted floor sensitivity

**Settings:** engine `c3e39f92…`, `MED_POLICY="never"`, rejoin on, free stabilization, 600 seeds per row. Alternative thresholds are analytical comparisons.

| Floor thresholds | Camp | Complete | Travel collapse | Combat wipe | Other halt | Fights by highest entry Fatigue, level 0/1/2/3/4/5 | Spent+ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 7 / 14 / 21 | Field | 212 (35.3%) | 348 | 40 | 0 | 660 / 1461 / 1134 / 447 / 315 / 0 | 19.0% |
| 7 / 14 / 21 | Sanctuary | 230 (38.3%) | 338 | 32 | 0 | 744 / 1682 / 1044 / 380 / 191 / 0 | 14.1% |
| 8 / 16 / 24 | Field | 212 (35.3%) | 344 | 44 | 0 | 671 / 1730 / 853 / 446 / 317 / 0 | 19.0% |
| 8 / 16 / 24 | Sanctuary | 448 (74.7%) | 120 | 32 | 0 | 938 / 1629 / 919 / 500 / 167 / 0 | 16.1% |
| 10 / 20 / 30 | Field | 434 (72.3%) | 125 | 41 | 0 | 931 / 1621 / 913 / 509 / 168 / 0 | 16.3% |
| 10 / 20 / 30 | Sanctuary | 447 (74.5%) | 120 | 33 | 0 | 1531 / 1036 / 939 / 510 / 137 / 0 | 15.6% |

## Interpretation

**Gameplay consequences.** Both caution policies reached the exact distance with zero travel collapses, completed 79.5–95.0% of runs, and usually took three additional calendar days. Among seeds that finished both policies, the cautious trip added about 0.85–0.89 fights versus the scripted trip. Around six in ten completed cautious expeditions ended with at least one mechanically relevant Grave Wound. The decision to stop trading travel hours for Fatigue was effective under this route’s supplies and campsite assumptions.

**Simulation artifacts.** G1 and G2 produced the same endpoint counts. The lowest Fortitude bonus is −1, so the opening G1 DC cap is 9. A member absent from the active roster can loosen that cap, which is why some completion calendars and individual outcomes differ. This party gives little evidence that G1 saves time at its save bonuses. The earlier travel-only screen used a lowest bonus of +2 and appended the added days after the return. Here the pinned builds and phase-specific distance targets control those inputs. Fights remain tied to itinerary slots and encounter probabilities. Assistance is free in the main arms and the medical test assumes post-victory reach and a fixed 45% Medicine chance. Rejoin retains the prior harness’s Grit and Focus recovery for conscious characters, including on rough nights.

**Mechanical balance.** The field floor reaches Spent on late added days while sanctuary keeps its minimum at Worn over the tested calendar. The G2 free arm entered Spent+ in 14.2% of field fights and 4.5% of sanctuary fights. No added-distance arm reached Collapsing from travel. The threshold sensitivity depends on where the nights and late checks land. The 8/16/24 field arm completed the same 212 trips as the canonical arm by count. In sanctuary it completed 448. The canonical floor remains the baseline.

**Remaining design gaps.** Absolute overland rate determines how many hours a real route requires. Carrying could change pace, hardship, and the capacity to choose a stop. Camp chores could make borderline nights rough. This route and its stop options do not establish that every route can be made safe.

## Replay and random draws

Run `python3 replay.py` from the extracted package with Python 3.10 or newer. The command verifies the input hashes, executes the deterministic checks and reproduces the two baseline rows before other campaign runs. It writes the report, handoff, configuration and raw results. The full seed list is in the settings manifest.

Original travel, camp, encounter, combat, injury, rest and medical draws retain the original itinerary-slot keys. Added days use phase-specific keys such as `out-extra-1`. Their dice do not shift draws for original slots. Prior fights and recovery still change party state, eligible saves and branch-level combat draw order. The gate compares matched scenario opportunities, with actual divergence kept in the per-seed records.
