"""Deterministic checks only. Run in a fresh isolated interpreter."""
from pathlib import Path
import sys, json, random, inspect
from hashlib import sha256

if not __debug__ or sys.version_info[:3] != (3,12,16) or sys.implementation.name != "cpython":
    raise RuntimeError("Use CPython 3.12.16 with assertions enabled")
root = Path(__file__).resolve().parents[2]
sims = root / "sims"
def fixture(name):
    return json.loads((root / "fixtures" / (name+".json")).read_bytes())

sys.path.insert(0,str(sims))
import travel_campaign as C
C.init()
e = C.ENGINE
for mod in [C,C.F,C.V,C.T,C.S,e,C.REF]:
    assert Path(mod.__file__).resolve().parent == sims
assert C.REF.E is e and "events" not in inspect.signature(e.fight_pos).parameters
assert not any(name in sys.modules for name in ("evacuation","u1_events"))
s = fixture("campaign-settings")
for mod, pin, key in [(e,C.F.ENGINE_SHA,"engine_sha256"),(C.REF,C.F.SOURCE_SHA,"roundtrip_sha256")]:
    assert sha256(Path(mod.__file__).read_bytes()).hexdigest() == pin == s[key]
assert e.MED_POLICY == s["MED_POLICY"] == "never" and e.HP_MODE=="mult"
assert not any([e.SHOVE_AI,e.MOM_SHOVE_TRIGGER,e.MOMENTUM,e.STABILIZE,e.APPLY_COMBAT_INJURIES])
assert list(C.SEEDS)==s["seed_list"]==list(range(260208,260808))
assert C.Route(C.START,False,"adaptive").targets==s["relative_distance_targets"]
party = C.REF.party()
assert {p.name:e.mod(p.A["Might"])+e.mod(p.A["Vigor"]) for p in party}==s["starting_fortitude"]
assert [p.hpmax for p in party]==[11,12,11,10]
def hp(v,**kw):
    return e.Fighter("probe",C.REF.A(Vigor=v),"sword","light",**kw).hpmax
assert [hp(49),hp(59,race_hp=3),hp(55)]==[9,17,11]
try:
    e.HP_MODE="add"
    assert hp(49)==9 and hp(55)==10
finally:
    e.HP_MODE="mult"
before=random.getstate()
a=C.S.keyed("roundtrip-camp",C.START,1)
b=C.S.keyed("roundtrip-encounter",C.START,1)
state=b.getstate()
assert a.getstate()!=state
a.random()
assert b.getstate()==state==C.S.keyed("roundtrip-encounter",C.START,1).getstate()
assert before==random.getstate()
for camp,row in fixture("baseline-regression").items():
    assert row["matched"] and C.EXPECTED[camp]==row["prior"]==row["replay"]
C.V.deterministic()
checks=C.deterministic()
assert checks==fixture("checks")
print("PASS campaign",C.F.ENGINE_SHA,len(checks),"archived checks, no campaign arms")
