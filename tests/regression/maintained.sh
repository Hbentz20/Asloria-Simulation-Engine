#!/bin/sh
# All output from archived tools goes into a disposable tree.
set -eu
sha256sum --quiet -c manifests/u1-final.sha256
p=candidates/u1/host_v2
(cd "$p" && sha256sum --quiet -c candidate.sha256)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -R candidates sims tests fixtures "$tmp/"
(
    cd "$tmp"
    touch .disposable-u1
    mkdir -p "$p/results"
    python3 -I -S -B "$p/check_reach.py"
    python3 -I -S -B "$p/focused.py"
    sh "$p/replay.sh"
    grep 'Controlled integration checks passed' "$p/results/original.log"
    python3 -I -S -B tests/deterministic/maintained.py
    sha256sum --quiet -c "$p/base.sha256"
    (cd "$p/results" && sha256sum *.json)
)
sha256sum --quiet -c manifests/u1-final.sha256
