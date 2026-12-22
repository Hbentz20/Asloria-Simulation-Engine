# TRAVEL · Historical control manifest
No result here changes a rule. A finding stays Proposed until the creator approves a change in the Design Bible.

## Authority at the time
1. P-Rest, 2026-12-08 07:18 UTC, bridge 6ac5554 per Claude’s 22 December review. Core Rules 8, Combat 52, Clarity 3, Skill Tests 64 and Decision log 19. The v0.1 review independently records the four non-skill revision numbers.
2. Approved, queued travel text in the enclosed v0.1 review §3, revised by v0.2 §1 and v0.3 §2. Later decisions prevail. Hurried first tests at hour 6. Rejoin was confirmed December 8. Keep these handoffs as evidence in place of the missing contemporary queue. P-Exped is later. Claude dates Established travel with Draft numbers and Established rejoining to the later record.

HP formula revised and Established 2026-12-07, numbers Draft. The archived engine line 154 labels the Injury table PROPOSED. Claude records Established 2026-10-17, numbers Draft. This correction leaves source bytes intact.

## Files and settings
Asloria-Expedition-Travel-Campaign-Replay.zip · `00d6aa41e2cf0973e764fc5aee543dec3f36b7141824ac67b14130e7b856b98f`
- replay.py invokes sims/travel_campaign.py, 14,335 bytes, `c536646feefa6ab642fdc88b2f2ed34b3431f33cca7b3a549c250ad0471dd5dd`. Its main builds 14 arms. run_arm supplies the route to travel_v02_stabilization.trial.
- travel_followup.load_engine pins `c3e39f926892cdc163df0c0153848e76a10a0fa648c6128c890ebb50d5018ec6`. The loader changes legacy medical AI to never, selects multiplicative HP and disables Shove AI, its Momentum trigger, Momentum, engine combat Injury application and in-fight stabilization. The harness handles injury and aid. Rejoin follows the next qualifying Short Rest with the actual restored pools and impairments.
- sims/roundtrip_worn_to_the_bone.py, 5,987 bytes, `5ec6b4991725ca900f6035e78a2c8e00b5079de736885552914948b70a931461`, supplies roster and foes. Claude’s 5,988-byte display variant ea168dac… is a reported derivative. It was not imported.
- Campaign settings and baseline-regression JSON are under fixtures in the candidate. Original root campaign-results.json remains in the replay at `647dc53d020f0795d2b3ac243d0bbaa36fbe526966b8eb6edba141f0dbbd80f4`. The original report, handoff and all three travel references are enclosed here. Outcomes.csv recounts all 14 archived arms including all six TRAVEL-G3 rows. The two standard scripted rows are shared with the control. No new campaign was run.

## Roster
Might, Poise, Vigor and Acuity in that order. Grit derives from Vigor, default racial HP 2. Every encounter starts at 60 ft with three light-armored raiders, attributes 55/50/50/50, Grit 1, each drawing sword, club or spear.

| Traveler | Attributes | Equipment | HP | Fortitude |
|---|---|---|---:|---:|
| Duelist | 60/55/55/55 | sword, light | 11 | +3 |
| Defender | 60/45/60/55 | sword, plate, shield | 12 | +4 |
| Spearman | 60/50/55/55 | spear, medium | 11 | +3 |
| Skirmisher | 40/60/50/60 | dagger, unarmored | 10 | −1 |

## Itinerary and test assumptions
Paired seeds 260208–260807. The harness keys camp, encounter, travel, injury, Tend and recovery by seed and slot with extra identifying fields where needed. It reseeds combat by fight, seed and slot. An extra day gets its own phase key. The base route uses relative progress units.

| Phase | Slots | Scripted schedule |
|---|---|---|
| Out, 80 | 1–9 | 8 h Normal except 3 at 10 h, 6 Hurried 8 h, 7 at 12 h |
| Site, 0 | 10–12 | zero travel, overriding validation slot 10 |
| Back, 84 | 13–21 | 8 h Normal except 14 at 10 h, 17 and 21 at 12 h, 20 Hurried 8 h |

Slot 3 and 17 have a scripted +2 hardship. Fixed weather only at hour 4 of slots 6, 13 and 20, DC 13/10/13. Added days finish each leg at Normal up to 8 h, with no weather, favoring caution. Travel and site encounter rates are 30% and 60%. Adequate food and water, shelter, no active threat and zero separate chore time. Field nights draw 25% rough (5 h sleep vs 6). Sanctuary protects slots 4, 5, 16 and 17. These frequencies and conditions are study inputs.

Free aid assumes access after victory. Costed aid grants one bandage to the highest-overkill casualty and one 45% Tend per other casualty, with death on failure. Supporting +2 and carrying +4 are historical placeholders. Main arms charge neither. Transport failure is tested separately. No universal rule follows from these choices.

TRAVEL-G1 adaptive uses a DC ceiling of 10 plus the lowest active Fortitude, checks Worn and can switch from Hurried. TRAVEL-G2 caps Normal at eight hours. These are simulated player policies. Initial minimum −1 limits G1, but active membership can change. Both policies tied on outcome totals, not on every seed or calendar. Active Grave Wounds affected 57.5–65.8% of cautious completions, a finding only. TRAVEL-G3 thresholds 8/16/24 and 10/20/30 are sensitivity tests. Canonical floor thresholds remain 7/14/21.

## Actual floor behavior
travel_v02_stabilization.recover calls travel_v02.rest (209–219). It increments the tally first for every nonsecure night, including rough nights. Secure nights hold the tally. floor_for uses bisect_right, so equality counts. New Fatigue is the greater of the new floor and old Fatigue minus one on qualifying rest or minus zero otherwise. Crossing 7, 14 or 21 immediately raises a lower score to Weary, Worn or Spent at that night’s resolution. A traveler at 0 on tally 6 rises to 1 even on a rough night. Night 14 raises 1 to 2. The later clarification agrees with the original behavior. The separate round-trip script simply sets combat modifiers from its tally.

An offline check of the archived rest function matched 1,860 expectations across prior tallies 0–30, Fatigue 0–4, secure or field, qualifying or rough and all three threshold sets. This includes artificial boundary combinations. No random campaign was executed.

## Historical limitations
No later inventory, gathering, camp logistics, exposure table, hex rate or U1 rules were added. The older module already has food and water deprivation flags. Adequate inputs keep them dormant. Only active members receive march tests, so pending casualties are skipped by roster filtering. This resembles a later exemption without implementing its later transport rule. The historical wake and rejoin logic remains in recover, including rough-night Grit and Focus rolls for positive HP. Do not interpret old scenario labels or similar outcomes as evidence of a later rules revision.
