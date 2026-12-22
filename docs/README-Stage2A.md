# Asloria Simulation Engine · Stage 2A
22 December 2026 · Local review candidate

Start with docs/Reproducibility.md. Verify manifests/hashes.sha256 before running code. The control models the archived December 8 G1–G3 study. The Design Bible remains authoritative for rules. No deployment, remote repository or PC recovery is implied.

- sims/ and the original replay and rendering scripts preserve the historical import layout. Running replay.py or travel_campaign.py directly launches stochastic work outside this review.
- fixtures/ contains comparison evidence. tests/ is the safe deterministic entry point.
- candidates/u1/controlled/ is isolated Draft code. Leave events unset. No host integration is authorized.
- manifests/ contains original package member maps, pins, migration register and file checksums.
- experiments/ indexes external history. docs/ covers lineage, gaps and a future private import.
