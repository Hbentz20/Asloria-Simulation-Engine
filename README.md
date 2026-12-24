# Asloria Simulation Engine

Historical simulation code, deterministic checks and development evidence for Asloria. The Design Bible governs rules and statuses.

No result here changes a rule. A finding stays Proposed until the creator approves a change in the Design Bible.

## Current scope

- The December 8 G1–G3 campaign is the historical control. See [campaign inputs](docs/Stage2A-Review-Evidence/travel/Campaign.md) and [archived results](docs/Stage2A-Review-Evidence/travel/Outcomes.csv). Running replay.py launches stochastic work.
- U1 Casualty Evacuation is **Draft and disabled by default**. The simulation branch integrates it through `sims.positional.fight_pos`. To opt in, pass a `sims.casualty.Host` as `u1=host`. The host tracks eligibility and interruptions, records qualifying Brief Rests and delivers completion notices to the live session. The cleared components remain under `candidates/u1`. See [integration and limits](docs/u1/Integration.md).
- This branch awaits the creator’s merge decision. U1 remains undeployed and no rule status has changed.
- Gate A remains **not certified**. Of 694 records, 691 passed, zero failed and three were blocked. Later rulings do not certify a rerun.
- See the [preservation register](docs/Stage2A-Review-Evidence/Preservation-addendum.csv) for historical study statuses. The PC archive remains unverified.

## Offline verification

Run from the repository root with CPython 3.12.16, assertions enabled, a POSIX shell, GNU patch, sha256sum and diff. A successful run produces no differences.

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

The maintained script runs `python3 -I -S -B tests/deterministic/control.py` and `sh tests/regression/u1.sh` in a disposable tree. It also verifies the frozen cases, disabled comparisons and maintained host. The two focused scripts check condition commands and the C1/C2 repairs.

[The current manifest](manifests/u1-final.sha256) covers every tracked file except itself. Earlier manifests and [archive instructions](docs/Reproducibility.md) belong to their recorded revisions. The [Stage 2A README](docs/README-Stage2A.md) remains available for historical review.

## Publication decision

The creator chose one public simulation repository, including U1, technical evidence, inventories and ordinary development metadata. This decision supersedes the earlier private import plan and confidentiality hold recorded in the historical review documents. No deployment is authorized.
