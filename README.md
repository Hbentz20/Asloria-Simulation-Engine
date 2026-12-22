# Asloria Simulation Engine

Historical simulation code, deterministic checks and development evidence for Asloria. The Design Bible governs rules and statuses.

No result here changes a rule. A finding stays Proposed until the creator approves a change in the Design Bible.

## Current scope

- The December 8 G1–G3 campaign is the historical control. See [campaign inputs](docs/Stage2A-Review-Evidence/travel/Campaign.md) and [archived results](docs/Stage2A-Review-Evidence/travel/Outcomes.csv). Running replay.py launches stochastic work.
- U1 is Draft, isolated under candidates/u1, disabled by default and undeployed. The host and owner of qualifying Brief Rest completion remain unresolved. See [U1 boundaries](docs/Stage2A-Review-Evidence/review/U1.md).
- Gate A remains **not certified**. Of 694 records, 691 passed, zero failed and three were blocked. Later rulings do not certify a rerun.
- See the [preservation register](docs/Stage2A-Review-Evidence/Preservation-addendum.csv) for historical study statuses. The PC archive remains unverified.

## Offline verification

Use CPython 3.12.16 with assertions enabled, GNU patch and sha256sum. From the repository root run the following.

```sh
sha256sum -c manifests/hashes.sha256
python3 -I -S -B tests/deterministic/control.py
sh tests/regression/u1.sh
```

[Reproducibility](docs/Reproducibility.md) covers the optional Linux offline wrapper and original archive checks. The Stage 2A file list describes that earlier ZIP. Its original README survives as docs/README-Stage2A.md. The current checksum list covers the prepared tree except itself.

## Publication decision

The creator chose one public simulation repository, including U1, technical evidence, inventories and ordinary development metadata. This decision supersedes the earlier private import plan and confidentiality hold recorded in the historical review documents. No deployment is authorized.
