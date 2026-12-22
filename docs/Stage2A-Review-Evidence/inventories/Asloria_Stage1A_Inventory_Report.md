# Asloria simulation infrastructure

**Stage 1A · December 19, 2026 · Read-only discovery for GPT and the creator**

**Ready for cross-environment comparison. Repository selection remains open.** Five distinct calibration engines are available. The strongest historical control is the December campaign replay. Controlled U1 is the strongest tested candidate for an opt-in extension. No persistent simulation host or maintained simulation Git checkout was identified. Nothing in this inventory designates a release or changes U1’s Draft status.

## A. Asset inventory

| Scope | Count | Interpretation |
|---|---:|---|
| Workspace files | 408 | Current and historical simulation-related files, including repeated working trees and caches |
| Saved files | 121 | Includes the three project attachments read through their supplied copies |
| ZIP member occurrences | 783 | Includes nested archives, repeated copies and frozen trees |
| Total locations | 1,312 | 529 external files plus their archived occurrences |
| Distinct byte sequences | 301 | Deduplicated by full SHA-256 across all locations |
| Python sources | 61 | Five calibration-engine builds. The rest include models, experiments, runners, test and report code |
| ZIP archives | 27 | 18 contain Python directly. The rest include supporting evidence and design packets |
| Suite and execution records | 25 | Includes separate diagnostics, superseded runs and paths without a saved run log |

The JSON is the source index. Look up a full digest in `assets` to see byte length, paths, archive member hashes, execution role, static imports, functions and linked suites where applicable. A `!/` marks a ZIP boundary. A saved path beginning with `Library:` identifies persistent storage. A scratch path documents a location visible in this session and may expire. Identical contents at different paths share one record. The code CSV gives one row per distinct source and the test CSV gives one row per suite. The commands are reconstruction guidance for a disposable copy if later authorized. No replay command was run.

### Five calibration-engine builds

Each is imported by a driver or test. None has a standalone main entry point. The shortened identifiers below refer to full SHA-256 values in the asset index. There is no verified engine Git commit. The GitHub commit in the U1 reports identifies rule text.

Paths in this table are relative to `/workspace/scratch/0f237bc3a819`.

| Family | Bytes | First comparison path | SHA-256 |
|---|---:|---|---|
| October project | 76,671 | `project_sources/02-calibration_engine.py` | `6868c00cd5aad36da79f08ad8a30ec9b6acb284904ef794c1eb7249f360decac` |
| Revised HP | 101,193 | `../c205d074bf40/calibration-review/calibration_engine.py` | `1ce0db17bb2684fecd0f83357bd276f73ee3b6ad48da3085edbdbf7ff34b7e14` |
| Shove | 104,222 | `../c205d074bf40/expedition-travel-v02/sims/calibration_engine.py` | `7d22bcb032f758dda25fc3239ab3c490f4028c5d56c729207178a77f85f3af06` |
| Campaign control | 105,322 | `../c205d074bf40/expedition-travel-campaign/sims/calibration_engine.py` | `c3e39f926892cdc163df0c0153848e76a10a0fa648c6128c890ebb50d5018ec6` |
| Native and controlled | 106,951 | `controlled/sims/calibration_engine.py` | `7c284a202e14e037870fca1ad70f39974cfac490f9f990d2ec11e2dd15c79051` |

The October file’s opening line says October 16. The project README dates the modeled version October 20 and the December 7 review brief explains the difference. The historical formula is `race_hp + tens(Vigor) + hp_bonus`, with a placeholder of 5. The revised implementation uses `race_hp * Vigor // 10 + hp_bonus`, default coefficient 2, permitted coefficients 2 and 3, and a selectable legacy additive mode. See the October constructor at line 67 and revised constructor around lines 84–93. The separate desk replay also implements revised HP. It is not a sixth calibration engine.

### Locations that matter most

| Location | What was found |
|---|---|
| `/workspace/scratch/0f237bc3a819` | Project attachments, supplied rules, GateA and cleancheck copy, U1 reference, adapter, native and controlled trees, nested acceptance archive, prior deployment review |
| `/workspace/scratch/c205d074bf40` | Revised HP engine, engine checks, desk recovery, early fatigue, four travel directories, patches, original reports and raw outputs |
| `/workspace/scratch/84c0ba0a8788` | Campaign replay, independent travel-only package, exposure overlay, patched stabilization module, run logs and results |
| `/workspace/scratch/e75a16e5f987/command-experiment` | Standalone Command protocol fixture with its evidence. No combat simulation there |
| `/workspace/scratch/a6a53bdd7fe7` | Duplicate project sources and Gate A inputs |
| Saved files | Both project and reviewed engines, pilot and expanded Phase 4 packages, independent G1–G3, exposure/cold, historical travel bundles, Gate A and all U1 milestones |

