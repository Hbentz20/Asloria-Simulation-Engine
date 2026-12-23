#!/bin/sh
# Invoke from the project root. All engine runs are deterministic.
set -eu
p=candidates/u1/host_v2
sha256sum --quiet -c "$p/base.sha256"
(cd "$p" && sha256sum --quiet -c candidate.sha256)
python3 -I -S -B tests/deterministic/control.py > "$p/results/control.log"
sh tests/regression/u1.sh > "$p/results/original.log"
python3 -I -S -B "$p/verify.py" > "$p/results/replay.log"
cat "$p/results/control.log"
tail -n 2 "$p/results/replay.log"
sha256sum --quiet -c "$p/base.sha256"
