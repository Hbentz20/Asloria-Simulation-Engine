"""Replay the complete validation and regenerate its report and handoff."""
import argparse
from pathlib import Path
from subprocess import run
import sys

parser = argparse.ArgumentParser()
parser.add_argument("--jobs", type=int, default=4)
args = parser.parse_args()
root = Path(__file__).resolve().parent
run([sys.executable, "sims/travel_campaign.py", "--jobs", str(args.jobs)], cwd=root, check=True)
run([sys.executable, "render_campaign.py"], cwd=root, check=True)
