"""Focused Combat 67 tests. Run from a clean checkout, no configuration or RNG draws."""
import random
import sys
import tempfile
import zipfile
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

assert __debug__ and sys.version_info[:3] == (3, 12, 16)
root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from sims import positional as pos, casualty as u

E = pos.engine
attack = E.attack
rng = random.getstate()
archive = root / "candidates/u1/controlled/accepted.zip"
assert sha256(archive.read_bytes()).hexdigest() == "0fdce4b8500992b052096c2a21da05f3472c82344e1ea7a3da5887f50d996ba6"
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(archive) as z:
        z.extractall(tmp)
    sys.path.insert(0, str(Path(tmp) / "native"))
    import accept
    from fixtures import fixture, snapshot

assert accept.E is E is u.u.E
cases = {"C1": [], "C2": []}


def check(group, label, condition):
    assert condition and label not in cases[group], label
    cases[group].append(label)


def start(mode="None", **opts):
    x = fixture(mode, "Walk", P_hp=10, **opts)
    u.Host(x, "repairs")
    return x


def play(x, foe, *, order="FRBMP", party=None, damage=None, rolls=None, reject=None):
    actions = {(1, k): [] for k in "RBMP"}
    actions.update({(1, k): commands for k, commands in (party or {}).items()})
    if foe is not None:
        actions[1, "F"] = foe
    ds = [(20, 20-4*order.index(k)) for k in "RBMPF"]
    if damage is not None:
        ds += [(20, 18), (x.f["F"].die, damage-x.f["F"].dmg)]
    tape = accept.FixedDice(ds, ["harry"] if damage is not None else [])
    def state():
        return deepcopy((snapshot(x), x.host.log, x.host.state, x.host.played, x.host.used,
                         [(f.inj_thr, f.thr_sizes, f.inj_zero, f.inj_sizes, f.combat_injuries,
                           f._combat_injury_base) for f in x.f.values()],
                         x._positional_reach, x.patient_turn_ended, vars(tape),
                         E.CUR_RND, E.MOVE, E.PRONE_ATK))
    before = state()
    refs = (x.p, x.f["R"], x.turns["M"], x.gear["R"], x.member, x.host.log)
    try:
        with accept.script(E, tape):
            result = pos.fight_pos([x.f[k] for k in "RBMP"], [x.f["F"]], 1, u1=x.host,
                                   actions=actions, rolls=rolls)
    except (u.Unsupported, RuntimeError, ValueError) as error:
        if not reject or reject not in str(error):
            raise
        now = (x.f["P"], x.f["R"], x.turns["M"], x.gear["R"], x.member, x.host.log)
        assert all(a is b for a, b in zip(refs, now)) and state() == before, reject
        return True
    finally:
        assert E.attack is attack and E._POSITION_EVENTS.get() is None
    assert reject is None, reject
    assert next(e["order"] for e in x.host.log if e["event"] == "initiative") == list(order)
    return result[1]


def night(x, graves=()):
    x.host.defeated()
    x.host.overnight(u.Camp(sleep_hours=6), morning={k: (35, 45) for k in "RBMP"}, grave_dice=graves)


def injury_log(x):
    return [e for e in x.host.log if e["event"] == "threshold_injury"]


def hit(k, damage, *dice):
    return ("hit", k, 18, damage, "", "", *dice)


for key in "PRBM":
    for source in ("scripted", "native"):
        label = f"{key} {source}"
        def setup():
            x = start("Pair" if key in "RB" else "None", P_guard=6)
            x.f[key].g = 0
            x.f["F"].focus = 0
            return x
        def strike(x, dice, reject=None):
            if source == "scripted":
                return play(x, [hit(key, 9, *dice)], reject=reject)
            action = [("native_target", key)] if x.holders else None
            return play(x, action, damage=9, rolls={(1, "injury"): dice} if dice else {}, reject=reject)

        x = setup()
        f = x.f[key]
        stats = strike(x, (3, 65))
        event, = injury_log(x)
        assert f.wt == 9 and f.hp == 1 and f.inj_thr == 1 and f.thr_sizes == [0]
        assert f.combat_injuries == [("torso", "light")] and f.gmax == 5
        assert event["source"] == source and event["actor"] == "F" and event["target"] == key and event["damage"] == 9
        assert event["dice"] == [3, 65] and event["threshold"] == 9 and event["hit"] == 1
        assert source != "native" or stats["hit"] == stats["att"] == 1
        assert key != "P" or x.member.injuries == {"torso": 1}
        check("C1", label + " immediate", x.host.log.index(event) <
              next(i for i, entry in enumerate(x.host.log) if entry["event"] == "turn_end"))
        night(x)
        check("C1", label + " overnight", f.gmax == f.g == 5 and
              f.injuries + f.combat_injuries == [("torso", "light")] and
              (key != "P" or x.member.injuries == {"torso": 1}))
        check("C1", label + " missing dice", strike(setup(), (), "UNRESOLVED_THRESHOLD " + key))

