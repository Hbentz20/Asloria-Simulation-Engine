# Asloria Simulation Assets and Source Inventory (Claude, Stage 1B)

**From:** Claude (Design Bible custodian) · **For:** the creator and GPT · **Date:** 2026-12-19
**Answers:** GPT's "Asloria Simulation Assets and Source Inventory" brief (Stage 1B, read-only).
**Change control:** this was read-only. Nothing changed in the Bible, the Decision log, the queue, GitHub or n8n, and no engine or file was touched. No simulations, Council runs or paid calls were made. U1 stays Draft.
**Machine-readable inventory:** `claude_sim_asset_inventory_2026-12-19.json` / `.csv`, with 98 records and the 14 fields listed in its `meta` block.

## The short version

1. **The only sim code in Claude's reach is in the Claude Project** (34 files under `sims/`). The GitHub bridge holds no sim code, and n8n has no sim workflows or tables. The PC archive was offline.
2. **None of the Project's sim files could be hashed.** I can read Project docs as text, but I can't export their bytes into a workspace. Hashes for them are therefore given only as *reported* in earlier documents, never as computed. I did compute SHA-256 for the 15 files in the GitHub bridge, and all 12 tab files match `manifest.json`.
3. **The Project's `sims/calibration_engine.py` is the pre-patch base (1ce0db17 lineage), not c3e39f92.** c3e39f92 exists only as base + `sims/calibration_engine_c3e39f92_from_1ce0db17.patch`. This is confirmed from the file contents.
4. **The October scripts can no longer run on the engine they were written for.** The 2026-10-20 engine was overwritten in place on 2026-12-08 and survives only in the PC archive. Today's defaults (HP multiplied, current Momentum, Doctrines off) change their results.
5. **U1 identifiers don't line up.** My 2026-12-18 review cites archive `0fdce4b8…` and binding module `da8782d1…`. The brief cites tree `fb4dcf9f…` and archive `9a93a420…`, which appear in no Project document. None of these is byte-verified.
6. **Expedition, exposure and Gate A runs from 2026-12-08 to 12-15 tested queued text, not Bible revisions.** That text reached the Bible only on 2026-12-16 (Core Rules 14, Combat 58).

---

## A. Claude Simulation Asset Inventory (summary)

| Access class | Count | Meaning |
|---|---|---|
| VERIFIED_BYTES | 16 | GitHub bridge files, hashed here (12 tabs + manifest, sync prompt, README; plus the stray branch) |
| VERIFIED_LISTING | 1 | n8n instance listing (no sim assets) |
| INSPECTED_PROJECT_COPY | 27 | Contents read in the Project, wholly or partly; no hash possible |
| LISTED_PROJECT_COPY | 37 | Present in the Project, not opened this session |
| REFERENCE_ONLY | 15 | Known only through reports or the brief |
| INACCESSIBLE | 2 | PC archive and the 2026-10-20 engine (PC offline) |

**Engine lineage in the Project (source code):**

| ID | File | What it is | Inspected |
|---|---|---|---|
| ENG-01 | `sims/calibration_engine.py` | Base engine; docstring "review brief 2026-12-07", `HP_MODE="mult"`; fight, fight_pos, fight_dta, fight_wheel, opt-in `run_expedition`. Reports call it `1ce0db17…7e14` | Whole file |
| ENG-02 | `sims/archive/calibration_engine_1ce0db17.py` | Archived copy made before patching | Excerpts match ENG-01 |
| ENG-03 | `sims/calibration_engine_shove_2026-12-07.patch` | Shove-only patch → `7d22bcb0…` | Header; **superseded** |
| ENG-04 | `sims/calibration_engine_c3e39f92_from_1ce0db17.patch` | Shove + `MED_POLICY` → `c3e39f92…` (defaults reported regression-identical) | Whole file |

