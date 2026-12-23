# U1 Maintained-Engine Final Repair & Acceptance Report

**PASS · 23 December 2026 · Draft · disabled by default**

C1 and C2 passed all 71 focused checks. The complete maintained acceptance output matched the reviewed commit byte for byte, including all ten generated result digests. Zero final checks failed or were blocked. The branch is ready for Claude’s canonical review. This is a technical result only.

| Review item | Reference |
|---|---|
| Repository branch | [integration/u1-casualty-evacuation-v1](https://github.com/Hbentz20/Asloria-Simulation-Engine/tree/integration/u1-casualty-evacuation-v1) |
| Reviewed parent | [5ecc9c4d062f5c9fb9febf528afbb4587a17d228](https://github.com/Hbentz20/Asloria-Simulation-Engine/commit/5ecc9c4d062f5c9fb9febf528afbb4587a17d228) |
| Repair, tests and evidence | [a97aba66f07e4677af6fb23c5fd716fd1e5e8a1d](https://github.com/Hbentz20/Asloria-Simulation-Engine/commit/a97aba66f07e4677af6fb23c5fd716fd1e5e8a1d) |
| Tested Git tree | `010fdd8d3d64f8784c619de7f6da96c3f961c9b6` |
| Rules checked | [Combat rev 67](https://github.com/Hbentz20/Asloria-Design-Bible-Bridge/blob/56d135b4c7215c9453f2fbf57ff30521245cf682/tabs/07-combat.md), Injuries, Moving casualties and The Ebb |
| Scope | C1 and C2 from the creator's transmission of Claude’s conditional review |

[Source diff](https://github.com/Hbentz20/Asloria-Simulation-Engine/compare/5ecc9c4d062f5c9fb9febf528afbb4587a17d228...a97aba66f07e4677af6fb23c5fd716fd1e5e8a1d) · [Focused results](repair-results.txt) · [Unchanged acceptance output](acceptance.txt) · [Updated integration manifest](repair.sha256)

The follow-up commit adds only this report. Run `git rev-parse HEAD` on the reviewed branch checkout to identify that documentation commit.

## C1 — Threshold-hit Injuries

The integration now verifies the native HP hit counters for the patient, both bearers and medic. Each newly recorded threshold hit requires one new Injury on the victim’s live sheet. A patient also needs a matching persistent member record. The host logs the attacker, target, source, round, hit index, threshold, damage, excess, dice, location and severity. Guard absorption and sub-threshold damage create no such event.

Scripted patient strikes keep their original inline dice. The adapter checks the Injury already applied by the cleared strike. A foe may identify another party target explicitly. For example, `("hit", "R", 18, 9, "", "", 3, 65)` supplies a resolved attack total of 18, 9 damage, no Ward and the two Injury dice. Existing implicit targets still work. The shared Injury table and engine sheet functions apply the effects immediately.

Native attacks use the existing driver's attack function. During native slots only, the integration temporarily wraps that module function to check each hit before a follow-up. It restores the original on turn end and on every exit, including exceptions. Continue to use the established isolated, single-threaded simulation process. Native Injury pairs are supplied in hit order through `rolls[(1, "injury")] = (3, 65)` for round one. A native attack against a holder can use `actions[(1, "F")] = [("native_target", "R")]`. The caller declares a target and the driver must actually attack that holder. A mismatch aborts under X03. No targeting policy was added.

A missing or inconsistent Injury record raises `UNRESOLVED_THRESHOLD` for the victim. Missing, invalid or unused input aborts the call. The host restores state and dice, including resources spent by earlier commands in that call. Unresolved repeat-location progression and a second Dying character remain outside the cleared single-patient scope. The adapter rejects them rather than assigning an outcome.

| Fixed case | Observed |
|---|---|
| 9 HP damage against threshold 9 for P, R, B and M, scripted and native | Each fell from 10 to 1 HP. Dice 3 and 65 gave one Light torso Injury. Guard maximum fell from 6 to 5 immediately and remained 5 after overnight processing. |
| 12 HP damage from 10 HP, scripted and native | Threshold excess 3 made a 51 severity roll total 66. Serious weapon-arm Injury reduced attack by 2 and prevented Parry. Overkill 2 remained separate. One due Ebb check stabilized the patient and the Injury persisted overnight. |
| Serious leg and Maiming torso | The injured solo hauler could move 10 feet and was denied 15. Maiming torso Injuries converted to Lingering wounds overnight for patient and bearer. |
| Missing proof | Omitted dice for all eight actor and attack combinations, truncated dice and simulated lost sheet writes were rejected with state restored. |

## C2 — Resolved displacement on the foe’s turn

Supply a resolved signed displacement in the foe’s actual slot, for example `actions[(1, "F")] = [("push", "R", 10)]`. The driver retains initiative. The host immediately calls the cleared D3/D3a push operation on the named holder. Position, reach and holder state change before the next command. Load and Speed derive from that updated state. The event consumes no voluntary movement. Shove saves, costs and Driving Strike resolution remain upstream. The interface receives their resolved effect only.

| Driver order | Observed |
|---|---|
| Foe → medic → hauler | Hauler and patient moved 10 feet together. A stationary medic could not bind. A rejected attempt rolled back the complete call. In separate successful runs a stationary medic kept the bandage and a medic approaching 5 feet could bind. |
| Foe → first bearer → second bearer | The second released immediately. The first moved solo under Severe load, 20 feet for Rin or 15 for Bo. An ineligible survivor released. |
| Foe → supporter | Support continued at the reach limit, including 10-foot reach. Outside reach the companion stayed put. Returning and spending Interact restored Support. |
| Invalid pushes | Wrong actor, nonholder, missing target, invalid distance and contested movement were refused. Tests checked movement, actions, gear, bandage, logs and fixed dice after rollback. |

## Acceptance

| Suite | Passed |
|---|---:|
| New C1 | 45/45 |
| New C2 | 26/26 |
| Existing maintained driver, Support and rollback | 23/23, 96/96, 25/25 |
| Host, focused and reach | 127/127, 76/76, 18/18 |
| Native I5 boundaries and controlled safety | 9/9, 15/15 |
| Frozen cases, branches and checkpoints | 55/55, 120/120, 269/269 |
| Adapter scenarios, paths and checkpoints | 7/7, 27/27, 156/156 |
| Historical controls | 10/10 |
| Regression records before loading U1 and after integration | 30/30, 30/30 |
| Disabled equivalence | 8/8 |

These suites overlap. The seven bounded X01–X07 cases were not counted as successful rule resolutions. During test development, three setup or assertion errors were corrected. The attack check needed the fighter’s starting modifier, the target-mismatch setup needed distinct Guard values, and the event ordering assertion needed to exclude session startup events. No frozen expectations changed.

## Changed files and hashes

| Path | Change |
|---|---|
| `sims/casualty.py` | Only runtime edit, covering both repairs |
| `tests/deterministic/u1_repairs.py` | Added fixed inputs and assertions |
| `docs/u1/repair-results.txt` | Added complete per-check output |
| `docs/u1/repair.sha256` | Added current integration pins, including the unchanged v1 manifest |
| `docs/u1/Final-Repair.md` | Added this report |

| SHA-256 subject | Digest |
|---|---|
| Updated integration manifest | `a03fc45ba62c429d971d93b0bfb506c8671580b439a6e3eb0a6388a6ec6d6c34` |
| Reviewed casualty.py | `8f1bb5240a74c929aea379c01480d44188dec06f76918649e4e26784139e1273` |
| Repaired casualty.py | `c5ea7a6c62babe50edb75bb86310671a06da310420cebf64a5b60fe8a6e23cf3` |
| Focused test | `e604a708ece2dfa897b2af4bb5d65ebad19877e3d7cd2d142c5a825163cab22c` |
| Focused output | `6207b7e3a1192ed23a86290edb22588f938d0e6bc5c6534aa2d09d99afb34931` |
| Maintained output before and after | `5fb9aca1df47171ef12fd57bf91d9c292d6cbf8cf759052321b2b50c22fd5f88` |
| Historical v1 manifest, unchanged | `32aee606e895872b662429777bbf56cf7e1872a6f9852e6ee5862a2c139482b7` |
| Cleared eight-file candidate manifest, unchanged | `6ffc89ed9c7454a46fbc8206ddc2f822ce2ff1b9488b4a172bee35e2d795eed2` |

## Reproduction and rollback

Run from the repository root in a clean branch checkout with CPython 3.12.16, GNU patch, sha256sum and a POSIX shell. The maintained script runs the original historical and U1 checks in a disposable tree.

```sh
set -eu
git switch integration/u1-casualty-evacuation-v1
git rev-parse HEAD
sha256sum --quiet -c manifests/hashes.sha256
sha256sum --quiet -c docs/u1/repair.sha256
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 -I -S -B tests/deterministic/u1_repairs.py > "$tmp/focused"
diff -u docs/u1/repair-results.txt "$tmp/focused"
sh tests/regression/maintained.sh > "$tmp/maintained"
diff -u docs/u1/acceptance.txt "$tmp/maintained"
git diff --name-status 5ecc9c4d062f5c9fb9febf528afbb4587a17d228 HEAD
git diff 5ecc9c4d062f5c9fb9febf528afbb4587a17d228 HEAD -- sims/casualty.py
```

For a local rollback, use a clean checkout and `git switch --detach 5ecc9c4d062f5c9fb9febf528afbb4587a17d228`. To reverse the branch while preserving history, verify the tip is the report-only child of the repair commit, then revert that report commit followed by `a97aba66f07e4677af6fb23c5fd716fd1e5e8a1d`. No workflow migration is involved.

## Deferred merge documentation

After separate clearance and merge approval, update README’s Current scope to identify the opt-in positional entry point and the maintained host as owner of Brief Rest completion. Keep Draft, disabled by default, the single-patient scope and deployment restrictions explicit. Add both reproduction commands and the current manifest check under Offline verification. Update its checksum coverage sentence to distinguish the historical tree from the integration.

Keep the historical manifests at their original revisions. The old `manifests/u1-v1.sha256` still names the reviewed casualty.py digest and will flag exactly that file against the repaired tree. Use the new integration manifest above. At merge, pin the final approved tree separately, including the then-current README and review documents. Do not rewrite the reviewed evidence.

No merge, deployment, publication, Bible or n8n change, paid preview or stochastic experiment occurred.
