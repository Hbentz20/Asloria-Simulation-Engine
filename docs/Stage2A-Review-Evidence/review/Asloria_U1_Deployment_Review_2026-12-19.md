# Asloria • U1 final deployment review

**BLOCKED · 19 December 2026 · For GPT and the creator**

The exact December 18 implementation is ready for independent inspection. The maintained deployment destination and its Brief Rest completion point could not be verified. The controlled acceptance evidence stands. U1 remains Draft.

**Smallest next action.** Provide a read-only snapshot or checkout of the simulation folder used for actual runs, including its launch command, the module that records a completed Brief Rest and, if applicable, the branch and commit. If the host is a local folder without Git, its absolute path and current file hashes are sufficient to identify it alongside the snapshot. No live write access is needed to close this review.

## 1 · Deployment target identification

| Question | Finding |
|---|---|
| Which repository, branch and revision? | Unknown for the operational simulation. The connected GitHub account exposed [Hbentz20/Asloria-Design-Bible-Bridge](https://github.com/Hbentz20/Asloria-Design-Bible-Bridge), with main at [9032daae](https://github.com/Hbentz20/Asloria-Design-Bible-Bridge/commit/9032daae4985d5bbcfb9a4295726d51a9594f134). Direct lookups of `sims/calibration_engine.py` returned 404 on both main and `claude/wonderful-hopper-nzwv24`. The bridge commit identifies the Bible only. |
| Is the supplied workspace a checkout? | The working directory has no Git repository. It contains snapshots, prior test trees, the project copy and the controlled integration. None provides a deployment remote or launch record. |
| Is another runtime identified? | The project README points to a PC archive at `Documents\TTRPG\Asloria Sims\`. Claude’s source manifest identifies the Claude Project as a source store. Neither establishes what currently runs. No simulation dependency was identified in 61 visible n8n workflow names and descriptions or the six relevant definitions inspected. That search cannot exclude an external host. |
| What is the verified source lineage? | The December 15 source manifest identifies `sims/calibration_engine.py` at `1ce0db17…` plus the recalibration patch yielding `c3e39f92…`. The campaign replay and controlled package establish this base by content. That identifies the intended code family, not an active deployment location. |
| Does the actual target match? | Unknown. The current deployed source, runtime settings, local changes and any intervening revisions were unavailable. No claim of zero drift is warranted. |
| Which HP formula runs? | Both the validated base and candidate default to `HP_MODE="mult"` and integer floor of racial value × Vigor ÷ 10, plus any existing HP bonus. Legacy add mode remains selectable. The October project copy at `6868c00c…` uses the obsolete additive formula at line 67 and is excluded. The actual host's loaded file and active HP mode remain unverified. |

**Dependencies to locate on the target.** The candidate uses colocated Python modules. `sims/u1_events.py` imports `evacuation.py`, which imports `calibration_engine.py`, `travel_v02.py` and `travel_v02_stabilization.py`. The travel layer also uses `travel_v02_validation.py`, `travel_followup.py`, `travel_campaign.py` and `roundtrip_worn_to_the_bone.py`. The campaign loader verifies a digest and dynamically loads the engine under an alias. Confirm the host resolves the intended files and shares the same initialized Fighters and session. The n8n PRIMARY identifier is a Bible mirror pin, not an engine deployment address.

## 2 · Focused diff and integrity

I compared the stored bytes and inspected the source statically. No acceptance code, regression, campaign or workflow was executed. All 26 ZIP entries matched the saved controlled tree. The input, engine and output manifests verified 9, 9 and 6 entries respectively. The supplemental diff accounts for every observed difference between the accepted sidecars and the integrated versions, including the loader pin.

| File in controlled/sims | Finding |
|---|---|
| calibration_engine.py | Byte-identical to the accepted positional candidate. Relative to the campaign base, only the positional event context and `fight_pos` / `_fight_pos` changed. The resolved-order sort expression is preserved. |
| evacuation.py | Added from the accepted session. Supplemental changes handle removal of ordinary Bleeding, expose the completion notification, and reject unsupported requests. |
| u1_events.py | Added from the accepted binding. Supplemental guards require explicit target handling for a screened patient and surface unaccounted native displacement. |
| travel_followup.py | Only the expected engine digest changed. The loader still rejects a mismatch. |
| Remaining five modules | Unchanged byte for byte. No unrelated HP, Guard, Injury, travel, initiative or recovery calculation was edited. |

The keyword-only `events=None` path retains legacy initialization. The supplied path uses existing objects and keeps remaining initiative slots after a GM declaration. Lines 930–940 of the candidate restore the ContextVar, MOVE and PRONE_ATK in a finally block. The saved normal and exceptional cleanup records agree. Cleanup does not undo changes to a partially processed game state. Discard a failed branch.

The saved native acceptance, disabled comparisons and post-control evidence are byte-identical to the prior archive. Recorded results remain 9/9 native boundaries, 55/55 reference cases, 269/269 reference checkpoints, 7/7 adapter scenarios, 30/30 controls, 8/8 disabled comparisons and 15/15 focused records. These overlapping counts are historical evidence.

**Fail-closed scope.** The reviewed X01–X07 requests have explicit refusal paths and matching saved exceptions. These cover an unstarted joint lift, unresolved Ward arithmetic, unsupplied target choice, missing size or physical eligibility, flat Speed bonus order, forced displacement and overpowering a hostile grip. No game ruling is inferred. The displacement guard can report a change after native movement has occurred. The host must abort that branch. The evidence covers the specified requests, not every possible external caller.

## 3 · Host boundary and the smallest change

**No runtime caller was found in the supplied simulation tree.** The only direct calls are the negative and positive verification probes at `controlled/verify.py` lines 119 and 121. The helper at `sims/evacuation.py` lines 246–251 rejects a non-true qualification, an active encounter and Dying or dead states. On success it sets only `patient.bleed` to zero. It advances no clock and changes no HP, Guard, treatment, inventory, Ebb severity, pending survival cost or rejoining state.

The helper trusts the caller’s qualification. It cannot independently establish elapsed quiet time, eligibility, or whether the host has already recorded that rest. No ordinary movement or encounter action directly invokes it. However, an external callback could assert qualification too early. The supplied test demonstrates the flag’s effect, not host scheduling.

**Required placement.** In the actual host’s successful Brief Rest completion branch, after the host validates and records the completed rest for the participant, and before the next action, travel dispatch or eligibility check, notify the same active session once for that completion. The existing host owns the quiet-time requirement, interruption checks and rest allowance. Use its completed-rest record to prevent duplicate delivery.

```python
# Proposed placement inside the host’s existing successful completion branch.
session.complete_brief_rest(qualified=True)
```

If the target lacks a notification, forward that existing committed completion event through one thin adapter. If the target has no authoritative rest record, keep this integration disabled until the owner identifies its source. Do not infer completion from elapsed encounter separation alone.

- Do not attach the notification to `exit_combat`, movement, the GM declaration, `on_declared`, ordinary travel or an attempted Tend. The declaration callback runs before outstanding patient slots can finish.
- Do not attach it to `_expedition_rest` at calibration_engine.py lines 1665–1685. That procedure applies Short Rest recovery and optional treatment. The overnight travel helpers also do not certify a Brief Rest.
- If a Brief Rest must occur between combat and departure, leave automatic departure empty, finish the pending patient slots, and let the host complete the rest before requesting the leg. The binding’s exit loop otherwise attempts departure immediately. Active ordinary Bleeding blocks travel in evacuation.py line 429.
- The archived campaign example at travel_v02_stabilization.py line 276 calls `fight_pos` without events. Its later casualty processing is legacy behavior. If this is the eventual host, explicitly select the opt-in path for the same session and avoid applying legacy stabilization a second time. No host was changed here.

**Bleeding distinction.** The condition uses the patient’s bleed field and ends on successful Tend, bandaging or completed Brief Rest. The Ebb’s Bleeding severity is tracked separately. Stabilization records the Injury and pending survival cost. The nightly recovery helper suppresses HP recovery on the stabilization night. The accepted comparison shows waking at 1 HP versus 3 HP in the Grazed control. Waking alone does not authorize rejoining.

## 4 · Deployment and rollback proposal

1. **Before authorization**, identify the running source and host event. Capture the loaded module paths, branch or local snapshot, revision, working changes, HP mode and existing loader pin. Compare the nine candidate files with the actual target and account for every difference. Stop on an unreviewed divergence.
2. **After separate authorization**, preserve a restorable snapshot of the engine, loader, sidecars, host wiring and configuration. Stage the reviewed tree with U1 disabled. Apply only the approved host notification if necessary. Keep its diff separate from the immutable candidate. Never stack `review-delta.diff` on the installation patches.
3. Confirm the staged engine and expected loader digest agree. Review the real completion path for premature or duplicate delivery. Enable only explicitly authorized sessions at a clean boundary. Do not infer permission to activate from a successful review.
4. **Rollback** on a digest mismatch, incorrect rest notification, unexpected default behavior or leaked binding. Stop new enabled sessions, omit the event binding, discard any interrupted branch and restore the entire matched snapshot, including the old loader pin and host configuration. Reload the prior runtime and confirm its imported paths, hashes and default settings. Resume only from a known-good state.

## 5 · Exact artifact

| Identifier | SHA-256 |
|---|---|
| Asloria_U1_Controlled_Integration_2026-12-18.zip · 478,987 bytes | `9a93a4209e3b462ddb428087b6fc1deb725629443dcb53cc5e23e780f11d8260` |
| Integrated tree · digest of ENGINE.sha256 | `fb4dcf9f61c1d6b20b2cbf98bd2a6d31842c289daae280962818aa63404ceae7` |
| Original campaign engine | `c3e39f926892cdc163df0c0153848e76a10a0fa648c6128c890ebb50d5018ec6` |
| Accepted and integrated positional engine | `7c284a202e14e037870fca1ad70f39974cfac490f9f990d2ec11e2dd15c79051` |
| Nested accepted replay | `0fdce4b8500992b052096c2a21da05f3472c82344e1ea7a3da5887f50d996ba6` |

Start with `controlled/README.md`. The three patch files, integrated simulation tree, verification script, saved evidence and manifests are present. The nested `accepted.zip` includes the original engine, source revisions in `native/frozen/revisions.json`, expected checkpoint ledgers and test scripts. Reproduction uses CPython 3.12.16, GNU patch and sha256sum offline. The review report remains separate to preserve the exact tested bytes.

**Disposition.** No deployment, publication, canon edit, workflow action, paid call or change to the accepted candidate was made.