**Seven Python sources appeared only in scratch** within the inspected set. Prioritize `calibration-review/check_engine.py` because it contains 14 methods and requires a sibling October source. The others are the patched exposure copy of `travel_v02_stabilization.py`, exposure `make_report.py`, the two early travel `build_report.py` files and the historical source writers `wire_fights.py` and `augment.py`. The overlay also has a saved patch. Preserve the authoring scripts as provenance only. They write into existing source files and are unsuitable as launchers.

## B. Engine lineage

Arrows describe file or harness relationships, not Git history. The first relationship is inferred from the review brief and compatibility suite. The December builds are supported by patches, header changes, loader constants, archive comparisons and the controlled manifest.

```mermaid
flowchart TD
 O["October · 6868c00c"] -. review lineage .-> H["Revised HP · 1ce0db17"]
 H --> P["Phase 4 pilot, expanded and medical diagnostic"]
 H --> S["Shove · 7d22bcb0"]
 H -->|combined patch| C["Campaign · c3e39f92"]
 S --> V["Travel v0.2 F7 and stabilization"]
 V -. later travel modules .-> F["Follow-up and G1–G3 campaign"]
 W["Worn reference · 5ec6b499"] --> V
 W --> F
 C --> F
 F --> X["Exposure v0.1 hook branch"]
 C --> G["Gate A reference and limited engine comparisons"]
 R["U1 frozen reference"] --> A["I1–I7 adapter"]
 C --> A
 C -->|positional patch| N["Native driver · 7c284a20"]
 A --> N
 N --> U["Controlled U1 tree · fb4dcf9f"]
```

The Command fixture, ASL-EXP-001 desk replay, initial travel Fatigue model, independent travel-only proxy and three cold resolvers are separate test families. The independent proxy uses different save bonuses and omits combat. Its aggregate results cannot substitute for the full campaign. No later calibration-engine digest was identified.

### Same filenames with incompatible generations

| Package | Engine | travel_v02.py | travel_v02_stabilization.py | travel_followup.py | Purpose |
|---|---|---|---|---|---|
| First v0.2 validation | 7d22bcb0 | b93f4d58 | — | — | F3/F4/F5/F8 and reconstructed F7 |
| Stabilization rerun | 7d22bcb0 | b93f4d58 | 9646e492 | — | Retirement vs rejoin |
| Collapse follow-up | c3e39f92 | f50d8c81 | 50008c15 | dc639d5d | Carrier DC, aid costs and relief |
| G1–G3 and frozen U1 base | c3e39f92 | 8b540088 | a2dbfdad | dc639d5d | Thresholds, route decisions, calendar slots |
| Exposure v0.1 | c3e39f92 | 8b540088 | bf23afcf | dc639d5d | Added trial hooks and separate overlay runner |
| Controlled U1 | 7c284a20 | 8b540088 | a2dbfdad | 2cdc9542 | Revised loader digest and two evacuation modules |

The travel validation module `54e5ce1e` survives in all six generations. Its direct engine loader expects `7d22bcb0` and allows `1ce0db17` only through an explicit diagnostic option. The stabilization script’s direct main still calls that loader. Running it directly in a later campaign or controlled folder would encounter a digest mismatch. The later campaign obtains its engine through `travel_followup.load_engine()` and calls stabilization helpers with that engine. Preserve both routes and their pins.

The two Shove patch byte streams `ed47095f` and `c51699d4` differ at two blank context lines. Keep the patch paired with its original archive. The combined `c85f695c` patch starts from the revised HP engine and incorporates Shove plus the medical policy. Stacking it onto the Shove build would use the wrong base.

## C. Execution environment and host boundary

**No persistent deployment host was confirmed.** The accessible execution pattern is a Python process loading sibling files in an isolated work directory or an extracted replay. Stored JSON, logs, test transcripts, file hashes and reports document historical execution. A README or a Python main guard alone shows a possible launch path. Neither proves a particular shell command was typed, who ran it, or that it works today.