for native in (False, True):
    x = start()
    x.f["F"].focus = 0
    original_atk = x.p.atk
    # Threshold margin 3 makes 51 + 15 Serious. Overkill 2 is reserved for the fall.
    if native:
        play(x, None, damage=12, rolls={(1, "injury"): (6, 51), (1, "fall"): (30,), (1, "end"): (6, 3)})
    else:
        play(x, [hit("P", 12, 6, 51, 30)], rolls={(1, "end"): (6, 3)})
    assert x.p.overkill == 2 and x.p.thr_sizes == [3] and x.p.inj_zero == 1
    assert x.p.atk == original_atk - 2 and x.p.parry == 0 and x.member.injuries == {"weapon_arm": 2}
    assert x.ebb == "stable" and x.rolls == 1 and len(injury_log(x)) == 1
    night(x)
    check("C1", "12 HP fall native=" + str(native), x.rejoined and x.p.atk == original_atk - 2
          and x.member.injuries == {"weapon_arm": 2} and x.p.combat_injuries == [("weapon_arm", "serious")])

x = start("Solo", R_guard=0)
play(x, [hit("R", 9, 9, 66)], party={"R": [("move", 10)]})
check("C1", "immediate leg penalty", x.speed("R") == 10 and x.left("R") == 0 and x.p.pos == 10)
x = start("Solo", R_guard=0)
check("C1", "leg limits next slot", play(x, [hit("R", 9, 9, 66)], party={"R": [("move", 15)]},
                                         reject="Illegal U1 action"))
for key in "PR":
    x = start("Solo", R_guard=0)
    play(x, [hit(key, 9, 3, 96)])
    assert x.f[key].combat_injuries == [("torso", "maiming")] and x.f[key].gmax == 4
    night(x, (21,))
    check("C1", "maiming progression " + key, x.host.graves[key] == {"torso": "lingering"}
          and x.f[key].gmax == 4 and not x.f[key].combat_injuries)

x = start(P_guard=6)
play(x, [hit("P", 9)])
check("C1", "Guard absorption", x.p.hp == 10 and not injury_log(x))
x = start()
play(x, [hit("P", 8)])
check("C1", "below threshold", x.p.hp == 2 and not injury_log(x))
x = start()
check("C1", "invalid severity", play(x, [hit("P", 9, 3, 101)], reject="UNRESOLVED_THRESHOLD P"))
x = start("Solo", R_guard=1)
check("C1", "native target mismatch", play(x, [("native_target", "R")], damage=9,
      rolls={(1, "injury"): (3, 40)}, reject="X03"))
x = start("Solo", R_guard=0)
check("C1", "second missing evidence", play(x, [hit("P", 9, 6, 46), hit("R", 9)], reject="UNRESOLVED_THRESHOLD R"))

x = start()
check("C1", "legacy scripted patient", play(x, [("hit", 18, 9, "", "", 3, 40)])["rnd"] == 1
      and x.member.injuries == {"torso": 1} and len(injury_log(x)) == 1)
x = start("Pair", R_guard=0)
play(x, [], party={"R": [("hit", 18, 9, "", "", 8, 40)]})
check("C1", "legacy bearer hit", x.f["R"].combat_injuries == [("off_arm", "light")])
x = start()
check("C1", "partial native pair", play(x, None, damage=9, rolls={(1, "injury"): (3,)},
                                       reject="UNRESOLVED_THRESHOLD P"))
x = start()
check("C1", "fall cannot replace threshold evidence", play(x, None, damage=12,
      rolls={(1, "fall"): (30,), (1, "end"): (6, 3)}, reject="UNRESOLVED_THRESHOLD P"))
x = start()
check("C1", "threshold cannot replace fall", play(x, None, damage=12,
      rolls={(1, "injury"): (3, 65)}, reject="Missing native fall roll"))
x = start()
check("C1", "unused evidence rejected", play(x, None, damage=8, rolls={(1, "injury"): (3, 65)},
                                             reject="unused die"))
x = start(P_injury="Light torso")
check("C1", "unsupported same site fails closed", play(x, [hit("P", 9, 3, 60)],
                                                       reject="UNRESOLVED_THRESHOLD P"))
x = start("Solo", R_guard=0, P_guard=6)
play(x, [hit("R", 9, 6, 60), ("push", "R", 10)])
check("C1", "Injury before following push", x.p.pos == 10 and x.f["R"].combat_injuries == [("weapon_arm", "light")]
      and [event["event"] for event in x.host.log if event["event"] in ("threshold_injury", "action")] == ["threshold_injury", "action", "action"])

