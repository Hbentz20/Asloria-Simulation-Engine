# Stage 2A reproducibility report
22 December 2026 · PASS within deterministic scope · Review only

The local candidate preserves the archived comparison control. No campaign arm was executed. Reproducing historical distributions would require separate authorization for 600 paired seeds per arm across 14 arms. No paid preview, Council, GitHub, workflow, rules or deployment operation occurred.

## Environment and commands
Linux x86-64, CPython 3.12.16, assertions on, standard library only. GNU patch 2.8 and sha256sum support controlled verification. The shell harness needs sh, cp, mktemp and rm. The optional Linux isolation wrapper uses the host libseccomp.so.2 to deny new sockets, connects, send operations and io_uring setup across children. No network service is needed. In an already disconnected environment the wrapper prefix can be omitted. No pip install.

From the extracted repository root run the following. The last command is optional and needs the three original ZIPs named below in one directory. Set ARCHIVES to its absolute path. The first three commands need only the candidate.

```sh
set -eu
sha256sum -c manifests/hashes.sha256
python3 -I -S -B tests/offline.py python3 -I -S -B tests/deterministic/control.py
python3 -I -S -B tests/offline.py sh tests/regression/u1.sh
python3 -I -S -B tests/offline.py python3 -I -S -B tests/regression/archives.py "$ARCHIVES"
```

## Measured inputs
- Asloria-Expedition-Travel-Campaign-Replay.zip  00d6aa41e2cf0973e764fc5aee543dec3f36b7141824ac67b14130e7b856b98f
- Asloria_U1_Controlled_Integration_2026-12-18.zip  9a93a4209e3b462ddb428087b6fc1deb725629443dcb53cc5e23e780f11d8260
- Asloria_U1_Native_Driver_Replay_2026-12-18.zip  0fdce4b8500992b052096c2a21da05f3472c82344e1ea7a3da5887f50d996ba6

Engine c3e39f926892cdc163df0c0153848e76a10a0fa648c6128c890ebb50d5018ec6

Positional driver 7c284a202e14e037870fca1ad70f39974cfac490f9f990d2ec11e2dd15c79051

Nine-module ENGINE.sha256 fb4dcf9f61c1d6b20b2cbf98bd2a6d31842c289daae280962818aa63404ceae7

Raw campaign-results.json 647dc53d020f0795d2b3ac243d0bbaa36fbe526966b8eb6edba141f0dbbd80f4

See manifests/sources.json for every member, settings, input catalog and evidence digest. Originals remain in saved files. The additional standalone native ZIP cross-checks the embedded input. Only one nested copy ships.

## Expected and observed
| Check | Expected | Observed |
|---|---|---|
| Stage 1A reconciliation | 61 Python identities and 25 suites | All matched. Code catalog filename exception recorded |
| ZIP member comparisons | Campaign 18, controlled 26, native 55 | All 99 matched by member path and digest, CRC clean |
| Import origin and pins | Seven historical modules, original engine and roster | All resolved under sims. No U1 imports |
| HP probes | Mult 49×2, 59×3, 55×2 and legacy 49, 55 | 9, 17, 11 and 9, 10. Roster 11/12/11/10 |
| Settings and keyed draws | Pinned flags, targets, roster bonuses, seeds, independent camp and encounter keys | Matched. No global RNG change in stream probe |
| Deterministic travel | Original validation assertions and ten campaign check labels | Passed and matched in order, including recovery and carriers |
| Archived counts only | Field 212/348/40, sanctuary 230/338/32 completed/collapsed/wiped | Prior, replay and source constants agree. All 14 archived arm histograms reconcile to 600 records each |
| Render archived data | Two JSON files, report and handoff | Four byte-identical outputs in scratch |
| U1 isolation | events defaults to None, exact reconstruction | Confirmed, zero patch fuzz or offset, nine pinned modules |
| U1 reference and adapter | 55 fixtures, 120 branches, 269 events, seven scenarios, 27 paths, 156 checkpoints | All passed |
| Native and controls | 9 boundaries, 30 regressions, 8 disabled comparisons, 15 focused records | All passed, six output hashes identical. Focused count includes reused evidence and unsupported-case refusals |

## Deviations and limits
The reduced nested reference lacks ledger.html. The outer controlled package, native replay and all staged sources match their indexed bytes. The historical code catalog filename differs from the requested title. The attached project engine hashes to 6868c00cd5aad36da79f08ad8a30ec9b6acb284904ef794c1eb7249f360decac and remains a legacy reference. The PC folder, real host and Brief Rest producer are unknown. Stage 1B is reconciled at the inventory level only. See migration-status.md. No new event wiring was added.

Original ZIP members were selected by exact path after archive and member verification. The raw results stay external. New tests, manifests and notes are review aids. Source and evidence checks ran in disposable copies, with socket creation denied for the test processes. No claims extend to live behavior or newly simulated distributions.
