"""Fixed inputs for the public entry point. Run via tests/regression/maintained.sh."""
import json
import random
import sys
import zipfile
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from sims import positional as pos

E = pos.engine
initial = random.getstate()
controlled = root / "candidates/u1/controlled"
out = controlled.parent / "host_v2/results"
assert sha256((out.parent / "candidate.sha256").read_bytes()).hexdigest() == (
    "6ffc89ed9c7454a46fbc8206ddc2f822ce2ff1b9488b4a172bee35e2d795eed2")
if not (root / ".disposable-u1").is_file():
    raise SystemExit("Use sh tests/regression/maintained.sh")
with zipfile.ZipFile(controlled / "accepted.zip") as archive:
    archive.extractall(root)
summary = json.loads((out / "candidate.json").read_bytes())
assert summary["boundaries"] == 9 and summary["patient_ends"] == [1, 1, 1]
assert summary["ebb"] == [1, 0, 1] and summary["resets"] == 0
for field, total in (("reference_fixtures", 55), ("reference_branches", 120), ("reference_events", 269),
                     ("scenarios", 7), ("paths", 27), ("checkpoints", 156)):
    assert summary["baseline"][field] == {"PASS": total, "FAIL": 0, "BLOCKED": 0}
    print("PASS", field, total)
for filename, total in (("host_checks", 127), ("focused", 76), ("reach", 18)):
    rows = json.loads((out / (filename + ".json")).read_bytes())
    assert len(rows) == total and all(row["status"] == "PASS" for row in rows)
native = root / "native"
sys.path.insert(0, str(native / "frozen"))
sys.path.insert(0, str(controlled / "sims"))
import travel_campaign
import regress

assert regress.E is E and E._POSITION_EVENTS.get() is None
baseline = json.loads((controlled / "evidence/post_controls.json").read_bytes())
assert regress.run(False) == baseline and len(baseline) == 30
assert not {"evacuation", "u1_events", "test_host", "sims.casualty"} & sys.modules.keys()
print("PASS disabled driver 30/30 without loading U1")

from sims import casualty as u1
sys.path.insert(0, str(native))
import accept
import check
from fixtures import fixture, snapshot

assert accept.E is E is u1.u.E
# Feed all 8 original disabled controls through the maintained entry point.
class Disabled:
    def __getattr__(self, key):
        return getattr(E, key)

    def __setattr__(self, key, value):
        setattr(E, key, value)

    def fight_pos(self, a, b, maxr, **kwargs):
        assert kwargs in ({}, {"events": None})
        return pos.fight_pos(a, b, maxr, **({"u1": None} if kwargs else {}))


disabled = json.loads((controlled / "evidence/disabled.json").read_bytes())
for row in disabled:
    got = check.legacy(Disabled(), row["order"], row["distance"], row["keyword"] == "events=None")
    assert json.loads(json.dumps(got)) == row["expected"] == row["actual"]
assert len(disabled) == 8
print("PASS maintained entry 8/8 omitted or explicit None")

count = {}
def passed(group, label, ok):
    assert ok, (group, label)
    count.setdefault(group, []).append(label)


def start(mode="None", patient="Walk", **options):
    x = fixture(mode, patient, **options)
    return u1.Host(x, "fixed").session


def run(x, cmds=None, *, order="RBMPF", end=None, rolls=None, rounds=1, native=(), extra=(), choices=()):
    actions = {(n, k): [] for n in range(1, rounds+1) for k in order if k not in native}
    for k, commands in (cmds or {}).items():
        actions[(1, k) if isinstance(k, str) else k] = commands
    tape = accept.FixedDice([(20, 20-4*order.index(k)) for k in "RBMPF"]*rounds + list(extra), choices)
    with accept.script(E, tape):
        return pos.fight_pos([x.f[k] for k in "RBMP"], [x.f["F"]], rounds, u1=x.host,
                             actions=actions, rolls=rolls, end_after=end)[1]


def denied(label, x, fn, reason):
    refs = (x, x.p, x.member, x.turns["R"], x.gear["R"], x.f["M"])
    def state():
        return deepcopy((snapshot(x), x.host.log, x.host.state, x.host.played, x.host.used,
                         x.host.minutes, x.host.records, x.host.resting, x.host.quiet, x.patient_turn_ended, x._positional_reach,
                         x.standing_at_start, E.CUR_RND, E.MOVE, E.PRONE_ATK))
    before = state()
    try:
        fn()
    except (u1.Unsupported, ValueError, RuntimeError) as err:
        assert reason in str(err), (label, err)
    else:
        raise AssertionError(label)
    now = (x.host.session, x.f["P"], x.member, x.turns["R"], x.gear["R"], x.f["M"])
    passed("atomic", label, state() == before and all(a is b for a, b in zip(refs, now))
           and E._POSITION_EVENTS.get() is None)


def brief(h):
    h.start_rest(h.group)
    for _ in range(9):
        assert h.minute() is None
    return h.minute()