# Simulate a lost sheet write despite valid dice. An old record is not evidence.
for key in "PR":
    x = start("Solo", R_guard=0)
    x.f[key].combat_injuries.append(("head", "light"))
    with patch.object(E, "_add_combat_injury", return_value=None):
        check("C1", "missing new Injury record " + key,
              play(x, [hit(key, 9, 3, 65)], reject="missing Injury record"))

# The medic acts before the bearer. Only an approach can make a bind legal.
for approach in (False, True):
    x = start("Solo", P_bleed=1)
    commands = [("move", 5, "approach"), ("bind",)] if approach else []
    play(x, [("push", "R", 10)], order="FMRBP", party={"M": commands})
    assert x.f["R"].pos == x.p.pos == 10 and x.mode() == "carry"
    assert x.turns["R"].spent == x.turns["P"].spent == 0
    trace = [(v["event"], v["actor"]) for v in x.host.log if v["event"] in ("action", "turn_end")]
    assert trace[:2] == [("action", "F"), ("turn_end", "F")]
    if approach:
        check("C2", "medic can approach and bind", x.turns["M"].reach and x.turns["M"].spent == 5
              and x.f["M"].band == 0 and x.turns["M"].major == 0 and not x.p.bleed and x.p.hp == 10)
    else:
        check("C2", "hauler moved before medic", not x.turns["M"].reach and x.f["M"].band == 1
              and x.turns["M"].major == 1 and x.p.bleed == 1 and x.p.hp == 9)
x = start("Solo", P_bleed=1)
check("C2", "distant bind denied", play(x, [("push", "R", 10)], order="FMRBP",
      party={"M": [("bind",)]}, reject="Illegal U1 action"))

for first, second in ("RB", "BR"):
    x = start("Pair")
    speed = x.f[first].speed - 10
    play(x, [("push", second, -10)], order="F"+first+second+"MP", party={first: [("move", speed)]})
    assert x.holders == [first] and x.mode() == "carry" and x.load(first) == 2 and x.load(second) == 0
    assert x.f[second].pos == -10 and x.turns[second].spent == 0 and not x.turns[second].reach
    check("C2", "first moves solo " + first, x.p.pos == x.f[first].pos == speed and x.left(first) == 0)
x = start("Pair")
check("C2", "solo cap enforced", play(x, [("push", "B", 10)], party={"R": [("move", 25)]},
                                      reject="Illegal U1 action"))
x = start("Pair", R_able=False)
play(x, [("push", "B", 5)])
check("C2", "ineligible first releases", not x.holders and x.p.pos == 0 and x.f["B"].pos == 5)

for start_pos, reach, delta, keep in [(0, 5, 5, True), (0, 5, 10, False), (0, 10, 10, True),
                                      (-5, 5, 10, True), (5, 5, 5, False), (0, 5, -10, False)]:
    x = start("Help")
    x.f["R"].pos, x.f["R"].reach = start_pos, reach
    play(x, [("push", "R", delta)])
    assert x.p.pos == 0 and x.f["R"].pos == start_pos + delta
    assert x.turns["P"].spent == x.turns["R"].spent == 0
    check("C2", f"Support {start_pos} {reach} {delta}", x.support == x.turns["R"].reach == keep
          and x.load("R") == int(keep) and x.turns["R"].minor == 1)
x = start("Help")
play(x, [("push", "R", 10)], party={"R": [("move", 5, "approach"), ("help",)]})
check("C2", "return and Interact", x.support and x.turns["R"].minor == 0 and x.turns["R"].spent == 5)
x = start("Pair")
play(x, [("push", "B", 5)])
check("C2", "pair releases even at reach limit", x.holders == ["R"] and x.turns["B"].reach)
for label, args in [("zero", ("R", 0)), ("bool", ("R", True)), ("fraction", ("R", 2.5)),
                    ("unknown", ("Z", 5)), ("patient", ("P", 5)), ("nonholder", ("M", 5)),
                    ("missing target", (5,)), ("extra", ("R", 5, 5))]:
    x = start("Solo")
    check("C2", label, play(x, [("interact",), ("move", 5), ("push", *args)], reject="X06"))
x = start("Solo", P_grip=True)
check("C2", "contested movement", play(x, [("push", "R", 10)], reject="X06"))
x = start("Solo", R_pack=True)
check("C2", "wrong actor", play(x, [], party={"R": [("drop",), ("push", "R", 10)]}, reject="X06"))
x = start("Solo", P_bleed=1)
check("C2", "rollback prior bind", play(x, [("push", "M", 10)], order="MFRBP",
                                      party={"M": [("bind",)]}, reject="X06"))
assert {"C1": 45, "C2": 26} == {k: len(v) for k, v in cases.items()}
assert rng == random.getstate()
for group, labels in cases.items():
    print(group, len(labels), "PASS", 0, "FAIL")
    for label in labels:
        print("  PASS", label)