| Evidence level | Finding |
|---|---|
| Current capability observed | Linux x86-64, CPython 3.12.16, patch and sha256sum on PATH, NumPy 2.3.5 and Matplotlib 3.10.8 installed. Node available for auxiliary JavaScript. This inventory executed only metadata and evidence inspection. |
| Historical local execution | Desk unit transcript, travel smoke and results JSON, campaign baseline comparison, exposure logs, Gate A records and U1 comparison ledgers. Working directories are listed above. No persistent service is implied. |
| Evidence from saved packages | Phase 4 and independent travel-only runs have reports and outputs. The cold variants have reported results and V2/C2 has a transcript. Their original machine and exact shell history are unverified. |
| Source without matching full run evidence | Original standalone Worn CLI, the entire 14-method revised-engine check run, and the missing October launcher suite. Worn module use is separately evidenced. |
| Unknown | Creator PC checkout, Claude’s active files, real launch process, loaded runtime defaults, local changes, external scheduler and production Brief Rest notification. |

### How the historical drivers work

- **Recovery** uses either fixed event slots in the desk replay or a path-loaded calibration engine. Phase 4 uses the Python global RNG seeded per trial and the engine’s `run_expedition`. The pilot accepts an engine path. The expanded harness expects the exact sibling name and writes into `phase4_expanded/`. Its diagnostic changes one expression in memory. Its output directory must already exist.
- **Worn and travel** use an explicit directory argument or sibling import for the standalone Worn script. Stabilization temporarily supplies the intended engine via `sys.modules`, adjusts argv and the import path, then restores them. In campaign mode the loader checks the engine hash, loads it under `asloria_followup_engine`, changes the default medical policy from legacy to never, sets multiplicative HP and turns off Momentum, immediate combat injuries and in-fight stabilization. Shove AI and its Momentum trigger must be off. The runner checks the Worn hash as well.
- **Campaign** runs `python3 replay.py` from the extracted campaign root. It launches `sims/travel_campaign.py` in a subprocess and then `render_campaign.py`. Four workers are the wrapper default. Campaign and overlay use 600 paired seeds 260208–260807, separate keyed travel, encounter, injury, treatment and recovery draws, and combat reseeding by fight slot. Added days have distinct keys. Preserve the original roster, route, settings and slot names. The campaign writes JSON, Markdown and a handoff. Follow-up plotting uses Matplotlib. The overlay requires its companion campaign archive, the exposure patch, the overlay module and the stored baseline. Its CSV analysis separately uses NumPy seeds 20261209 and 20261210.
- **Deterministic replays** use local inputs with assertions enabled. The Gate A and U1 instructions specify isolated Python switches `-I -S -B`. Gate A needs CPython 3.12.16 for exact AST output. Controlled verification uses a temporary directory, nested native replay and GNU patch. It compares the reconstructed sources, imports, controls and saved expectations, then writes local evidence. The older independent travel replays document Python 3.10 or later where specified. Exact historical dependency versions beyond recorded requirements are unknown.
- **Configuration** is chiefly module globals, CLI flags, manifests and fixtures. Static Python inspection found no explicit application environment-variable keys in the scanned patterns. No engine-specific requirements lock, Docker build, CI launcher or daemon definition was found in the inspected simulation assets. No network, n8n credentials or agent calls are required by the documented U1 replay.

### U1 identity and wiring

| Verified object | Calculated SHA-256 |
|---|---|
| Original campaign engine | `c3e39f926892cdc163df0c0153848e76a10a0fa648c6128c890ebb50d5018ec6` |
| Native and controlled positional engine | `7c284a202e14e037870fca1ad70f39974cfac490f9f990d2ec11e2dd15c79051` |
| Nine-module ENGINE.sha256 | `fb4dcf9f61c1d6b20b2cbf98bd2a6d31842c289daae280962818aa63404ceae7` |
| Asloria_U1_Controlled_Integration_2026-12-18.zip | `9a93a4209e3b462ddb428087b6fc1deb725629443dcb53cc5e23e780f11d8260` |

The tree identifier is the hash of `controlled/ENGINE.sha256`. All nine listed modules matched. All 26 files in the outer archive matched their workspace counterparts. The two saved native ZIPs and embedded `accepted.zip` agree at `0fdce4b8500992b052096c2a21da05f3472c82344e1ea7a3da5887f50d996ba6`. The native driver is identical in both stages.

The native package pairs binding `da8782d1` with session `54f37f34`. Controlled U1 pairs `ea5bd1ec` with `da081d0b` and loader `2cdc9542`. It changes four files relative to the campaign tree and preserves five. Keep `positional.patch` and `session.patch` with the exact base. `review-delta.diff` is for inspection only. Applying it as a third patch would duplicate changes.

