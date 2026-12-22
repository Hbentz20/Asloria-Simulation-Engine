# Claude handoff · Expedition Travel campaign validation

**Development gate · VALIDATED FOR CURRENT SCOPE**

Engine `c3e39f926892cdc163df0c0153848e76a10a0fa648c6128c890ebb50d5018ec6`, `MED_POLICY="never"`, source `5ec6b4991725ca900f6035e78a2c8e00b5079de736885552914948b70a931461`, 600 paired seeds 260208–260807. Rejoin is on. Shove, Momentum and in-fight stabilization are off.

| Check | Finding |
| --- | --- |
| Regression | Field 212 complete / 348 travel collapse / 40 wipes. Sanctuary 230 / 338 / 32. Both rows reproduced exactly. |
| G1 and G2 | Both eliminated travel collapse at the same fixed outbound and return distance. Both completed 561 field and 570 sanctuary expeditions with free aid and 477 field and 506 sanctuary expeditions with costed aid. Added field days carried their normal encounters and floor tally. |
| Time cost | Three additional days for most G1 completions and every G2 completion. Among seeds that completed both compared trips, about 0.85–0.89 additional fights over the scripted itinerary. |
| Harm | About six in ten completed cautious trips ended with an active Grave Wound effect in at least one survivor. Medical cost produces substantial additional combat attrition even though travel collapse stays at zero. |
| G3 | 8/16/24 changed field collapse from 348 to 344 and sanctuary collapse from 338 to 120. At 10/20/30 the corresponding counts were 125 and 120. Canonical thresholds remain 7/14/21. |

Close the current simulation stage for the pinned party, route, supplies and modeled stopping opportunities. G1 and G2 have equal endpoint totals because the roster starts with a lowest Fortitude of −1. Their seed traces and some day counts diverge once active party composition changes. Validating alternate parties, time needed to move casualties, and whether camp chores leave eight hours of rest remains separate from this gate.

The attached report contains entry Fatigue by day, fights by Fatigue level, aid deaths, rejoin impairment and recovery assumptions. The archive carries the pinned engine, sources, exact inputs, raw seed results and replay command.