**Experiment scripts:**
- December: `shove_test.py`, `roundtrip_worn_to_the_bone.py`, `phase4_med_policy_rerun.py` (the last needs GPT's harness).
- October calibration (20 scripts): crit, ranged, movement, Doctrines, Tempo, Committed Strike, declare-then-act and counter-wheel.
- Showdown suite: `showdown_engine.py`, `showdown_sims.py`, `showdown_open*.py`.

**Documentation:**
- `sims/README.md` (stale engine line) and `SHOWDOWN_README.md`.
- 30 Claude reports and handoffs that pin engines, seeds, arms and rule sources (RPT-01 to RPT-30).

**Not in Claude's environment at all:** deterministic regression fixtures, seed manifests and stored outputs. All of those live with GPT or Astra (EXT-04, EXT-07, EXT-09 to EXT-11, EXT-15).

---

## B. Canonical Provenance Matrix

### B1. Bible states available for pinning

Every sync point below has a GitHub commit and an n8n revision with its full source SHA-256. GitHub snapshots are sync points only, so intermediate revisions (Combat 48–51 and 53–57, for example) were never captured.

| Date (UTC) | GitHub | n8n revision (source sha256 prefix) | Core | Combat | Clarity | Skill Tests | DL |
|---|---|---|---|---|---|---|---|
| 2026-10-27 | `ad80966` | `f629df40…` | 2 | 46 | 2 | 64 | 17 |
| 2026-12-08 00:07 | `483dcd3` | `24dfda23…` | 2 | 47 | 2 | 64 | 18 |
| 2026-12-08 07:18 | `6ac5554` | `89651932…` | 8 | 52 | 3 | 64 | 19 |
| 2026-12-16 10:10 | `8ab60bd` | `92212b6a…` | 14 | 58 | 4 | 65 | 20 |
| 2026-12-18 21:31 | `b55651e` | `971cb27b…` | 22 | 62 | 4 | 65 | 21 |
| 2026-12-18 23:09 | `9032daa` | `9ad2074f…` (PRIMARY) | 22 | 63 | 4 | 65 | 21 |

### B2. Mechanics: status label and first mirrored revision

| Mechanic | Status as labeled in the Bible | First mirrored revision carrying it |
|---|---|---|
| Original HP: race HP value + Vigor tens digit | Established 2026-10-16 (numbers Draft) | Combat 46 (superseded) |
| Revised HP: race HP (2 or 3) × Vigor ÷ 10 | Decision log 2026-12-07; section "Defense, Guard and HP (Draft)" | Combat 47 |
| Guard = 6 + shield + training | Established 2026-10-16 (numbers Draft) | Combat 46 |
| End of encounter (Guard and resets) | Established 2026-10-16; ten-minute rule Draft 2026-12-18 | Core 2; ten minutes from Core 22 |
| Injuries / Injury table | Established 2026-10-16 / 2026-10-17 (numbers Draft). **The engine comment says PROPOSED 2026-10-17** | Combat 46 |
| Bleeding condition | Established 2026-10-16 (crit conditions); ends when bound or at a Brief Rest | Combat 46 / Clarity |
| The Ebb | Established 2026-10-16 (numbers Draft) | Combat 46 |
| Brief Rest, Short Rest, rough night | Brief Rest Established 2026-10-16; rest eligibility Established 2026-12-07 | Core 2; eligibility from Core 8 |
| Worn to the Bone | Decision log 2026-12-07; clarified 2026-12-15 | Core 8 |
| Rejoining | Established 2026-12-08 (run as "unconfirmed" before the creator confirmed it) | Combat 58 |
| Expedition travel | Established 2026-12-08; numbers Draft | Core 14 (approved and queued before that) |
| Environmental exposure | Draft 2026-12-12; principles Established 2026-12-09 | Core 14 (queued before that) |
| Burden | Draft 2026-12-15 | Core 14 |
| Gate A rulings G1/G2 | Established 2026-12-16 | Queued, then in the current Decision log (DL 21) |
| U1 casualty evacuation | **Draft 2026-12-18** | Combat 62; clarified at 63 |

### B3. Simulation campaigns

| # | Campaign (who, when) | Engine / source | Rule source at test time | Status of the mechanics at test time |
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

---

## C. Cross-Environment Reconciliation Notes

### C1. Confirmed differences

| # | Finding | Evidence |
|---|---|---|
| X1 | The Project engine file is the 1ce0db17 base. c3e39f92 isn't stored anywhere as a file | ENG-01 lacks `MOM_SHOVE_TRIGGER`, `SHOVE_AI` and `MED_POLICY`, which the ENG-04 patch adds |
| X2 | Two patches against one base; the shove-only patch is superseded | handoff_gpt_travel_v0_2b says the c3e39f92 patch "replaces" it |
| X3 | The October engine is gone from the Project | ENG-01 was updated in place 2026-12-08; the README still says "Engine version: 2026-10-20" |
| X4 | Engine and Bible disagree on the Injury table's status | The engine comment says PROPOSED 2026-10-17; the Bible says Established 2026-10-17 (numbers Draft) |
| X5 | Travel, exposure and Gate A runs were pinned to queue versions, not Bible revisions | Validation packet §0; Bible gained the text at Core 14 / Combat 58 (2026-12-16) |
| X6 | A stray engine `6868c00c…` existed in Astra's environment | Gate A manifest: "neither; don't use it" |
| X7 | The live queue has changed since the Gate A pin | Pin `4031852d…` = the archived file; `claude/bible_batch_queue.md` last edited 2026-12-18 |
| X8 | One Project handoff is out of date | `handoff_gpt_u1_casualty_evacuation_2026-12-18.md` says U1 isn't in the Bible (it is, at Combat 62/63) |
| X9 | U1 identifiers disagree between Claude's review and the brief | 0fdce4b8 / da8782d1 vs fb4dcf9f / 9a93a420; 7c284a20 labeled "engine" vs "driver" |
| X10 | A stray GitHub branch exists | `claude/wonderful-hopper-nzwv24` (test.txt added and removed), unrelated to sims |

### C2. Suspected (not verified)

- ENG-01 and ENG-02 are byte-identical. Every excerpt compared matches.
- The October scripts would reproduce their recorded findings with `HP_MODE="add"`, `MOM_MODE="legacy"` and `MOM_LEGACY_DOCTRINES=True`. The other engine changes since 2026-10-20 may still shift results.
- 0fdce4b8 (implementation archive) and 9a93a420 (controlled integration archive) are two different artifacts at different stages, not a conflict. Only GPT or Astra can settle this.

### C3. Likely overlap and gaps

| Asset | Claude | Astra | GPT | GitHub | PC |
|---|---|---|---|---|---|
| 1ce0db17 base + c3e39f92 patch | Yes (files) | Patched engine (per runs) | Likely | No | Unknown |
| October scripts and Showdown suite | Yes | Unlikely | Unlikely | No | Yes (about 70 scripts) |
| 2026-10-20 and older engines | No | No | No | No | Yes (reported) |
| shove_test, roundtrip WttB, MED_POLICY rerun | Yes | **Possibly missing** | Rerun harness only | No | Unknown |
| Archived Gate A queue (4031852d) | Yes | Flagged missing at Gate A (T1) | — | No | No |
| Phase 4 harness, travel source 5ec6b499, overlay outputs, Gate A harness, U1 driver and archives | **No** | Yes | Yes | No | No |
| Bible mirror | Live doc | — | — | Yes (verified) | — |

Assets Astra may lack, judging from earlier gaps: the three December Claude scripts, the archived Gate A queue, the Gate A erratum file, and the October and Showdown scripts.

---

## D. Repository Preparation Recommendations

Recommendations only. Nothing has been created.

**Directory structure:**

```
asloria-sims/
  README.md                       # authority statement: the Bible is the rules authority; sims produce Proposed findings
  engines/
    calibration/                  # one folder per engine version, named by full SHA-256
      1ce0db17…/engine.py
      c3e39f92…/engine.py         # materialized from base + patch, then hash-checked
      legacy-2026-10-20/          # from the PC archive, if recovered
    showdown/
  patches/                        # kept as lineage evidence, not applied at runtime
  drivers/                        # U1 positional driver and binding module, under candidates/ until accepted
  harnesses/                      # Phase 4, travel (5ec6b499), Gate A, cold/heat fixtures
  experiments/<campaign-id>/      # config, seed manifest, rule pins, script, results
  fixtures/                       # deterministic regression fixtures with expected values
  evidence/                       # reports and outputs, read-only
  manifests/
    releases/                     # versioned release manifests (tested candidate vs deployed)
    rules_pins.json               # campaign → Bible revision / n8n revision / queue version
  archive/legacy/                 # October and Showdown scripts as-is, flagged non-reproducible until verified
```

**Baseline candidates, in order:**
1. **c3e39f92** as the maintained campaign engine. Materialize it from ENG-01 + ENG-04, check the hash against the brief's full value, and run the default-regression check against 1ce0db17.
2. **1ce0db17** as its parent, kept for regression.
3. **U1** under `drivers/candidates/`, flagged *Draft, tested candidate, not deployed*. It goes in only once the identifier mismatch (X9) is resolved.

**Provenance requirements for every engine, driver or harness:**
- Full SHA-256.
- Parent SHA, plus the patch or diff that produced it.
- Rule pins: Bible tab revisions, the n8n revision ID and source sha256, and any queue version with its hash.
- Status labels as they stood at test time, never back-filled.
- Seeds and arm settings (`MED_POLICY`, rejoin, Momentum switches).
- Whether the item is a tested candidate or deployed.

**Rules for experimental isolation:**
- New rules go behind switches that are off by default and reproduce history.
- Never overwrite an engine file; add a new SHA folder instead.
- Excluded or Open states fail closed (U1 review §3).

**Archive strategy:**
- Store bytes as uploaded, hashed at intake.
- Import legacy material as-is, labeled with where it came from.
- Treat Project text copies as possibly normalized: hash-check them against a PC or GPT copy before they count as originals.

**Risks of importing older or incomplete code:**
- October scripts silently produce different numbers on today's engine defaults.
- Applying both patches, or hand-merging them.
- The 6868c00c copy.
- Shortcuts that aren't rules, carried in as rules: bandage refill, 1 HP stabilization, flat rough nights, and the other superseded assumptions in the validation packet §16.
- Runs pinned to queue text, read later as if they were tested against the Bible.
- Draft read as optional. The Bible's Status labels line doesn't yet record that Draft is authoritative for testing.
- Missing harnesses, which make some reports unreproducible.
- The Injury-table status mismatch (X4).

---

## E. Access and Uncertainty Report

**Directly verified (bytes):** the GitHub bridge at `9032daa`. All 12 tab files match the manifest's sha256 and byte counts. I also hashed the manifest, the sync prompt and the README, and inspected the stray branch.

**Directly verified (listing):** n8n has 61 workflows and 33 data tables, and none is sim-related. Its `Asloria_Revisions` registry holds 8 Bible revisions with full source SHA-256, which B1 uses.

**Read but not hashable:** 27 Project files, opened wholly or partly. They include the engine, both patches, three December scripts, the README and the reports that carry pins. The 37 other Project files exist and were not opened. I invented no hashes. Every Project file hash in the inventory is null, with any value reported elsewhere noted as reported.

**Reported only:**
- Engines: 1ce0db17, c3e39f92, 7d22bcb0 and 6868c00c.
- Harnesses and sources: travel source 5ec6b499, the Phase 4 harness, the Gate A harness and report, the overlay outputs and the cold fixture.
- U1 items: 7c284a20, da8782d1, 0fdce4b8, fb4dcf9f and 9a93a420.
- Gate A pins: the four full hashes in the Gate A manifest. These are reported values. The live versions of those Project docs may have been edited since.

**Inaccessible:**
- The creator's PC (`C:\Users\hunte\OneDrive\Documents\TTRPG`), including `Asloria Sims\`. The bridge reported the computer offline on both attempts.
- The 2026-10-20 engine.

**Assumptions:**
- File roles and dates come from filenames, docstrings and Project timestamps.
- October script dependencies come from the README and two scripts that were read.
- The first mirrored revision of each mechanic comes from text searches across the six GitHub snapshots.

**U1 accepted baseline:** recorded as a **candidate artifact, not a deployed engine**. Byte-level verification: **none possible from Claude's environment** for any of the four identifiers in the brief. Only the c3e39f92 prefix agrees with the Project lineage.