The opt-in call is `fight_pos(..., events=...)`. The default is `None`. The host owns scripted actions, eligibility and declared encounter end. The accepted driver exposes ordered slots and registers patient turn ends. The controlled binding preserves the same Fighter and session. The ordinary campaign trial in `travel_v02_stabilization.py` calls the driver without events and performs its own post-combat handling. No evidence established a live campaign loop supplying U1 events. Running both recovery paths would risk double processing.

The only located calls to `session.complete_brief_rest(qualified=True)` or its equivalent are test probes in `controlled/verify.py` at lines 119 and 121. The method in `controlled/sims/evacuation.py` at lines 246–251 checks the supplied qualification and phase, then clears ordinary Bleeding. The future host must own the eligibility and elapsed time and notify once after a qualifying Brief Rest, before the next action or leg. Do not infer it from encounter exit, movement or the overnight Short Rest. The callback does not independently heal or rejoin a patient. There is no verified maintained host call site.

## D. Test evidence and historical exceptions

See the test catalog for the working directory, candidate command, inputs, digest, outputs, limitations and evidence level of all 25 records. Existing output comparisons below are static. No game code was imported, no RNG was advanced by a simulation, and no test was repeated.

| Evidence | Recorded observation |
|---|---|
| Revised HP and recovery | Standalone desk 10 checks OK. Phase 4 pilot’s two-turn metric was invalid because counters reset. Preserve 459 vs 493 as superseded and 598 vs 598 as the reported corrected counts. Expanded package records ten regression flags and 18,600 trials, with a medical-action policy confound. |
| Travel | Initial reconstructed 21-day F7 had zero completions. The later full campaign reproduces field 212/348/40 and sanctuary 230/338/32 in completion/collapse/wipe order. G1 and G2 have zero travel collapse on that route. Those are different experimental setups. |
| Exposure | X1 reproduced 4,800 archived records, with 33,600 total records across 56 configurations. Three cold fixture generations remain separate. |
| Gate A | December 15 prerequisite block retained. After source delivery, December 16 ledger has 691 PASS, 0 FAIL and 3 BLOCKED of 694. The earlier assistance-order defect and its harness correction are recorded in D_discrepancies.md. |
| U1 reference and adapter | 55 fixtures, 120 branches, 269 event statuses PASS in both frozen reference and comparison records. Seven excluded. Adapter 7 groups, 27 paths and 156 events. Earlier deployment status PARTIAL is retained. |
| Native and controlled U1 | Three paths × three boundaries. The stored expected and actual dictionaries agree at all nine, 221 fields per boundary. Historical order H2 → H1 → H3, Ebb counts 1/0/1, identity retained. All eight disabled comparisons agree. The 30 before, after and controlled records match byte-for-byte. All 15 focused records report PASS, including reused evidence. |

**Preserve the three Gate A blocks.** `I5-packet` specifies Normal while Severe requires Cautious. `I7-gap-maiming` lacks the later Long Rest healing step for treated Maiming. `I7-gap-wake` lacks wake-versus-overnight-HP ordering. These are historical Gate A issues. U1 I5 uses a different fixture. No decision was made here. The source register also references `bible_batch_queue.md`, absent from the accessible source packet.

**U1 pins** are Combat 63, Core Rules 22, Clarity and Conditions 4, Skill Tests 65 and Decision Log 21. The saved source records cite Bible commit `9032daae4985d5bbcfb9a4295726d51a9594f134` and PRIMARY `asloria-full-2026-12-18-9ad2074f7e84ebaf`. The latter is a recorded source pin. No live revision change was requested. X01–X07 are excluded mechanics. Focused refusal checks do not convert them into resolved rules.

**Manifest coverage.** I compared 711 checksum entries across 93 manifest occurrences, including duplicate copies and nested archives. 701 matched, 10 referenced an absent file and none had a mismatched available digest. All ten omissions are copies of one reference-output manifest listing `ledger.html` in a reduced embedded reference folder. The complete U1 reference package contains the expected HTML at `4807c02b8e1df7c832c0f18ed60e6d2dde3747031ccedd61523f2d06f07c3764`. The embedded JSON matches. Keep the original reference replay for standalone output verification. The controlled package’s own three manifests cover 24 entries, all matched. Counts apply to checksum files, not every digest mentioned in prose.

## E. Consolidation assessment

**Recommendation only.** Use the exact G1–G3 campaign package `00d6aa41` as the first comparison control. Compare the nine-file controlled U1 tree as an additive candidate. Its deterministic acceptance supports the named events and boundaries. It does not establish equivalent full campaign distributions or compatibility with an unknown maintained host.

