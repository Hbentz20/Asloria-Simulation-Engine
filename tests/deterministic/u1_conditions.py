"""Eight fixed cases through the maintained U1 entry points."""
import pickle
import random
import sys
import tempfile
import zipfile
from hashlib import sha256
from pathlib import Path

assert __debug__ and sys.version_info[:3] == (3, 12, 16)
root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from sims import casualty, positional

E = positional.engine
initial = random.getstate()
archive = root / "candidates/u1/controlled/accepted.zip"
assert sha256(archive.read_bytes()).hexdigest() == "0fdce4b8500992b052096c2a21da05f3472c82344e1ea7a3da5887f50d996ba6"
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(archive) as z:
        z.extractall(tmp)
    sys.path.insert(0, str(Path(tmp) / "native"))
    import accept
    from fixtures import fixture

assert accept.E is E is casualty.u.E


def combat(host, key, commands, tape):
    x = host.session
    actions = {(1, k): [] for k in "RBMPF"}
    actions[1, key] = commands
    with accept.script(E, tape):
        positional.fight_pos([x.f[k] for k in "RBMP"], [x.f["F"]], 1, u1=host, actions=actions)


def initiative():
    # Foe, medic, Rin, Bo, patient.
    return accept.FixedDice([(20, n) for n in (12, 8, 16, 4, 20)])


def flags(x, actor):
    return x.f[actor].prone, x.f[actor].grab, x.turns[actor].incap


def refused(host, op, outside=False):
    tape = initiative()
    x = host.session
    identities = (x.f["F"], x.f["R"], x.turns["F"], x.gear["R"], x.member, host.log)

    def state():
        # Compare the full cyclic graph without deserializing anything.
        return pickle.dumps((host, tape, random.getstate(), E.CUR_RND, E.MOVE, E.PRONE_ATK))

    before = state()
    for target in ("R", x.f["R"].name):
        commands = [("interact",), ("move", 5), (op, target)]
        try:
            if outside:
                host.outside_round("MBRP", {"M": commands}, (3,))
            else:
                combat(host, "F", commands, tape)
        except casualty.Unsupported as error:
            assert str(error) == f"{op} is self-only", error
        else:
            raise AssertionError((op, target, "target accepted"))
        now = (x.f["F"], x.f["R"], x.turns["F"], x.gear["R"], x.member, host.log)
        assert all(a is b for a, b in zip(identities, now))
        assert state() == before and not tape.log and E._POSITION_EVENTS.get() is None


ops = ("prone", "grab", "incap")
for i, op in enumerate(ops):
    for command in ((op,), (op, "R")):
        host = casualty.Host(fixture("None", "Walk"), "self")
        combat(host, "R", [command], initiative())
        assert flags(host.session, "R") == tuple(j == i for j in range(3))
        assert not any(flags(host.session, "F"))
        assert any(v["event"] == "action" and v["actor"] == "R" and v["command"] == command
                   for v in host.log)
    print("PASS", i + 1, op, "implicit and explicit self")

for i, op in enumerate(ops):
    refused(casualty.Host(fixture("Solo", "Walk"), "other"), op)
    print("PASS", i + 4, op, "foe targeting another actor refused")

for op in ops:
    host = casualty.Host(fixture("Solo", "Fall"), "outside")
    host.defeated()
    refused(host, op, outside=True)
print("PASS 7 state, resources, movement, identities and dice unchanged on all refusals")

host = casualty.Host(fixture("Solo", "Walk"), "push")
combat(host, "F", [("push", "R", 10)], initiative())
x = host.session
assert x.p.pos == x.f["R"].pos == 10 and x.mode() == "carry"
assert x.turns["P"].spent == x.turns["R"].spent == 0 and not x.turns["M"].reach
assert [(v["event"], v["actor"]) for v in host.log if v["event"] in ("action", "turn_end")][:3] == [
    ("action", "F"), ("turn_end", "F"), ("turn_end", "M")]
assert random.getstate() == initial and E._POSITION_EVENTS.get() is None
print("PASS 8 resolved foe push precedes medic and preserves movement")
