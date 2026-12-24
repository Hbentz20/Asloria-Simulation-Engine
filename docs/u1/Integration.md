# U1 Maintained-Engine Integration & Deterministic Acceptance Report

**PASS · 23 December 2026 · Draft · disabled by default**

The maintained positional entry point ran the cleared casualty host with fixed inputs. The disabled driver reproduced all 30 baseline records, and all eight positional comparisons matched. All five acceptance gates passed within the single-patient contract. There were zero failed or blocked scored checks on the final runs. The seven excluded interactions remain bounded.

## Current branch

Claude cleared [the C1 and C2 repairs](Final-Repair.md) at [88f47ec6dc226661cac9fc6ae15c6c366278eb3e](https://github.com/Hbentz20/Asloria-Simulation-Engine/commit/88f47ec6dc226661cac9fc6ae15c6c366278eb3e). This branch adds a condition-command guard and awaits the creator’s merge decision. The integration is available in the simulation branch only. It has not been merged into main, deployed or promoted beyond Draft.

- **Self conditions.** Use `("prone",)`, `("grab",)` or `("incap",)` on the acting character’s slot. An explicit matching roster key is also valid, for example `("grab", "R")` in R’s slot. The maintained parser rejects another target with `Unsupported` before initiative, movement or action costs. The same guard applies to outside-round commands.
- **Timing limit.** The host cannot apply Prone, Grabbed or Incapacitated to another character in a foe’s slot. A self command in the affected character’s later slot would apply too late to represent that event. Leave such interactions unsupported.
- **Resolved pushes.** `actions[(1, "F")] = [("push", "R", 10)]` applies the resolved displacement immediately on the foe’s turn. The next character acts with updated positions, reach, support and load. The push spends no voluntary movement.
- **Threshold hits.** Each new threshold hit requires a recorded Injury. For native hits, supply d10 and d100 pairs in hit order through `rolls[(round, "injury")]`. See the repair report for scripted dice and targeting.

## Initial integration review

| Item | Pin |
|---|---|
| Repository | Hbentz20/Asloria-Simulation-Engine |
| Branch | `integration/u1-casualty-evacuation-v1` |
| Parent on main | [15d81b154f4ed75b5c5e130c910545105b773103](https://github.com/Hbentz20/Asloria-Simulation-Engine/commit/15d81b154f4ed75b5c5e130c910545105b773103) |
| Implementation and test evidence | [2179dbef77aaab48afca59bdd2efa6e105ae9508](https://github.com/Hbentz20/Asloria-Simulation-Engine/commit/2179dbef77aaab48afca59bdd2efa6e105ae9508) |
| Tested implementation tree | `d705777a36fe095af2b7b636dfe33a1fd1461ac9` |
| Design Bible bridge | [56d135b4c7215c9453f2fbf57ff30521245cf682](https://github.com/Hbentz20/Asloria-Design-Bible-Bridge/tree/56d135b4c7215c9453f2fbf57ff30521245cf682) |
| n8n PRIMARY, read only | `asloria-full-2026-12-23-18b945ccb3fafc77` |
| Revisions checked against both inventories | Combat 67, Core Rules 25, Clarity and Conditions 6, Decision log 23 |

[Implementation diff](https://github.com/Hbentz20/Asloria-Simulation-Engine/compare/15d81b154f4ed75b5c5e130c910545105b773103...2179dbef77aaab48afca59bdd2efa6e105ae9508) · [Branch diff including this report](https://github.com/Hbentz20/Asloria-Simulation-Engine/compare/15d81b154f4ed75b5c5e130c910545105b773103...integration/u1-casualty-evacuation-v1) · [Test output](acceptance.txt) · [Current manifest](../../manifests/u1-final.sha256)

The initial integration preserved all 88 parent files. The final branch updates the README and migration notes. Original evidence and frozen December 18 references retain their historical scope.

## Source identity

The creator supplied Claude's December 23 CLEAR determination. I could not independently retrieve Claude's review text. I verified the full saved source and final correction against the previous final-correction record, then checked the behavior independently. The four relevant bridge files matched the SHA-256 values in the bridge manifest. Combat’s moving-casualty rules, the December 23 decisions, Core’s rest table and Clarity’s Bleeding entry govern this run.

| Source | SHA-256 |
|---|---|
| Asloria_U1_Reach_Source_2026-12-23.zip, prerequisite only | `b4615a4e2a678a15957a3c8f8cb45535cff7b6d2bf5d3ffada52114c1576aa53` |
| Asloria_U1_Reach_Verification_2026-12-23.md | `12291024b79bc39c8aa779a45dc035b56ff0a648fdcc59cc64e4018b4e4f4b27` |
| Asloria_U1_D3a_Reach_2026-12-23.patch, required | `16cd87e06eb0a1a737cdd39099665fa08f347178397572ea9286369972038ca1` |
| Corrected candidate.sha256, eight files | `6ffc89ed9c7454a46fbc8206ddc2f822ce2ff1b9488b4a172bee35e2d795eed2` |
| Corrected evacuation.py | `040f45c4b97ce09c637eabdb60f1823dc26335512d3015522a265824867ae56f` |
| u1_events.py | `f83febc7929e149e600c9029284439279682e033e6da22e9a8fd222bcd551b53` |
| test_host.py | `6809ad57d7cac441491694fa86181c0773d5ddd197c3116d3e8b72c579ece81c` |
| Historical campaign engine | `c3e39f926892cdc163df0c0153848e76a10a0fa648c6128c890ebb50d5018ec6` |
| Event-capable positional driver | `7c284a202e14e037870fca1ad70f39974cfac490f9f990d2ec11e2dd15c79051` |
| Native accepted.zip | `0fdce4b8500992b052096c2a21da05f3472c82344e1ea7a3da5887f50d996ba6` |

The Reach ZIP alone still unconditionally released a supporter. Its source manifest began with `4ef0013f`. I verified its original SHA256SUMS in a clean extraction and applied the complete patch with `patch -F0 -p1` to a separate copy. All eight corrected hashes matched before integration. The branch contains the complete corrected files. Do not reapply the patch. Two trailing blank lines reported by Git, one each in evacuation.py and u1_events.py, preserve the cleared bytes.

## Architecture and operating limits

Use a fresh CPython process at the repository root. Import `from sims import positional`. The entry point reuses the accepted event-capable driver under `candidates/u1/controlled/sims`. The historical root calibration engine and replay launcher remain untouched. The driver uses standalone sibling imports and module-level simulation flags. The loader checks import origins and refuses a conflicting engine. Use separate processes for independent simulations.

- With `positional.fight_pos(party, foes, maxr)` or `u1=None`, the native driver runs with its original reset and event-free behavior. The default import does not load the casualty modules.
- To opt in, import `from sims import casualty`. Initialize live `positional.engine.Fighter` instances, positions, gear and casualty state. Construct `casualty.Evacuation(fighters, gear, awake=..., walk=..., size=..., ebb=...)` and `casualty.Host(session, run_id)`. The cleared roster uses R and B as bearers, M as medic, P as patient and F as foe. Supply clean sheets for rebuilding pre-existing injuries when required.
- Pass the host through `u1=host`. Map `actions[(round, actor)]` to ordered command tuples and `rolls[(round, "fall")]` or `rolls[(round, "end")]` to resolved dice. An empty sequence holds position and runs end effects. An omitted slot uses native combat when supported. Supply linked movement and screened targeting explicitly. Keys start at 1 per driver call. The fixed-input test file contains executable examples.
- The driver resolves initiative and owns combat slots, including skipped patient turns. The binding consumes that order. A GM end signal through `end_after=(round, actor)` takes effect at the driver boundary. The host preserves any remaining due slots. After combat, `outside_round` takes an explicitly resolved order only while Dying continues. No parallel combat initiative loop runs.
- The host owns contact, quiet minutes, recorded Brief Rest delivery, travel and overnight transitions. One uninterrupted qualifying ten-minute interval can close contact and spend one rest. Regained contact interrupts it. A rough night restores the rest allowance without normal HP or Fatigue recovery. Bleeding persists outside rounds and bars marching, including transport of a bleeding passenger.
- The maintained path tracks distances for all nonpatient actors. A resolved push moves a lone hauler with the patient, releases a pushed member of a pair, and leaves a walking companion in place. Support continues exactly through the supporter's reach. Once broken it requires a return and an Interact. Forced displacement spends no voluntary movement.
- An invalid combat call rolls back the entire call, including earlier commands in that call, nested inventory, action budgets, event log and dice state. Existing fighter references are preserved. Outside-round and march requests use the same protection. Call the maintained interface for this guarantee. Direct low-level calls to the frozen modules bypass it.

The supported scope is one casualty, one-dimensional resolved geometry, baseline combat flags, a single fresh supplied safe road leg and one overnight period. A second Dying party actor, an unresolved displacement, or an unsupported travel boundary stops the operation. The adapter does not choose rescue actions or targets. No stochastic campaign, paid Council call, deployment, rules publication, Design Bible edit or main merge was performed.

| Exclusion | Enforced boundary |
|---|---|
| X01 | No simultaneous lift from the ground. Join requires an existing hauler. |
| X02 | No stacked Ward. D4 permits one eligible reaction on the higher Defense. |
| X03 | No automatic target selection through a screen. |
| X04 | No inferred size, solo feasibility or casualty gear transfer. |
| X05 | D5 covers known flat modifiers before halving. Undefined modifiers are refused. |
| X06 | D3 and D3a cover resolved signed pushes. Other unresolved displacement, pulls and contests remain excluded. |
| X07 | No new opposed rescue from a hostile Grab. |

## Initial deterministic evidence

| Gate | Observed | Result |
|---|---|---|
| A · Disabled | 30/30 baseline records before loading U1, 8/8 omitted or explicit disabled comparisons through the entry point | PASS |
| B · Native | 3/3 I5 paths and 9/9 boundaries. One patient end per path, Ebb counts 1, 0, 1 and zero fighter resets | PASS |
| B · Cleared host | 127/127 host, 76/76 focused, 18/18 reach | PASS |
| B · Maintained interface | 23/23 driver and lifecycle checks, 96/96 Support displacements | PASS |
| C · Frozen | 55/55 cases, 120/120 branches, 269/269 checkpoints | PASS |
| C · Adapter | 7/7 scenarios, 27/27 paths, 156/156 checkpoints | PASS |
| D · Existing | 10/10 historical controls, 30/30 post-integration records, 15/15 controlled safety checks | PASS |
| E · Refusal and rollback | 25/25, including X01–X07 probes and late failures | PASS |

Counts overlap. The 96 new combinations cover four reach values, three starting offsets and eight signed displacements. The native attack test places the medic at the actual destination. The frozen scripts retain their own reach inputs and outputs. Results cover both Ebb timing directions, scripted end effects, solo and team movement, Speed and load changes, interrupted rest, Guard, Bleeding, Mortal survival and overnight Injury progression.

During development a frozen travel import conflicted with the maintained module and the origin guard rejected it. The harness now preloads the pinned travel module. A deliberately incomplete Mortal injury tape exposed an index error after resource use. The maintained boundary now restores state and reports malformed input. Both were corrected before the final runs. Repeated runs produced identical text and all ten JSON digests. The frozen comparison, integration ledger, summary and engine controls were byte-identical to their original baselines. Final scored failures and blocks were zero.

## Verify the final branch

Run from a clean checkout of `integration/u1-casualty-evacuation-v1` with CPython 3.12.16, assertions enabled, GNU patch, sha256sum, diff and a POSIX shell. The maintained script includes the historical controls, controlled U1 replay, frozen acceptance and disabled equivalence comparisons.

```sh
set -eu
sha256sum --quiet -c manifests/u1-final.sha256
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 -I -S -B tests/deterministic/u1_conditions.py > "$tmp/conditions"
diff -u docs/u1/condition-results.txt "$tmp/conditions"
sh tests/regression/maintained.sh > "$tmp/maintained"
diff -u docs/u1/acceptance.txt "$tmp/maintained"
python3 -I -S -B tests/deterministic/u1_repairs.py > "$tmp/repairs"
diff -u docs/u1/repair-results.txt "$tmp/repairs"
```

The [condition checks](condition-results.txt) cover three valid self commands, three rejected cross-character commands, state preservation and the foe-first push. Compare the other two runs to the unchanged [maintained output](acceptance.txt) and [repair results](repair-results.txt).

The [final manifest](../../manifests/u1-final.sha256) lists every tracked path except itself, sorted by path in byte order. Its SHA-256 identifies the integration contents. Git supplies the exact commit and tree identifiers independently. The historical checksums in `manifests/hashes.sha256`, `manifests/u1-v1.sha256` and `docs/u1/repair.sha256` belong to the Stage 2A, original integration and repair checkouts respectively. Keep those files unchanged.

```sh
git rev-parse HEAD
git rev-parse 'HEAD^{tree}'
sha256sum manifests/u1-final.sha256
git diff --name-status 88f47ec6dc226661cac9fc6ae15c6c366278eb3e HEAD
git diff 88f47ec6dc226661cac9fc6ae15c6c366278eb3e HEAD -- sims/casualty.py
```

## Rollback and decision

Omit the host to disable U1. To inspect the cleared predecessor, use `git switch --detach 88f47ec6dc226661cac9fc6ae15c6c366278eb3e` in a clean checkout. To reverse only the final preparation while keeping branch history, verify that the branch tip is the reviewed preparation commit and revert that commit on the isolated branch. No deployment or persisted workflow state needs reversal.