1. **Compare independent inventories first.** Match the PC and Claude copies by SHA-256, including driver, roster, travel, session, loader and patches. Obtain their actual launch command, working directory, loaded paths, Python and dependencies, switches, rest owner, branch and uncommitted changes if applicable. Resolve any divergent engine or host before selecting a baseline.
2. **Preserve the control and its tests.** Prioritize the scratch-only check suite, October comparator, revised HP tests, Worn source, all four travel generations, paired seeds, campaign baseline-regression file, Gate A blockers, frozen U1 ledgers, native and controlled evidence, and every checksum manifest. Keep the two original engine formulas in their documented contexts. Retain the minimal input snapshots and instructions required for offline replay.
3. **Separate experiments.** Keep the pilot and medical intervention, early fatigue, alternative Worn thresholds, independent travel proxy, environmental overlay and cold variants, Gate A candidate and Command protocol in clearly labeled historical or experimental collections. The campaign control must remain reproducible without exposure hooks or U1 enabled.
4. **Define host ownership before wiring.** Identify which code records legal rest, encounter end, stabilization, inventory and travel. Identify one session and one recovery owner per event. Record exact import order and loader digest. Include the actual host in any future authorized deterministic acceptance plan.
5. **Avoid unnecessary commits.** Keep immutable original replay archives and their hashes in retained artifact storage. Avoid redundant extracted trees, nested copies in source control, regenerated HTML and bulk trial dumps, caches, scratch helpers, private GM data in a public repository, live configuration, credentials, paid-service exports, copyrighted sourcebooks and unrelated Bible mirrors. For example, both 20,670,912-byte exposure JSON files share `1a3c46dc`. Preserve one retrievable original and its manifest before considering any later deduplication. No content was deleted.

## F. Access and coverage

- **Workspace and saved files.** Screened seven visible scratch workspaces, including two without relevant assets. Five contained relevant files. Enumerated 515 saved entries, checked shared listings and screened simulation-related names and contents. Read 121 relevant saved files, including three project scratch copies. One initial download failed and the retry succeeded. Historical output and source copies were read in place or from temporary read copies. ZIP members were examined in memory. No user source file was changed.
- **GitHub.** The account listing and its one accessible installation returned only [Hbentz20/Asloria-Design-Bible-Bridge](https://github.com/Hbentz20/Asloria-Design-Bible-Bridge). Branch heads were [main](https://github.com/Hbentz20/Asloria-Design-Bible-Bridge/commit/9032daae4985d5bbcfb9a4295726d51a9594f134) and [claude/wonderful-hopper-nzwv24](https://github.com/Hbentz20/Asloria-Design-Bible-Bridge/commit/55b3998bbf3c26e3490c74635b34dda5155fd3fe). Both returned 404 for `calibration_engine.py`, `sims/calibration_engine.py`, `sims/travel_campaign.py` and `sims/u1_events.py`. Default-branch searches for calibration_engine, fight_pos, travel_campaign, roundtrip_worn_to_the_bone and u1_events found no matches. This is targeted branch discovery, not an exhaustive search of deleted history or unlinked repositories.
- **n8n.** Screened 61 workflow headers and 33 table schemas. Inspected nine relevant workflow definitions, recorded in JSON. The Dispatch TEST ONLY marker `simulation_only` identifies mocked Council dispatch. No engine code, command runner or simulation host was identified in those definitions. No executions, credentials or private table rows were accessed. The other workflow bodies were not exhaustively audited.
- **Unavailable.** The project README points to `Documents\TTRPG\Asloria Sims` on the creator’s PC and describes roughly 70 scripts. No PC or Claude runtime was accessible. The 25 named missing Python companions below are documentation references, not verified existing files. The Showdown guide was also absent. No engine checkout or deployment location can be inferred from the Bible mirror, package dates or duplicate filenames.

`choice_matrix.py`, `commit_momentum.py`, `commit_reach.py`, `crit_sims.py`, `doctrine_move.py`, `doctrine_move2.py`, `doctrine_sims.py`, `dta_oracle.py`, `dta_sims.py`, `hitrun.py`, `melee_shot.py`, `move_check.py`, `ranged_sims.py`, `showdown_engine.py`, `showdown_open.py`, `showdown_open2.py`, `showdown_open3.py`, `showdown_sims.py`, `tempo_move.py`, `wheel_cunning.py`, `wheel_expr.py`, `wheel_sims.py`, `wheel_v2.py`, `wheel_v2_fights.py`, `wheel_v2_info.py`.

**Stop point.** Stage 1A ends with this inventory. No migration, repository change, deployment, broad simulation, paid specialist call, game ruling or workflow change was performed.