def sleep(h, hours, grave=()):
    return h.overnight(u1.Camp(sleep_hours=hours), grave_dice=grave,
                       morning={k: (35, 45) for k in h.group})


x = start("Solo", "Fall")
x.f["R"].bleed = 2
x.f["R"].fleet = 1
x.f["R"].stag = True
stats = run(x, order="BPRMF", rolls={(1, "end"): (3,), (2, "end"): (6, 4)}, rounds=2)
log = x.host.log
passed("driver", "resolved order twice", [v["order"] for v in log if v["event"] == "initiative"] == [list("BPRMF")]*2)
passed("driver", "two skipped slots", [(v["round"], v["route"]) for v in log if v["event"] == "turn_end"
       and v["actor"] == "P"] == [(1, "skipped"), (2, "skipped")] and x.rolls == 2 and x.ebb == "stable")
passed("driver", "end effects", (x.f["R"].hp, x.f["R"].stag, x.f["R"].fleet, stats["bleed_hp"]) == (6, False, 0, 4))
x = start("Solo", "Fall")
run(x, end=(1, "R"), rolls={(1, "end"): (3,)})
passed("driver", "residual patient slot", x.rolls == 1 and x.host.dying and x.host.state == "clear")
x.host.outside_round("PMRB", {}, (6, 2))
passed("driver", "outside round", x.rolls == 2 and not x.host.in_rounds and x.member.wake_delay == 2)

for reach in (5, 10, 15, 20):
    for offset in (-reach, 0, reach):
        for push in (-25, -15, -10, -5, 5, 10, 15, 25):
            x = start("Help")
            r = x.f["R"]
            r.pos, r.reach = offset, reach
            run(x, {"R": [("push", push)]})
            keep = abs(offset+push) <= reach
            passed("support", [reach, offset, push], (r.pos, x.p.pos, x.support, x.turns["R"].reach,
                   x.turns["R"].spent, x.turns["P"].spent) == (offset+push, 0, keep, keep, 0, 0))
x = start()
run(x, {"R": [("help",), ("move", 5), ("push", 10), ("move", 5, "approach")]})
passed("driver", "no free restart", not x.support and x.turns["R"].reach and x.turns["R"].spent == 10)
run(x, {"R": [("help",)]})
passed("driver", "new Interact", x.support and x.turns["R"].minor == 0)
x = start("Solo", R_burden=13, R_pack=True)
run(x, {"R": [("push", -10), ("drop",), ("move", 5), ("sprint",)]})
passed("driver", "drag to carry and sprint", (x.mode(), x.load("R"), x.speed("R"), x.left("R"),
       x.p.pos, x.f["R"].pos) == ("carry", 2, 20, 35, -5, -5))
for order in ("RBMPF", "BRMPF"):
    x = start("Pair")
    run(x, {order[1]: [("move", 25)]}, order=order)
    passed("driver", "later bearer "+order, x.team and x.p.pos == 25 and
           all(x.turns[k].spent == x.f[k].pos == 25 for k in "RB"))
x = start("Pair")
run(x, {"R": [("push", 10)], "B": [("move", 5)]})
passed("driver", "pair push", x.holders == ["B"] and x.speed("B") == 15 and
       (x.f["R"].pos, x.p.pos, x.turns["R"].spent) == (10, 5, 0))

# A real native attack before the patient's skipped slot. The medic is physically
# at the destination, unlike the abstract reach input in the frozen adapter.
x = start(P_hp=2, P_injury="Light torso", R_burden=9, R_guard=2, R_pack=True)
x.f["M"].pos = 10
foe = x.f["F"]
stats = run(x, {"R": [("haul",), ("move", 10)], "M": [("bandage", 3)]},
            order="FRPMB", end=(1, "R"), native="F", rolls={(1, "fall"): (50,), (1, "end"): (3,)},
            extra=[(20, 12-foe.atk), (foe.die, 2-foe.dmg)], choices=["harry"])
passed("driver", "native attack to evacuation", (stats["hit"], x.rolls, x.ebb, x.p.pos,
       x.f["M"].band, x.phase) == (1, 1, "stable", 10, 0, "outside rounds"))
x.host.march(1, "cautious")
passed("driver", "live passenger", str(x.miles) == "9/4" and x.p is x.f["P"] and x.p.hp == 0)

x = start("Solo", P_bleed=1, R_guard=2)
h = x.host
x.f["R"].sund = 2
run(x)
h.lose_contact()
h.start_rest(h.group)
for _ in range(9):
    h.minute()
h.regain_contact()
passed("driver", "contact interrupts", not h.used and not h.resting and x.f["R"].g == 2 and x.p.hp == 5)
run(x)
h.lose_contact()
brief(h)
passed("driver", "overlap and Guard", (h.state, h.used["P"], x.f["R"].g, x.f["R"].sund,
       x.p.hp, x.p.bleed) == ("clear", 1, 6, 0, 4, 0))
