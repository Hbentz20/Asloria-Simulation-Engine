#!/bin/sh
set -eu
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -R candidates/u1/controlled "$tmp/"
cd "$tmp/controlled"
sha256sum -c INPUTS.sha256
sha256sum -c ENGINE.sha256
sha256sum -c OUTPUTS.sha256
python3 -I -S -B -c 'import inspect,sys; sys.path.insert(0,"sims"); import calibration_engine as e; assert inspect.signature(e.fight_pos).parameters["events"].default is None'
python3 -I -S -B verify.py
sha256sum -c OUTPUTS.sha256
