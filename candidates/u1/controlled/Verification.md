# Asloria • U1 deterministic verification

**18 December 2026 · Final result: PASS for controlled integration**

All required comparisons matched. Each row has its own unit of accounting. Reference cases, checkpoints and regression records overlap.

| Suite | Expected | PASS | FAIL | BLOCKED |
|---|---:|---:|---:|---:|
| Native I5 boundaries | 9 | 9 | 0 | 0 |
| Frozen U1 cases A01–A10, B01–B12, C01–C10, D01–D09, E01–E14 | 55 | 55 | 0 | 0 |
| Frozen reference checkpoints, 120 branches | 269 | 269 | 0 | 0 |
| Adapter scenarios I1–I7, 27 paths, 156 checkpoints | 7 | 7 | 0 | 0 |
| Original regression records | 30 | 30 | 0 | 0 |
| Disabled comparisons, omitted keyword and explicit None | 8 | 8 | 0 | 0 |
| Focused safety and cleanup records, including reused I5 evidence | 15 | 15 | 0 | 0 |

The full native trace, disabled comparisons and post-control records were byte-identical to the accepted evidence. The integration and reference comparison ledgers reproduced their recorded hashes. The native summary changed only in the binding digest. The verification loader asserted import provenance for the integrated modules. Global RNG state stayed unchanged.

## Native I5

Each row matched all 221 observed fields at the named boundary. The saved order was H2 → H1 → H3. All three initial states and pre-leg states matched. Each path recorded one patient turn end, one accepted leg and zero Fighter resets.

| Boundary and path | Expected | Actual |
|---|---|---|
| H2 · Solo | Guard 0 → 5, Rin 2 → 6, patient HP 0, Grazed due | Guard 5 and 6, HP 0, due |
| H1 · Solo | One d6 of 3 holds Grazed | Grazed, one Ebb check |
| H3 · Solo | One bandage, 2¼ miles, wake delay 3 → 2 h | Stock 0, 2¼ miles, 2 h, stable at 0 HP |
| H2 · Walker | HP 6, Guard 5, Bleeding 1 | 6 / 5, Bleeding 1 |
| H1 · Walker | Lose 1 HP through Guard, no Ebb roll | HP 5, Guard 5, zero Ebb checks |
| H3 · Walker | Bound, HP 5, 3 miles | Bleeding 0, HP 5, 3 miles |
| H2 · Pair | Ebb severity Bleeding, HP 0, Guard 6 | Bleeding, 0 / 6, check due |
| H1 · Pair | One d6 of 4 holds severity | Bleeding, one Ebb check |
| H3 · Pair | Stable, Light weapon-arm Injury, 3 miles, wake 4 → 3 h | Injury retained, 3 miles, 3 h, pending Bleeding cost |

I1 preserved the casualty during Haul. I2 preserved movement spent through pack and method changes. I3 checked both bearer orders. I4 checked screening and damage. I5 covered the handoff. I6 covered interruptions and medical eligibility. I7 checked unaided load boundaries and regression parity. The 30 controls include native engine and legacy character calculations, scripted attacks and initiative, rest and Tend, original travel assertions and frozen replay. The controls retain their explicit, deterministic inputs.

## Bleeding distinction

Sources are [Clarity and Conditions 4, line 65](https://github.com/Hbentz20/Asloria-Design-Bible-Bridge/blob/9032daae4985d5bbcfb9a4295726d51a9594f134/tabs/08-clarity-and-conditions.md#L65), [Combat 63, lines 139–162](https://github.com/Hbentz20/Asloria-Design-Bible-Bridge/blob/9032daae4985d5bbcfb9a4295726d51a9594f134/tabs/07-combat.md#L139-L162) and [Core Rules 22, lines 61–67](https://github.com/Hbentz20/Asloria-Design-Bible-Bridge/blob/9032daae4985d5bbcfb9a4295726d51a9594f134/tabs/02-core-rules.md#L61-L67).

| ID | Expected | Actual |
|---|---|---|
| BL-T | Unsuccessful First Aid leaves Bleeding 2. Successful Tend removes it without automatic HP healing. | Roll 61 against 60 left 2. Roll 60 cleared it. HP remained 6 through the next patient end, zero Ebb checks. |
| BL-B | A bandage removes Bleeding 1 using one item. | Existing walker trace went from Bleeding 1 and HP 6 to 1 and HP 5, then 0 and HP 5. Stock went from 1 to 0. |
| BL-R | Only completed qualifying Brief Rest removes Bleeding 3. | Ineligible notification left 3. Qualifying notification cleared it to 0. HP stayed 6. |
| EB-R | A rough night allows ordinary waking once delay expires, without rejoining. | Pending bleeding, 0 HP, three hours remaining → 1 HP, still pending, inactive. Injury retained. |
| EB-Q | A qualifying night permits rejoining. The Bleeding survival cost denies overnight HP. | 0 HP → 1 waking HP + 0 overnight HP. Pending cleared. Rejoined with the Light weapon-arm Injury. Bleeding condition stayed 0. |
| EB-G | A Grazed survivor with the same qualifying rest gets normal overnight HP. | 0 HP → 1 waking HP + 2 overnight HP = 3. Rejoined with the pre-existing torso Injury. |

The last three checks used copies of the actual I5 arrival members and pre-injury base sheets with the existing recovery helper. Both overnight branches used the stabilization day and fixed pool rolls. This tests recovery eligibility and member state. No new overnight scheduler was added. The patient’s return at 1 HP represents waking, never an extra point of overnight healing.

## Unsupported inputs and cleanup

Each X check expected an Unsupported exception naming the relevant dependency and received that exception. **Only rejection was scored.** The seven gameplay questions remain excluded.

| ID | Exercised request | Result |
|---|---|---|
| X01 | Join with no existing solo Haul, inside the positional driver | X01 before lift or expenditure |
| X02 | Apply a lower bearer’s Ward to a higher Defense | X02 |
| X03 | Unscripted foe target selection with a held casualty | X03 |
| X04 | Haul without supplied casualty size | X04 |
| X05 | Combine flat Speed bonus and load | X05 |
| X06 | Force movement of a prospective second bearer | X06 |
| X07 | Overpower an existing hostile grip | X07 |
| CLEAN-EX | Unwind X01 and immediately run an ordinary encounter | Binding empty, MOVE and PRONE_ATK restored, original encounter result, state and draw tape matched |
| CLEAN-OK | Complete normal acceptance | Binding empty and both original flags restored |

The eight additional disabled comparisons used both actor orders at 0 and 200 ft, with the keyword absent or explicitly None. They matched the original engine’s initial reset, final actor fields, encounter statistics, winner and entire draw sequence.

## Corrections and evidence

The initial narrow probe found that the accepted session rejected a trained Tend against ordinary Bleeding 2 even at 60 against 60. It also lacked a Brief Rest completion hook. The correction was confined to the session and the affected checks were rerun. A separate verifier preflight caught a frozen travel import taking precedence over the integrated loader. The verifier now loads the integrated modules first and checks their exact paths and digests. Neither correction changed frozen expectations.

Inspect evidence/acceptance.json for every expected and actual field, evidence/focused.json for the 15 focused records, evidence/disabled.json for the eight direct pairs, evidence/post_controls.json for the controls and evidence/integrity.json for hashes. The original expected records remain inside accepted.zip. No remaining discrepancy was found within the authorized scope.