x.p.bleed = 1
denied("bleeding passenger", x, lambda: h.march(1, "cautious"), "D1")
brief(h)
denied("third rest", x, lambda: h.start_rest(h.group), "REST_LIMIT")
for hours in (5, 6):
    x = start("None", "Fall", P_ebb="Mortal", P_bleed=1)
    run(x, {"R": [("haul",)], "M": [("bandage", 3, 10)]}, end=(1, "F"))
    h = x.host
    brief(h)
    brief(h)
    h.march(1, "cautious")
    sleep(h, hours)
    passed("driver", f"Mortal {hours}", not h.used and x.awake and x.rejoined == (hours == 6)
           and x.member.grave == {"torso": "scar"} and x.p.hp == (3 if hours == 6 else 1) and x.rolls == 0)
    x = start("Solo")
    x.injury(0, u1.u.Tape(3, 96))
    run(x, end=(1, "R"))
    assert x.member.injuries == {"torso": 3}
    sleep(x.host, hours, (21,))
    passed("driver", f"Injury {hours}", x.member.injuries == {} and
           x.member.grave == {"torso": "lingering"} and x.p.gmax == 4)

for code, cmd in [("X01", ("join",)), ("X02", ("combined_ward",)), ("X03", ("choose_target",)),
                  ("X04", ("transfer_patient_gear",)), ("X06", ("move", 5, "forced")),
                  ("X07", ("overpower",))]:
    x = start(R_pack=True)
    denied(code, x, lambda: run(x, {"R": [("drop",), ("move", 5), ("interact",), cmd]}), code)
x = start("Solo", R_slow=True)
denied("X05", x, lambda: x.speed("R", extra="unknown"), "X05")
x = start("Pair")
denied("earlier bearer", x, lambda: run(x, {"R": [("move", 5)]}), "Illegal U1")
denied("second team move", x, lambda: run(x, {"B": [("move", 5), ("move", 5)]}), "Illegal U1")
denied("screen policy", x, lambda: run(x, native="F"), "X03")
denied("unplanned bearer", x, lambda: run(x, native="R"), "X06")
x = start("None", "Fall", P_ebb="Mortal")
denied("partial grave roll", x, lambda: run(x, {"M": [("bandage", 3)]}), "incomplete U1 input")
denied("missing Ebb", x, lambda: run(x, {"R": [("haul",), ("move", 5)]}), "Missing scripted input")
x = start("Solo", "Fall")
run(x, rolls={(1, "end"): (3,)}, end=(1, "F"))
denied("outside bad bandage", x, lambda: x.host.outside_round("MRBP", {"M": [("bandage",)]}, ()),
       "Missing scripted input")
x = start("Pair", P_bleed=2)
denied("join at ten", x, lambda: run(x, {"R": [("push", 10), ("join",)]}), "Illegal U1")
denied("Tend at ten", x, lambda: run(x, {"R": [("push", 10), ("tend", 60)]}), "Illegal U1")
x = start(P_bleed=2)
denied("extra die", x, lambda: run(x, {"M": [("bind", 1)]}), "unused die")
denied("foreign boundary", x, lambda: run(x, {"R": [("next_round",)]}), "Driver owns")
denied("unknown op", x, lambda: run(x, {"R": [("sprint",), ("teleport",)]}), "teleport")
x = start("Solo", "Fall")
denied("downed patient command", x, lambda: run(x, {"P": [("sprint",)]},
       rolls={(1, "end"): (3,)}), "UNPLAYED_COMMAND")
x = start()
run(x, end=(1, "F"))
x.host.start_rest("RB")
x.host.minute()
denied("duplicate closure", x, x.host.defeated, "ALREADY_CLOSED")
x = start(P_hp=1, P_bleed=1)
run(x, rolls={(1, "end"): (45,)})
passed("driver", "fall at own turn end", x.p.down and x.rolls == 0 and not x.pending_ebb)
run(x, rolls={(1, "end"): (4,)})
passed("driver", "first due next round", x.rolls == 1 and x.round == 2)
x = start("Pair")
run(x, {"R": [("ward",)], "B": [("ward",)], "F": [("hit", 17, None, "R", "dodge")]})
passed("driver", "one reaction", not x.f["R"].react and x.f["B"].react and x.p.hp == 6)
x = start("Solo", R_burden=13)
denied("drag across test", x, lambda: run(x, {"R": [("move", 5, "test")]}), "Illegal U1")
x = start(R_burden=17)
denied("over capacity", x, lambda: run(x, {"R": [("haul",)]}), "Illegal U1")
x = start("Solo", R_slow=True)
x.f["R"].fleet = 1
run(x, {"R": [("move", 15)]})
passed("driver", "flat before half", x.turns["R"].spent == 15 and x.p.pos == 15)
assert regress.run(True) == baseline
print("PASS post-integration controls 30/30")
assert random.getstate() == initial and E._POSITION_EVENTS.get() is None
assert {key: len(rows) for key, rows in count.items()} == {"driver": 23, "support": 96, "atomic": 25}
for key, labels in count.items():
    print("PASS", key, len(labels))
(out / "maintained.json").write_text(json.dumps(count, indent=2) + "\n")
