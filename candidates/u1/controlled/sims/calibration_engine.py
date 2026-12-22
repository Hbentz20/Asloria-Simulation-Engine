"""Asloria calibration engine, 0-100 scale (review brief 2026-12-07; Shove and shove trigger added 2026-12-07, MED_POLICY added 2026-12-08, defaults off, prior version archived as archive/calibration_engine_1ce0db17.py).
Attack: d20 + modA + modB (cap +7) vs Defense = armor + Poise mod + Vigor mod (cap +7; armor caps the bonus; penalties apply).
Damage: weapon die + (damage attr tens digit - 5), min 1. Guard = 6 + shield + training.
HP defaults to race HP × Vigor // 10 (Established 2026-12-07; race values Draft).
HP_MODE='add' restores the old sum. Guard hits ordinarily stop at 0;
at 0 Guard hits go to HP. Exchange: Move + Major + Minor, 1 reaction/round.
Minor: Harry (+1 Guard dmg, Established 2026-10-18) or Ward (enables Parry,
Shield Block or Dodge).
Rally: Committed Major, 1 Grit, +5 Guard at start of next turn unless an HP hit lands first.
Armor (DRAFT): none 9, light 10, medium 11 (bonus up to +2), plate 13 (no bonus); GR 0/1/2/3.
Grit (PROPOSED, 2026-10-16): pool = Vigor tens digit (grit="vigor") or a fixed number; Rally and
Stay Standing each spend 1 Grit; RALLY_CAP / STAND_CAP limit uses per fight (None = unlimited).
Stay Standing: at 0 HP, spend 1 Grit to act one more turn, then fall.
Crit conditions (Established 2026-10-16): a Precision (result = Defense) or Overwhelming (beat by 10+) crit applies
its weapon family's condition. Crude none, Common first effect, Fine choose either, Masterwork both. Crit conditions
last until the end of the target's next turn (Bleeding until bound, Sundered until the encounter ends).
Modeled: Bleeding, Exposed, Staggered, Flat-Footed, Prone, Grabbed (no Dodge), Sundered. Impaled and Slowed are
movement-only in fight_pos. Bleeding is bound with a bandage (Use an Item, Major).
The engine includes positional movement, Focus steering, Tempo, Momentum and
Injury tracking. Mid-fight application of the existing Proposed Injury effects
and expedition recovery are opt-in. All simulation results are Proposed findings.
"""
from contextvars import ContextVar
import random

HP_MODE = "mult"  # Established 2026-12-07, race values Draft; "add" uses the legacy formula.


class _ImplicitRaceHP(int):
    """Preserve the public constructor default while detecting omission by identity."""


_DEFAULT_RACE_HP = _ImplicitRaceHP(5)


def d(n): return random.randint(1,n)
def mod(s): return (s-50)//5 if s>=50 else -((50-s)//10)
def tens(s): return s//10
ARMOR={"none":(9,99,0),"light":(10,99,1),"medium":(11,2,2),"plate":(13,0,3)}   # DRAFT, lowered 1 on 2026-10-16
WEAP={"sword":("martial",8,"long_blade"),"mace":("martial",6,"light_blunt"),"spear":("martial",8,"spear"),
      "greataxe":("heavy",12,"great_blade"),"greatsword":("heavy",12,"great_blade"),"maul":("heavy",12,"heavy_blunt"),
      "warhammer":("martial",8,"heavy_blunt"),"dagger":("finesse",4,"short_blade"),"club":("martial",6,"light_blunt"),
      "rapier":("finesse",6,"long_blade"),"fists":("unarmed",4,"unarmed"),
      "longbow":("bow",8,"bow"),"javelin":("thrown",6,"spear")}   # bow and javelin dice are SIM PLACEHOLDERS (not recorded in the Bible)
CRIT=True    # Established 2026-10-16: weapon crit conditions (False = old engine behaviour, for comparison)
CRITFX={"short_blade":("bleed","exposed"),"long_blade":("exposed","bleed"),"great_blade":("sunder","stagger"),
        "light_blunt":("stagger","flatfoot"),"heavy_blunt":("prone","stagger"),"spear":("impale","prone"),
        "bow":("slow","bleed"),"crossbow":("sunder","stagger"),"unarmed":("stagger","grab")}
# Grit condition uses (PROPOSED 2026-10-16). Shake It Off: reaction when you gain a Minor condition, 1 Grit, end it.
# Endure: no action on your turn, 1 Grit per condition, suspend all its effects (Bleeding's HP loss included);
# ENDURE_TICKS = 1 ("until the start of your next turn") or 2 ("until the end of your next turn").
SHAKE=True; ENDURE=True; ENDURE_TICKS=2
SHAKE_REACT=False  # True: Shake It Off uses your reaction; False: no action (Grit is the only cost)
GRIT_RESERVE=True   # simulated players keep enough Grit for unused Rally and Stay Standing
SHAKEABLE={"exposed","stagger","flatfoot","impale","slow"}
MOVE=False             # 2026-10-18: positional fights (fight_pos). False = everyone engaged, as before
PRONE_ATK=0            # Prone's own -2 to attacks (Established text; old engine never applied it, kept 0 for comparability, set 1 in fight_pos)
RANGED_ENGAGED_MODE={"def"}   # Established 2026-10-18 "def": Shooting in the press (bow/crossbow with a foe in reach: -2 Defense vs melee until your next turn). Test options for shooting with a foe in reach: "noward" (can't Ward this turn), "def" (-2 Defense until your next turn)
RANGED_ENGAGED_PEN=0   # test option: penalty for a ranged attack while a foe is within 5 ft (no rule exists)
BANDAGES=1   # bandages carried per fight (binding Bleeding = Use an Item, Major action, no test)
PAIR={"heavy":("Might","Vigor"),"martial":("Might","Acuity"),"finesse":("Poise","Acuity"),"unarmed":("Might","Acuity"),"bow":("Acuity","Might"),"thrown":("Might","Acuity")}   # Martial changed 2026-10-16
DMGATTR={"heavy":"Might","martial":"Might","finesse":"Poise","unarmed":"Might","bow":"Might","thrown":"Might"}
class Fighter:
    def __init__(s,name,attrs,weapon,armor,shield=False,training=True,grit=1,race_hp=_DEFAULT_RACE_HP,
                 atk_bonus=0,def_bonus=0,guard_bonus=0,hp_bonus=0,dmg_bonus=0,quality="common",injuries=(),kit=(),mkit=(),doctrine=None,mpolicy="spend",style=None,speed=30,reach=5,javs=0,kite=False):
        s.name=name; s.A=attrs
        cat,die,fam=WEAP[weapon]; a,b=PAIR[cat]; s.cat=cat; s.fam=fam; s.quality=quality
        s.atk=min(7,mod(attrs[a])+mod(attrs[b]))+atk_bonus
        s.die=die; s.dmg=tens(attrs[DMGATTR[cat]])-5+dmg_bonus
        base,cap,gr=ARMOR[armor]; pm=mod(attrs["Poise"]); am=mod(attrs["Acuity"])
        s.ward_def=0
        if DEF_MODE=="poise": bonus=pm
        elif DEF_MODE=="poise+acuity": bonus=min(7,pm+am)
        elif DEF_MODE=="half": bonus=pm//2 if pm>0 else pm
        elif DEF_MODE=="poise+vigor": bonus=min(7,pm+mod(attrs["Vigor"]))
        elif DEF_MODE=="avg_acuity": bonus=(pm+am)//2
        elif DEF_MODE=="avg_vigor": bonus=(pm+mod(attrs["Vigor"]))//2
        elif DEF_MODE=="ward":           # Poise only helps while Warding (added to Dodge)
            bonus=min(pm,0); s.ward_def=max(0,min(pm,cap))
        s.df=base+(min(bonus,cap) if bonus>0 else bonus)+def_bonus; s.gr=gr
        s.dodge= armor in ("none","light"); s.shield=shield
        s.parry=2; s.block=3 if shield else 0
        s.gmax=6+(2 if shield else 0)+(2 if training else 0)+guard_bonus
        if HP_MODE == "mult":
            race_hp = 2 if race_hp is _DEFAULT_RACE_HP else race_hp
            if type(race_hp) is not int or race_hp not in (2, 3):
                raise ValueError("race_hp must be 2 or 3 with HP_MODE='mult'")
            s.hpmax = race_hp * attrs["Vigor"] // 10 + hp_bonus
        elif HP_MODE == "add":
            race_hp = 5 if race_hp is _DEFAULT_RACE_HP else race_hp
            s.hpmax = race_hp + tens(attrs["Vigor"]) + hp_bonus
        else:
            raise ValueError("HP_MODE must be 'mult' or 'add'")
        s.init=mod(attrs["Poise"]); s.gritmax=tens(attrs["Vigor"]) if grit=="vigor" else grit
        s.focusmax=tens(attrs["Acuity"]); s.focus_pool=None; s.hp_pool=None; s.grit_pool=None
        s.wt=tens(attrs["Vigor"])+4     # wound threshold (Established)
        s.dazed_start=False; s.injuries=list(injuries); s.kit=set(kit); s.mkit=set(mkit); s.mmax=max(0,(tens(attrs["Might"])-2) if MOM_POOL=="tens2" else mod(attrs["Might"])+3); s.doctrine=doctrine if attrs["Might"]>=60 else None; s.mpolicy=mpolicy; s.might=attrs["Might"]; s.style=style; s.nocommit = style=="grappler"; s.tmax=max(0,mod(attrs["Poise"])+3)
        s.speed=speed; s.reach=reach; s.javmax=javs; s.kiter=kite; s.ranged = cat=="bow"; s.nosprint=False
        if s.ranged: s.parry=0                      # Parry needs a melee weapon in hand
        ta,tb=PAIR["thrown"]; s.t_atk=min(7,mod(attrs[ta])+mod(attrs[tb]))+atk_bonus; s.t_dmg=tens(attrs["Might"])-5+dmg_bonus
        for loc,sev in s.injuries: apply_injury(s,loc,sev)
    def reset(s):
        if getattr(s, "_combat_injury_base", None) is not None:
            for field, value in s._combat_injury_base.items():
                setattr(s, field, value)
        s._combat_injury_base = None
        s.combat_injuries = []
        expedition = _expedition_for(s)
        if expedition is not None:
            for loc, sev in expedition.injuries.get(s, ()):
                _add_combat_injury(s, loc, sev)
        s.g=s.gmax; s.hp=s.hpmax if s.hp_pool is None else s.hp_pool; s.grit=s.gritmax if s.grit_pool is None else s.grit_pool
        s.fell_at=None; s.stab_at=None; s.fall_ow=False; s.last_ow=False; s.ward=False; s.pending=False; s.down=False
        s.react=True; s.commit=None; s.rallies=0; s.stands=0; s.standing=False; s.spent=0
        s.bleed=0; s.exp=False; s.stag=False; s.ff=False; s.prone=False; s.grab=False; s.sund=0; s._band=BANDAGES
        s.endure=0; s.shakes=0; s.endures=0
        s.focus=s.focusmax if s.focus_pool is None else s.focus_pool; s.fspent=0
        s.inj_thr=0; s.inj_zero=0; s.inj_sizes=[]; s.thr_sizes=[]
        s.shattered=False; s.noward=False; s.held=None; s.grabbing=None; s.restrained=False
        s.mom=(min(DOC_START,s.mmax) if (_doctrine(s) and MOMENTUM) else 0); s.mgain=0; s.bloodied=False; s.m_rgain=0; s.hit_round=set()
        s.crested=False; s.overwhelm_guard=0; s._momentum_turn=False
        s._momentum_gained=0; s.m_attempt=False; s.turns_acted=0
        s.engaged=False; s.shotexp=False; s.readied=False; s.foes_ref=(); s.S_ref=None
        s.commit_last=-9; s.sprinted=False; s.pinned_last=False; s.pin_left=0
        s.harry=False; s.attacked=False; s.broke=False; s.meleed=False; s.stance=None
        s.commit_weak=False; s.acted=False; s.allies_alive=False; s.overkill=0; s.plan=None
        s._deferred_turn_credit = False
        if expedition is not None:
            s.down = s.hp <= 0
            s.grit = min(s.grit, s.gritmax)
            s.focus = min(s.focus, s.focusmax)
        s.tempo=min(TEMPO_START,max(0,mod(s.A["Poise"])+3)); s.t_on=False; s.t_off=False; s.plie_used=False; s.imp=False; s._ea=False
        s.pos=0; s.slow=False; s.fleet=0; s.javs=s.javmax; s.rng=False; s.last_hit_t=None; s.moved_toward=0; s.fd=None; return s
    def spare_grit(s):
        res=0
        if GRIT_RESERVE:
            res+=(1 if (RALLY_CAP is None or s.rallies<RALLY_CAP) else 0)+(1 if (STAND and (STAND_CAP is None or s.stands<STAND_CAP)) else 0)
        return s.grit-res
    def sheet(s): return f"{s.name}: atk +{s.atk}, dmg d{s.die}{s.dmg:+d}, Def {s.df}, GR {s.gr}, Guard {s.gmax}, HP {s.hpmax}"

    @property
    def band(s):
        expedition = _expedition_for(s)
        return expedition.bandages if expedition is not None else s._band

    @band.setter
    def band(s, count):
        expedition = _expedition_for(s)
        if expedition is None:
            s._band = count
        else:
            expedition.bandages = count

# Injury table (PROPOSED 2026-10-17): location d10 (1-2 head, 3-5 torso, 6-7 weapon arm, 8 off arm, 9-10 legs);
# severity d100 + 5 per point over the wound threshold (or per point of overkill at 0 HP): 01-65 Light, 66-95 Serious, 96+ Maiming
# (Serious effects; becomes a Grave Wound unless treated before the next Short Rest).
# The positional model uses movement penalties. Grave Wound progression and healing are outside this simulation.
def apply_injury(s,loc,sev):
    S2 = sev in ("serious","maiming")
    if loc=="head":
        s.init-=2; s.focusmax=max(0,s.focusmax-(2 if S2 else 1))
        if S2: s.dazed_start=True
    elif loc=="torso": s.gmax=max(0,s.gmax-(2 if S2 else 1))
    elif loc=="weapon_arm":
        s.atk-=(2 if S2 else 1)
        if S2: s.parry=0
    elif loc=="off_arm":
        s.block=0
        if s.cat=="heavy": s.atk-=(2 if S2 else 1)
        if S2 and s.shield: s.shield=False; s.gmax-=2
    elif loc=="legs":
        s.nosprint=True                                            # Twisted / Torn: can't Sprint
        if S2: s.dodge=False; s.speed=s.speed//2//5*5               # Torn: Speed halved
        else: s.speed=max(0,s.speed-10)                            # Twisted: Speed -10 ft


APPLY_COMBAT_INJURIES = False  # Proposed 2026-10-17 table, immediate effect requested in the 2026-12-07 review.
INJURY_ON_OVERLAP = "both"  # test option 2026-12-07; matches the legacy counters. "threshold" / "zero" select one.
INJURY_ROLLER = None  # test option 2026-12-07; optional callable(excess) -> (location, severity).
_INJURY_FIELDS = ("init", "focusmax", "dazed_start", "gmax", "atk", "parry", "block", "shield", "nosprint", "dodge", "speed")


def _roll_injury(excess):
    location = ("head", "head", "torso", "torso", "torso", "weapon_arm", "weapon_arm", "off_arm", "legs", "legs")[d(10) - 1]
    severity = d(100) + 5 * excess
    return location, "light" if severity <= 65 else "serious" if severity <= 95 else "maiming"


def _add_combat_injury(c, location, severity):
    if c._combat_injury_base is None:
        c._combat_injury_base = {field: getattr(c, field) for field in _INJURY_FIELDS}
    apply_injury(c, location, severity)
    c.gmax = max(0, c.gmax)
    c.combat_injuries.append((location, severity))


def _apply_hit_injuries(c, threshold, zero):
    events = [x for x in (threshold, zero) if x is not None]
    if len(events) == 2:
        if INJURY_ON_OVERLAP == "threshold":
            events = [threshold]
        elif INJURY_ON_OVERLAP == "zero":
            events = [zero]
        elif INJURY_ON_OVERLAP != "both":
            raise ValueError("INJURY_ON_OVERLAP must be 'both', 'threshold' or 'zero'")
    for excess in events:
        location, severity = (INJURY_ROLLER or _roll_injury)(excess)
        _add_combat_injury(c, location, severity)
        if location == "head" and severity in ("serious", "maiming"):
            c.ward = c.harry = c.react = False
        c.g = min(c.g, max(0, c.gmax - c.sund))
        c.focus = min(c.focus, c.focusmax)
COMMIT="all"            # Established 2026-10-16: any melee fighter may make a Committed Strike ("none"/"heavy" kept for tests)
HEAVY_PENALTY=0         # tested, not adopted
COMMIT_ATK=2; COMMIT_DMG=0; COMMIT_CARRY=True    # Established: +2 to hit; Guard overflow carries to HP
COMMIT_NO_REACT=True; COMMIT_DEF=2               # Established cost while pending: no reaction, -2 Defense
COMMIT_POLICY="smart"   # simulated players commit only when the target's Guard is low enough to break ("always" for tests)
COMMIT_UNWARDED=False   # tested, not adopted: Committed Strike ignores Parry/Shield Block
BLOCK_MODE="defense"; BLOCK_DEF=3                # Established 2026-10-16: Shield Block = +3 Defense vs one attack (value Draft); "guard" = old -3 Guard
DEF_MODE="poise+vigor"  # Established 2026-10-16: Defense = armor + Poise mod + Vigor mod (cap +7, armor caps the combined bonus)
HARRY=1; HARRY_LIGHT=None; LIGHT_NOPARRY=False; LIGHT_BOTH=True   # Harry +1 Established 2026-10-18; Quick Blade on for simulation
RALLY=5; RALLY_CAP=1; STAND_CAP=1; STAND=True   # Established 2026-10-16: Rally and Stay Standing once per encounter
def attack(a,t,S,committed=False):
    if MOVE and TEMPO: t=pas_de_deux(a,t,S)
    df=t.df-(COMMIT_DEF if (t.commit or getattr(t,"fd",None) is not None) else 0)-(2 if t.stag else 0)+((2 if a.rng else -2) if t.prone else 0); reacted=None
    if TEMPO and FLOW and t.dodge: df+=sum(1 for th in FLOW if t.tempo>=th)   # In the Flow (test option)
    if WHEEL and getattr(t,"stance",None)=="guard" and not committed: df+=WHEEL_GUARD_DEF
    canreact = t.ward and t.react and not t.ff
    if canreact and t.block and BLOCK_MODE=="defense":     # Shield Block before roll (any armor, any Guard)
        df+=BLOCK_DEF; t.react=False; reacted="block"
        if _doctrine(t)=="bulwark": dgain(t,1,S)
    elif canreact and t.dodge and not t.prone and not t.grab and not t.held and not (t.block and t.g>0 and BLOCK_MODE=="guard"):   # Dodge before roll
        df+=2+t.ward_def; t.react=False; reacted="dodge"
    elif TEMPO and "pirouette" in t.kit and not t.ward and t.react and not t.ff and t.dodge and not t.prone and not t.grab and t.tempo>=2:
        tspend(t,2,S,"pirouette"); df+=2+t.ward_def; t.react=False; reacted="pirouette"
    nat=d(20); r=nat+a.atk-(2 if a.restrained else 0)-(OFFHAND_PEN if a.grabbing else 0)-(2 if a.prone else 0)*PRONE_ATK-(RANGED_ENGAGED_PEN if (a.rng and getattr(a,"engaged",False)) else 0)
    df-= (2 if t.restrained else 0) + (2 if (getattr(t,"shotexp",False) and not a.rng) else 0)
    if committed: r+=COMMIT_ATK
    elif a.cat=="heavy": r-=HEAVY_PENALTY
    S["att"]+=1; S["att_"+a.name]=S.get("att_"+a.name,0)+1
    a.attacked=True; a.broke=False
    if _current_momentum() and a._momentum_turn:
        a.m_attempt = True
    if not a.rng: a.meleed=True
    if FOCUS!="none" and a.focus>0 and r!=df:
        ow0 = 7 if (a.fam=="short_blade" and "crit7" in SB_OPT) else 10
        costs=[]
        dist=r-df
        if dist>0: costs.append((-(-dist//FOCUS_STEP), df))                 # steer down onto Precision
        elif FOCUS=="misses": costs.append((-(-(-dist)//FOCUS_STEP), df))   # steer a near miss up onto Precision
        if 0<=dist<ow0: costs.append((-(-(ow0-dist)//FOCUS_STEP), df+ow0))  # steer up to Overwhelming
        costs=[c for c in costs if c[0]<=min(FOCUS_MAX,a.focus)]
        if costs:
            c,newr=min(costs); a.focus-=c; a.fspent+=c; S["fspent"]=S.get("fspent",0)+c; r=newr
    if r<df:
        if TEMPO and t.tmax>0 and not t.t_off and not t.down and not a.rng: tgain(t,S,"off")   # beat: evading a MELEE attack
        if MOVE and not a.rng and TEMPO and "echappe" in t.kit and t.tempo>=1 and getattr(t,"kiter",False) and not t.down: echappe(t,a,S)
        return
    S["hit"]+=1
    if WHEEL and WHEEL_ANYHIT and t.commit is not None and not committed:    # wheel: any hit breaks a pending Committed Strike
        if "unbroken" in t.kit and t.spare_grit()>0 and not getattr(t,"commit_weak",False):
            t.grit-=1; t.spent+=1; S["unbroken"]=S.get("unbroken",0)+1                   # Grit: hold the strike on line
        elif WHEEL_BREAK=="weaken": t.commit_weak=True; S["c_weakened"]=S.get("c_weakened",0)+1
        else: t.commit=None; S["c_broken_hit"]=S.get("c_broken_hit",0)+1
    if r==df: S["pc"]+=1
    sb = a.fam=="short_blade"
    ow = 7 if (sb and "crit7" in SB_OPT) else 10
    if r>=df+ow: S["oc"]+=1
    crit = r==df or r>=df+ow
    t.last_ow = r>=df+ow
    dmg=max(1,d(a.die)+a.dmg+(COMMIT_DMG if committed else 0))
    if MOMENTUM and MOM_MODE == "legacy" and "crush" in a.mkit and a.mom>0 and (not MOM_CRUSH_GUARD or (t.g>0 and not t.exp)):
        keep=MOM_RA_COST if "relentless" in a.mkit else 0
        if COMMIT_MOM and COMMIT_RESERVE and not committed: keep=max(keep,COMMIT_MOM)      # save Momentum for the next Committed Strike
        if _doctrine(a): keep=max(keep, 99 if a.mpolicy=="hold" else 2)
        n=min(a.mom-keep,MOM_CRUSH_MAX)
        if n>0: a.mom-=n; dmg+=n; S["m_crush"]=S.get("m_crush",0)+n
    hp0=t.hp
    prone_before = t.prone
    crest_bonus = a.overwhelm_guard if _current_momentum() and a._momentum_turn else 0
    if crest_bonus:
        a.overwhelm_guard = 0
    if t.exp:                                   # Exposed: this hit ignores Guard and hits HP
        t.exp=False; S["exp_hp"]+=dmg; hp_hit(t,dmg)
    elif sb and "helpless" in SB_OPT and (t.prone or t.grab or t.ff):
        hp_hit(t,dmg)
    elif t.g>0:
        g0=t.g
        red=0 if (sb and "ignore_gr" in SB_OPT) else max(0,t.gr-1) if (sb and "gr_minus1" in SB_OPT) else t.gr
        if MOMENTUM and a.rng and a.cat=="bow" and _doctrine(a)=="ironstring" and hold2(a) and "bodkin" not in IRON_OFF: red=max(0,red-1)   # Ironstring Hold II: Bodkin
        if t.ward and t.react and not t.ff and not (committed and COMMIT_UNWARDED):
            if t.block and BLOCK_MODE=="guard": red+=t.block; t.react=False
            elif t.parry and not a.rng and not (LIGHT_NOPARRY and a.cat=="finesse" and a.harry) and not (t.held and (CLINCH_ALL and t.held is a or (_doctrine(t.held)=="brawler" and t.held.mom>=2))):
                red+=t.parry; t.react=False
                if _doctrine(t)=="bulwark": dgain(t,1,S)
        if MOMENTUM and _doctrine(t)=="bulwark" and t.mom>=2: red+=1                 # Bulwark Hold I: Iron Hide
        hb=((HARRY_LIGHT if (HARRY_LIGHT is not None and a.cat=="finesse") else HARRY) if a.harry else 0)
        if MOMENTUM and _doctrine(a)=="breaker" and not BRK_V2 and (a.harry or BRK_ALWAYS) and a.mom>=2: hb+=1      # old Breaker Hold I: Hammerfall
        wl=[w for w in a.side if w is not a and _doctrine(w)=="warlord" and not w.down and w.mom>=2 and t in w.hit_round] if MOMENTUM else []
        if WHEEL and WHEEL_GUARD_DR and getattr(t,"stance",None)=="guard" and not committed: red+=WHEEL_GUARD_DR   # wheel: Guard stance soaks
        gdmg=max(1,dmg+hb+(1 if wl else 0)-red)                                    # Warlord Hold I: Press
        over=gdmg-t.g
        if _current_momentum():
            # Guard-only spending cannot change ordinary Committed/other HP overflow.
            gdmg += crest_bonus
            if "crush" in a.mkit and a.mpolicy == "spend" and a.mom > 0 and gdmg < t.g:
                reserve = MOM_RA_COST if MOM_RELENTLESS_PATH and "relentless" in a.mkit else 0
                if COMMIT_MOM and COMMIT_RESERVE and not committed:
                    reserve = max(reserve, COMMIT_MOM)
                if a.mom > reserve:
                    a.mom -= 1
                    gdmg += 1
                    S["m_crush"] = S.get("m_crush", 0) + 1
            if MOM_SHOULDER and "shoulder" in t.mkit and t.mpolicy == "spend" and t.mom > 0 and 0 < gdmg <= t.g:
                t.mom -= 1
                gdmg -= 1
                S["m_shoulder"] = S.get("m_shoulder", 0) + 1
        t.g=max(0,t.g-gdmg)
        if t.g==0 and S["brk"] is None: S["brk"]=S["rnd"]
        brk=False
        if MOMENTUM and _doctrine(a)=="breaker" and not BRK_V2 and over>0 and a.mom>=3 and a.mpolicy=="spend" and not committed:
            a.mom-=3; brk=True; S["m_breaker"]=S.get("m_breaker",0)+1               # Breaker Release
        if over>0 and a.fd is not None: brk=True                                 # Ironstring Full Draw: overflow carries
        a.broke = t.g==0 and g0>0
        counter = WHEEL and WHEEL_COUNTER_CARRY and t.commit is not None and not committed     # wheel: a hit mid-wind-up carries into HP
        if ((committed and COMMIT_CARRY) or brk or counter) and over>0:
            hp_hit(t,over)
        if MOMENTUM and _doctrine(a)=="breaker":
            dgain(a,2 if t.g==0 else 1,S)
            if t.g==0 and hold2(a): t.sund=min(6,t.sund+2); t.g=min(t.g,t.gmax-t.sund)  # Breaker Hold II: Sundering
            if BRK_V2 and t.g==0 and g0>0 and a.mom>=2: t.shattered=True; S["m_shattered"]=S.get("m_shattered",0)+1   # Hold I: Shattered (no Rally)
        if MOMENTUM and BRK_V2 and _doctrine(a)=="breaker" and a.mpolicy=="spend" and a.mom>=4 and not t.down and not t.noward:
            a.mom-=2; t.noward=True; S["m_ruin"]=S.get("m_ruin",0)+1                   # Release: Ruin (target can't Ward next turn)
    else:
        hp_hit(t,dmg)
        if MOMENTUM and (BRK_HP or BRK_V2) and _doctrine(a)=="breaker": dgain(a,1,S)          # test: Breaker also gains from hits on a broken Guard
    if sb and "hp_bleed" in SB_OPT and t.hp<hp0 and not t.down: t.bleed=min(3,t.bleed+1)
    if MOMENTUM and _doctrine(a)=="brawler" and a.cat=="unarmed": dgain(a,1,S)     # Brawler: unarmed hit
    if MOMENTUM:
        for w in a.side:
            if w is not a and _doctrine(w)=="warlord" and t in w.hit_round:
                dgain(w,2 if (t.hp<=0 and hp0>0) else 1,S)
        if DOC_V2 and _doctrine(a)=="warlord" and any(x is not a and t in x.hit_round for x in a.side): dgain(a,1,S)
        a.hit_round.add(t)
    if MOMENTUM and MOM_MODE == "legacy" and a.mmax>0 and not _doctrine(a):
        g=1
        # "bloody a creature" gain cut 2026-10-17
        if t.hp<=0 and hp0>0: g=2
        a.mgain=max(a.mgain,g)
    if crit and CRIT and not t.down: apply_crit(a,t,S)
    elif TEMPO and CRIT and "coda" in a.kit and a.tempo>=CODA_COST and not t.down: tspend(a,CODA_COST,S,"coda"); apply_crit(a,t,S)
    if _current_momentum():
        triggers = ["hit"]
        if hp0 > 0 >= t.hp:
            triggers.append("drop")
        if t.prone and not prone_before:
            triggers.append("prone")
        _momentum_event(a, S, *triggers)
        if MOVE and not a.rng:
            _current_drive(a, t, S)
VAL=None
# Focus steering (Established direction; details PROPOSED 2026-10-17): after seeing your attack roll, spend Focus
# to move the result 1 per point toward a critical result. FOCUS: "none" | "hits" (only a roll that already hits
# may be steered) | "misses" (a near miss may be steered up to exactly Defense: a hit and a Precision crit).
# FOCUS_MAX = most points spent on one attack. Pool = Acuity tens digit (PROPOSED), morning d100 <= Acuity regains 1.
FOCUS="misses"; FOCUS_MAX=1; FOCUS_STEP=1   # PROPOSED 2026-10-17 recommendation
SB_OPT={"ignore_gr"}   # Established 2026-10-17: the Misericorde rule (short blades ignore armor GR). Test options: "hp_bleed","gr_minus1","crit7","helpless"
def crit_value(fx,a,t):
    allies=a.allies_alive
    return {"bleed":3 if t.bleed<3 else 0,"exposed":3 if allies else 0.5,"stagger":2 if allies else 0.5,
            "flatfoot":1.5 if allies else 0.3,"sunder":2 if t.sund<6 else 0,"prone":2.2,
            "grab":1 if t.dodge else 0.1,"impale":0.4,"slow":0.3}[fx]
def shake_worth(fx,a,t):
    others=any(x is not a and not x.down for x in a.side)
    if MOVE and fx in ("impale","slow"): return (not t.ranged) and abs(a.pos-t.pos)>t.reach
    if fx=="exposed": return True
    if fx in ("stagger","flatfoot"): return others
    return False
def apply_crit(a,t,S):
    q=a.quality
    if q=="crude": return
    p,f=CRITFX[a.fam]
    if q=="common": fxs=[p]
    elif q=="fine": fxs=[max((p,f),key=lambda x:crit_value(x,a,t))]
    else: fxs=[p,f]
    for fx in fxs:
        if MOVE and fx=="prone" and MOMENTUM and _doctrine(t)=="vanguard" and t.mom>=2: S["m_immovable"]=S.get("m_immovable",0)+1; continue   # Vanguard Hold I
        if TEMPO and fx in ("prone","grab") and "plie" in t.kit and t.tempo>=1 and not t.plie_used:
            tspend(t,1,S,"plie"); t.plie_used=True; continue
        S["fx_"+fx]=S.get("fx_"+fx,0)+1
        if SHAKE and fx in SHAKEABLE and (t.react or not SHAKE_REACT) and not t.standing and t.spare_grit()>0 and shake_worth(fx,a,t):
            t.grit-=1; t.spent+=1; t.react=t.react and not SHAKE_REACT; t.shakes+=1; S["shake"]=S.get("shake",0)+1; continue
        if fx=="bleed": t.bleed=min(3,t.bleed+1)
        elif fx=="exposed": t.exp=True
        elif fx=="stagger": t.stag=True
        elif fx=="flatfoot": t.ff=True
        elif fx=="prone": t.prone=True
        elif fx=="grab":
            t.grab=True
            if TEMPO_PIN: t.tempo=0
        elif fx=="impale": t.imp=True
        elif fx=="slow": t.slow=True
        elif fx=="sunder":
            t.sund=min(6,t.sund+2); t.g=min(t.g,t.gmax-t.sund)
BLEED_BREAKS=False  # Established text: only a HIT that damages HP breaks a Committed action; Bleeding is not a hit (True = test variant)
def hp_hit(t,dmg,breaks=True,hit=True):
    was=t.hp; t.hp-=dmg
    threshold = dmg - t.wt if hit and dmg >= t.wt else None
    zero = -t.hp if was > 0 >= t.hp else None
    if GRAPPLE and hit and t.grabbing and dmg>0:                      # Holding on: Fortitude save, DC 10 + HP damage
        if d(20)+min(7,mod(t.A["Might"])+mod(t.A["Vigor"])) < 10+dmg: release(t)
    if threshold is not None: t.inj_thr+=1; t.inj_sizes.append(threshold); t.thr_sizes.append(threshold)
    if zero is not None:
        if GRAPPLE:
            if t.grabbing: release(t)
            if t.held: release(t.held)
        t.tempo=0; t.mom=0
        t.crested=False; t.overwhelm_guard=0
        t.inj_zero+=1; t.inj_sizes.append(zero)          # Injury: reaching 0 HP (overkill recorded)
        t.fell_at=CUR_RND; t.fall_ow=t.last_ow and hit; t.overkill=zero
    if APPLY_COMBAT_INJURIES:
        _apply_hit_injuries(t, threshold, zero)
    if breaks: t.pending=False; t.commit=None
    if t.hp<=0 and not t.standing:
        if STAND and t.grit>0 and (STAND_CAP is None or t.stands<STAND_CAP):
            t.grit-=1; t.spent+=1; t.stands+=1; t.standing=True
        else: t.down=True
def choose(c,t):
    if 0<t.g<=6: return "harry"
    if c.g<=5: return "ward"
    return random.choice(("harry","ward"))
# Tempo (PROPOSED baseline 2026-10-17). Beats: +1 on your turn if you attack and can move (not Grabbed or Impaled),
# +1 the first time each round a melee attack against you misses (max 2 per round). Ebb: end of your turn, -1 if you
# gained none this round; lose all at 0 HP. Max = Poise mod + 3. Kit uses modeled: offbeat (1, Flat-Foot your target
# before attacking), coda (3, a hit applies your weapon's crit condition), pirouette (2, Dodge without having Warded),
# plie (1, once per round, ignore Prone or Grabbed), enavant (2, act first this round). Movement-only uses aren't modeled.
# Momentum. Keep MOMENTUM as the master experiment switch. Legacy reproduces the older gain timing and spending.
MOMENTUM=False
MOM_MODE = "current"  # Established 2026-10-21 per review brief; "legacy" selects the 2026-10-17 model.
MOM_LEGACY_DOCTRINES = False  # Established 2026-10-21 dissolution; True restores Doctrines in legacy mode only.
MOM_SHOULDER = True  # Established 2026-10-21; opt into defensive spending with mkit=("shoulder",).
MOM_CREST = True  # Established 2026-10-21; includes Crest decay and the Overwhelm Release.
MOM_EXTENDED_TRIGGERS = False  # test option: grapple, Prone and shove all award 1. Since 2026-12-07 grapple and Prone are Path gain-trigger abilities, not universal.
MOM_SHOVE_TRIGGER = False  # Established 2026-12-07: shove is on the universal gain list (hit 1, shove 1, drop 2). False reproduces pre-2026-12-07 runs.
MOM_RELENTLESS_PATH = False  # Established 2026-10-21 Path-only, once per turn. Old cost/action are test placeholders.
MOM_DRIVE_POLICY = None  # test option 2026-12-07; optional callable(attacker, target, stats) -> Momentum to spend.


def _current_momentum():
    return MOMENTUM and MOM_MODE == "current"


def _doctrine(c):
    return c.doctrine if MOM_MODE == "legacy" and MOM_LEGACY_DOCTRINES else None


def _momentum_event(c, S, *triggers):
    if not _current_momentum() or c.down or c.hp <= 0:
        return 0
    awards = {"hit": 1, "drop": 2}
    if MOM_EXTENDED_TRIGGERS:
        awards.update(grapple=1, prone=1, shove=1)
    if MOM_SHOVE_TRIGGER:
        awards["shove"] = 1
    points = [awards[trigger] for trigger in dict.fromkeys(triggers) if trigger in awards]
    gained = min(sum(points[:2]), 3 - c._momentum_gained, c.mmax - c.mom)
    if gained > 0:
        c._momentum_gained += gained
        c.mom += gained
        S["m_gain"] = S.get("m_gain", 0) + gained
        return gained
    return 0


def momentum_shove(c, S, *, success, knocked_prone=False):
    """Record an externally resolved shove for the optional trigger test."""
    if not (_current_momentum() and (MOM_EXTENDED_TRIGGERS or MOM_SHOVE_TRIGGER)):
        return 0
    if c._momentum_turn:
        c.m_attempt = True
    if not success:
        return 0
    return _momentum_event(c, S, "shove", "prone") if knocked_prone else _momentum_event(c, S, "shove")


def overwhelm(c, S, choices):
    """Spend all Momentum above 2. Choose 'hit' or 'guard' per complete pair."""
    if not (_current_momentum() and MOM_CREST and c.crested and c._momentum_turn and c.hp > 0):
        return 0
    spend = c.mom - 2
    if spend <= 0:
        return 0
    choices = tuple(choices)
    if len(choices) != spend // 2 or any(choice not in ("hit", "guard") for choice in choices):
        raise ValueError("Overwhelm requires one 'hit' or 'guard' choice per 2 Momentum spent")
    c.mom = 2
    c.crested = False
    c.g += min(choices.count("guard"), max(0, c.gmax - c.sund - c.g))
    c.overwhelm_guard += choices.count("hit")
    S["m_overwhelm"] = S.get("m_overwhelm", 0) + 1
    return spend


def _momentum_start(c, S, *, attempted=False):
    if not _current_momentum():
        return
    c._momentum_turn = True
    c.m_attempt = attempted
    if not (MOM_CREST and c.crested and c.mom >= 4 and "overwhelm" in c.mkit and c.mpolicy == "spend" and c.hp > 0):
        return
    pairs = (c.mom - 2) // 2
    policy = getattr(c, "overwhelm_policy", None)
    if policy is None:
        recovery = min(pairs, max(0, c.gmax - c.sund - c.g))
        choices = ["guard"] * recovery + ["hit"] * (pairs - recovery)
    else:
        choices = policy(c, pairs)
    overwhelm(c, S, choices)


def _momentum_end(c):
    if not (_current_momentum() and c._momentum_turn):
        return
    c._momentum_turn = False
    c.overwhelm_guard = 0
    if c.down or c.hp <= 0:
        c.mom = 0
        c.crested = False
        return
    if not c.m_attempt:
        c.mom = max(0, c.mom - 1)
    at_crest = MOM_CREST and c.mmax > 0 and c.mom == c.mmax
    if at_crest and c.crested:
        c.mom = min(2, c.mmax)
        at_crest = False
    c.crested = at_crest


def _momentum_finish(allc):
    if _current_momentum():
        for c in allc:
            c.mom = 0
            c.crested = False
            c.overwhelm_guard = 0
            c._momentum_turn = False


def _relentless(c):
    return MOMENTUM and "relentless" in c.mkit and c.mom >= MOM_RA_COST and not c.down and (MOM_MODE == "legacy" or MOM_RELENTLESS_PATH)


def _prototype_relentless(c, foes, S):
    if not _relentless(c):
        return
    target = min((f for f in foes if not f.down), key=lambda f: (f.g, f.hp), default=None)
    if target is None:
        return
    c.mom -= MOM_RA_COST
    S["m_relentless"] = S.get("m_relentless", 0) + 1
    if MOM_RA_MINOR:
        c.ward = c.harry = c.react = False
    attack(c, target, S)


BRK_ALWAYS=False; BRK_HP=False; DOC_START=0; BRK_V2=True   # reworked Breaker adopted into the draft 2026-10-18
DOC_V2=True   # Established 2026-10-18: Bulwark also gains by ending its turn Warded; Warlord also gains by hitting a foe an ally hit this round
MOM_POOL="tens2"   # Established 2026-10-18: max Momentum = Might tens digit - 2
# Doctrines (PROPOSED details): breaker, bulwark, warlord modeled. Doctrine users gain only from Doctrine triggers,
# once per round (the best event counts). Hold I at 2 Momentum; Hold II at 4 and Might 70.
def dgain(c,v,S):
    if not MOMENTUM or not _doctrine(c) or c.down or v<=c.m_rgain: return
    add=v-c.m_rgain; c.m_rgain=v; c.mom=min(c.mmax,c.mom+add); S["m_gain_"+_doctrine(c)]=S.get("m_gain_"+_doctrine(c),0)+add
def hold2(c): return c.mom>=4 and c.might>=70
MOM_CRUSH_GUARD=True; MOM_CRUSH_MAX=1        # legacy switches; current Crushing Blows is 1 per attack and Guard only.
MOM_RA_MINOR=True; MOM_RA_COST=2            # pre-existing Relentless Advance test parameters; no new Path values adopted.
FLOW=()   # test option: Defense +1 per threshold of Tempo held, light or no armor (e.g. (3,) or (2,4))
TEMPO=False; TEMPO_PIN=False; TEMPO_START=1; CODA_COST=2   # First Position and Flourish cost 2 Established 2026-10-17
def tgain(c,S,kind):
    if c.tempo<c.tmax: c.tempo+=1; S["t_gain"]=S.get("t_gain",0)+1
    if kind=="on": c.t_on=True
    else: c.t_off=True
def tspend(c,n,S,use):
    c.tempo-=n; S["t_"+use]=S.get("t_"+use,0)+1
# Wrestle (Established 2026-10-18; numbers Draft). Grab/Pin = unarmed-pair attack vs Defense (Dodge and Shield Block apply).
# Wrestle DC = 10 + Might mod + Poise mod (cap 7). Escape (Major): Footing or Reflex save vs that DC. Grabbing: attack only
# with the off hand (OFFHAND_PEN, not yet set). Holding on: Fortitude save DC 10 + HP damage when the grabber is hit.
GRAPPLE=False; OFFHAND_PEN=0; PIN=False; ESCAPE_GRABBED=False; PIN_SHORT=False; GRAB_STRIKE=False; CLINCH_ALL=False; PIN_NOREPEAT=True   # 2026-10-18: Pin and strike-grab are ability unlocks, not base Wrestle; Pin can't repeat on consecutive turns
def wdc(c): return 10+min(7,mod(c.A["Might"])+mod(c.A["Poise"]))
def release(g):
    t=g.grabbing
    if t: t.held=None; t.restrained=False
    g.grabbing=None
def wrestle_roll(a,t,S):
    df=t.df-(2 if t.stag else 0)-(2 if t.prone else 0)-(2 if t.restrained else 0)
    canreact = t.ward and t.react and not t.ff
    if canreact and t.block: df+=BLOCK_DEF; t.react=False
    elif canreact and t.dodge and not t.prone and not t.grab and not t.held: df+=2+t.ward_def; t.react=False
    atk=min(7,max(mod(a.A["Might"]),mod(a.A["Poise"]))+max(mod(a.A["Acuity"]),mod(a.A["Vigor"])))
    r=d(20)+atk-(2 if a.restrained else 0); S["w_att"]=S.get("w_att",0)+1; a.attacked=True
    return r>=df
def grapple_turn(c,t,S):
    if c.grabbing and c.grabbing.down: release(c)
    if not c.grabbing:
        if _current_momentum() and MOM_EXTENDED_TRIGGERS and c._momentum_turn:
            c.m_attempt = True
        if c.held: release(c.held)
        if GRAB_STRIKE:
            h0=S["hit"]; attack(c,t,S); ok = S["hit"]>h0 and not t.down
        else: ok=wrestle_roll(c,t,S)
        if ok:
            if c.grabbing: release(c)
            if t.grabbing: release(t)
            if t.held: release(t.held)
            c.grabbing=t; t.held=c; S["w_grab"]=S.get("w_grab",0)+1
            if _doctrine(c)=="brawler": dgain(c,1,S)
            elif _current_momentum(): _momentum_event(c,S,"grapple")
            elif MOMENTUM: c.mgain=max(c.mgain,1)
        return
    t=c.grabbing
    if MOMENTUM and _doctrine(c)=="brawler" and c.mom>=4 and not t.prone and c.mpolicy=="spend":
        c.mom-=2; t.prone=True; S["w_slam"]=S.get("w_slam",0)+1                # Slam: Prone and stays Grabbed
    if PIN and not t.restrained and (c.style_pin if hasattr(c,"style_pin") else True) and not (PIN_NOREPEAT and getattr(c,"pinned_last",False)):
        c.pinned_last=True
        if wrestle_roll(c,t,S): t.restrained=True; t.pin_left=(2 if PIN_SHORT else 99); S["w_pin"]=S.get("w_pin",0)+1
        return
    c.pinned_last=False
    attack(c,t,S)                                                             # off-hand attack
    if _doctrine(c)=="brawler" and c.attacked: pass
def escape(c,S):
    g=c.held
    fo=min(7,mod(c.A["Might"])+mod(c.A["Poise"])); rf=min(7,mod(c.A["Poise"])+mod(c.A["Acuity"]))
    S["w_esc_try"]=S.get("w_esc_try",0)+1
    if d(20)+max(fo,rf)>=wdc(g):
        S["w_esc"]=S.get("w_esc",0)+1
        if c.restrained: c.restrained=False
        else: release(g)
# Shove (Established 2026-12-07). Wrestle (Major). Basic Shove: no attack roll; the target makes a Footing save
# (d20 + Might mod + Poise mod, cap 7) against the shover's Wrestle DC; Dodge and Shield Block don't apply.
# Abilities ("shove_atk" in kit) let a Shove be an unarmed attack against Defense instead (Dodge and Shield Block apply);
# such a fighter picks the likelier method each time. On success: push 5 ft or knock Prone (shover's choice).
# Sim AI ("shove" in kit, SHOVE_AI on, fight_pos only): shove to push a foe out of reach of its pending Committed Strike,
# or to knock it Prone when an ally who hasn't acted this round can reach it. Size and attack-roll Shove crits aren't modeled.
SHOVE_AI=False
def footing(c): return min(7, mod(c.A["Might"])+mod(c.A["Poise"]))
def _shove_odds(c,t):
    p_save = max(0, min(20, 21-(wdc(c)-footing(t))))/20
    basic = 1-p_save
    df = t.df-(2 if t.stag else 0)-(2 if t.prone else 0)-(2 if t.restrained else 0)
    if t.ward and t.react and not t.ff: df += BLOCK_DEF if t.block else (2+t.ward_def if (t.dodge and not t.prone and not t.grab and not t.held) else 0)
    atk = min(7, max(mod(c.A["Might"]), mod(c.A["Poise"]))+max(mod(c.A["Acuity"]), mod(c.A["Vigor"])))
    attack_p = max(0, min(20, 21-(df-atk)))/20
    return basic, attack_p
def shove_wanted(c,t,foes):
    if t.down or dist(c,t)>c.reach: return None
    if t.commit is not None:
        ct = t.commit[0]
        if ct is not None and not ct.down and dist(t,ct)<=t.reach:
            d_after = abs(t.pos+(5 if t.pos>c.pos else -5 if t.pos<c.pos else 5*t.back)-ct.pos)
            if d_after>t.reach: return "push"
    if not t.prone and any(x is not c and not x.down and not x.acted and dist(x,t)<=x.reach for x in c.side): return "prone"
    return None
def do_shove(c,t,S,effect):
    if _current_momentum() and (MOM_EXTENDED_TRIGGERS or MOM_SHOVE_TRIGGER): c.m_attempt=True
    basic, attack_p = _shove_odds(c,t)
    use_attack = "shove_atk" in c.kit and attack_p>basic
    S["shove_try"]=S.get("shove_try",0)+1; S["shove_atk" if use_attack else "shove_save"]=S.get("shove_atk" if use_attack else "shove_save",0)+1
    if use_attack: ok = wrestle_roll(c,t,S)
    else:
        c.attacked=True; ok = d(20)+footing(t) < wdc(c)
    if not ok: return False
    S["shove_ok"]=S.get("shove_ok",0)+1; S["shove_"+effect]=S.get("shove_"+effect,0)+1
    if effect=="push": push(c,t,5,S,0)
    else: t.prone=True
    if _current_momentum(): _momentum_event(c,S,"shove")
    return True
# Medical decision policy for simulated fighters (test option 2026-12-08; not a rule). "legacy" reproduces all
# earlier results: bind Bleeding with a bandage (Major action) when Bleeding >= 2 or HP <= 2 x Bleeding + 2.
# "never": never bind in combat (Bleeding still ends at the next Brief Rest). Non-legacy policies also let a
# bleeding fighter Endure whenever it isn't binding (legacy: only once it has no bandage).
# "threat": bind only when Bleeding alone would drop you to 0 HP within your next two turns (HP <= 2 x Bleeding),
# or, in positional fights, when no living foe can reach you this round. Otherwise keep fighting.
MED_POLICY="legacy"
def _needs_bind(c, foes=None):
    if not (c.bleed>0 and c.band>0): return False
    if MED_POLICY=="legacy": return c.bleed>=2 or c.hp<=2*c.bleed+2
    if MED_POLICY=="threat":
        if c.hp<=2*c.bleed: return True
        return bool(MOVE and foes) and all(dist(c,f)>speed_now(f)+f.reach for f in foes if not f.down)
    if MED_POLICY=="never": return False
    raise ValueError("MED_POLICY must be 'legacy', 'threat' or 'never'")
def _endure_wanted(c):
    """Grit Endure against Bleeding (called only when Bleeding, not Enduring, with spare Grit). Legacy: only with no
    bandage left. Other policies: whenever the fighter isn't going to bind it."""
    if MED_POLICY=="legacy": return c.bleed>=2 and c.band==0 or c.hp<=3*c.bleed
    return c.bleed>=2 and not _needs_bind(c) or c.hp<=3*c.bleed
CUR_RND=0
STABILIZE=False   # expedition sims: a standing ally with a bandage may bandage a fallen ally (Use an Item, Major) when the side isn't outnumbered
def fight(s1,s2,maxr=60):
    global CUR_RND
    CUR_RND = 0
    allc=s1+s2
    for c in allc: c.reset()
    for c in s1: c.side=s1
    for c in s2: c.side=s2
    S=dict(att=0,hit=0,pc=0,oc=0,brk=None,rnd=0,exp_hp=0,bleed_hp=0,bandaged=0)
    while S["rnd"]<maxr:
        if _expedition_stop(s1, s2, S):
            break
        S["rnd"]+=1; CUR_RND=S["rnd"]
        if _current_momentum():
            for c in allc:
                c._momentum_gained = 0
        for c in allc:
            c.t_on=False; c.t_off=False; c.plie_used=False; c._ea=False; c.m_rgain=0; c.hit_round=set()
            if TEMPO and "enavant" in c.kit and not c.down and c.tempo>=2 and c.tempo>=c.tmax-1:
                tspend(c,2,S,"enavant"); c._ea=True
        for c in sorted(allc,key=lambda c:(100 if c._ea else 0)+d(20)+c.init+random.random(),reverse=True):
            if c.down: continue
            foes=[f for f in (s2 if c in s1 else s1) if not f.down]
            if not foes: break
            standing_at_start = c.standing
            c.react=True; c.ward=False; c.attacked=False; c.mgain=0
            c.side=(s1 if c in s1 else s2)
            c.allies_alive=any(x is not c and not x.down for x in c.side)
            if ENDURE and c.bleed and not c.endure and c.spare_grit()>0 and _endure_wanted(c):
                c.grit-=1; c.spent+=1; c.endure=ENDURE_TICKS; c.endures+=1; S["endure"]=S.get("endure",0)+1
            if c.prone and not c.held: c.prone=False                      # stands up (half Speed; movement not modeled)
            if c.pending: c.pending=False; c.g=min(c.gmax-c.sund,c.g+RALLY)
            _momentum_start(c, S)
            if c.commit is not None:                      # Committed Strike resolves first
                ct,ch=c.commit; c.commit=None
                if not ct.down: c.harry=ch; attack(c,ct,S,committed=True)
                foes=[f for f in (s2 if c in s1 else s1) if not f.down]
                if not foes:
                    _momentum_end(c)
                    break
            c.harry=False
            t=min(foes,key=lambda f:(f.g,f.hp))
            if GRAPPLE and c.held and not c.held.down: t=c.held
            threatened=any(f.commit and f.commit[0] is c for f in foes)
            m="ward" if threatened else choose(c,t); c.ward=(m=="ward"); c.harry=(m=="harry")
            if LIGHT_BOTH and c.cat=="finesse" and c.ward: c.harry=True    # test: light blades press while guarding
            if c.noward: c.ward=False; c.react=False; c.noward=False; S["m_ruin_bite"]=S.get("m_ruin_bite",0)+1
            if c.dazed_start and S["rnd"]==1: c.ward=False; c.harry=False; c.react=False   # Concussed: Dazed in round 1
            smart_ok = (COMMIT_POLICY=="always") or (0<t.g<=c.die//2+1+c.dmg+(HARRY if c.harry else 0)+2)
            wants_commit = smart_ok and not getattr(c,"nocommit",False) and (COMMIT=="all" or (COMMIT=="heavy" and c.cat=="heavy")) and c.g>0 and not c.standing
            fallen=[x for x in c.side if x.down and x.stab_at is None and x.fell_at is not None] if STABILIZE else []
            did_band=False
            if fallen and c.band>0 and c.g>0 and sum(not x.down for x in c.side)>=len(foes):
                x=fallen[0]; x.stab_at=CUR_RND; c.band-=1; S["stab"]=S.get("stab",0)+1; did_band=True
            if MOMENTUM and _doctrine(c)=="warlord" and c.mpolicy=="spend" and c.mom>=2+(2 if c.mom<4 else 0)*0:
                hurt=[x for x in c.side if x is not c and not x.down and x.g<=x.gmax//2]
                if hurt and c.mom>=2:
                    c.mom-=2; S["m_warcry"]=S.get("m_warcry",0)+1                       # Warlord Release: War Cry
                    for x in c.side:
                        if x is not c and not x.down: x.g=min(x.gmax-x.sund,x.g+2)
            needs_bind = _needs_bind(c)
            if did_band: pass
            elif c.g==0 and c.grit>0 and not c.standing and not c.shattered and (RALLY_CAP is None or c.rallies<RALLY_CAP):
                c.grit-=1; c.spent+=1; c.rallies+=1; c.pending=True
            elif needs_bind:
                c.band-=1; c.bleed=0; S["bandaged"]+=1
            elif GRAPPLE and c.held and ((c.restrained and not PIN_SHORT) or ESCAPE_GRABBED):
                escape(c,S)
            elif GRAPPLE and c.style=="grappler":
                grapple_turn(c,t,S)
            elif wants_commit:
                c.commit=(t,c.harry)
                if _current_momentum(): c.m_attempt = True
                if COMMIT_NO_REACT: c.ward=False; c.react=False
            else:
                if TEMPO and "offbeat" in c.kit and t.ward and t.react and not t.ff:
                    reserve=CODA_COST if "coda" in c.kit else 2 if "pirouette" in c.kit else 0
                    if c.tempo>=reserve+1: tspend(c,1,S,"offbeat"); t.ff=True
                attack(c,t,S)
                if _relentless(c):
                    foes2=[f for f in foes if not f.down]
                    if foes2:
                        c.mom-=MOM_RA_COST; S["m_relentless"]=S.get("m_relentless",0)+1
                        if MOM_RA_MINOR: c.ward=False; c.harry=False; c.react=False
                        attack(c,min(foes2,key=lambda f:(f.g,f.hp)),S)
            if MOMENTUM and _doctrine(c):
                if DOC_V2 and _doctrine(c)=="bulwark" and c.ward: dgain(c,1,S)
                attempted=c.attacked or (_doctrine(c)=="bulwark" and c.ward)
                if not attempted and c.m_rgain==0: c.mom=max(0,c.mom-1)
            elif MOMENTUM and MOM_MODE == "legacy" and c.mmax>0:
                if c.mgain: c.mom=min(c.mmax,c.mom+c.mgain); S["m_gain"]=S.get("m_gain",0)+c.mgain
                elif not c.attacked: c.mom=max(0,c.mom-1)
            if TEMPO and c.tmax>0 and c.attacked and not c.grab and not c.imp and not c.t_on and not c.down: tgain(c,S,"on")
            if TEMPO and not (c.t_on or c.t_off) and c.tempo>0: c.tempo-=1
            if c.endure: c.endure-=1; endured=True
            else: endured=False
            if c.bleed and not c.down and not endured:    # Bleeding: end of your turn, bypasses Guard
                S["bleed_hp"]+=c.bleed; was=c.standing; hp_hit(c,c.bleed,breaks=BLEED_BREAKS,hit=False)
                if was: c.standing=True
            if GRAPPLE and c.held and _doctrine(c.held)=="brawler" and not c.down: dgain(c.held,1,S)   # Brawler: kept it Grabbed all turn
            if GRAPPLE and PIN_SHORT and c.restrained:
                c.pin_left-=1
                if c.pin_left<=0: c.restrained=False
            c.stag=False; c.ff=False; c.grab=False; c.exp=False; c.imp=False; c.shattered=False   # crit conditions end at the end of the target's turn
            _record_full_turn(c)
            if standing_at_start and c.standing: c.standing=False; c.down=True
            _momentum_end(c)
        if not(any(not c.down for c in s1) and any(not c.down for c in s2)): break
    _momentum_finish(allc)
    return any(not c.down for c in s1), S

# ======================= Movement and range (sim model, PROPOSED 2026-10-18) =======================
# One-dimensional battlefield: side 1 starts at 0 ft, side 2 at START_DIST ft. Positions are in feet; creatures don't
# block each other (a 2-D field lets you step around), so Croisé, Promenade, Breach and creature collisions aren't modeled.
# Rules used (Established unless noted): Move = Speed (30); Sprint (Major) = Speed again, not while Grabbed/Prone/legs-
# injured; Prone: stand costs half Speed, -2 Def vs melee, +2 vs ranged, -2 to its attacks; Slowed: Speed halved;
# Impaled/Grabbed: Speed 0; nothing stops leaving an engagement; Committed Strike: if the target has left reach, strike
# another foe in reach, else it fizzles. Parry is melee only. PLACEHOLDERS: longbow d8, javelin d6 (spear family),
# javelin range 60 ft, no range penalties, no penalty for shooting in melee (RANGED_ENGAGED_PEN tests one),
# Juggernaut's undefined "Charge" = move up to your Speed again and make a melee attack.
START_DIST=60; WALLS=None          # WALLS=(lo,hi) puts walls at those positions (Driving Strike collisions)
COMMIT_FOLLOW=0                    # test: a resolving Committed Strike may first move up to N ft to reach its target
STEP_OUT=True                      # simulated players step out of reach of a Committed Strike aimed at them
COMMIT_AWARE=True                  # with STEP_OUT: simulated players commit only when the target can't step away first
                                   # (it has already acted this round, or its Speed is 0)
VG_FARM=True                       # simulated Vanguards back off 10 ft and re-close to trigger "move 10+ ft toward a foe and attack"
JAV_RANGE=60
IRON_OFF=set()                     # test: switch off Ironstring pieces ("pin","fulldraw","drawweight","bodkin")
HURL_MELEE=False                    # test: Hurlers also throw at an adjacent foe while they have javelins
PUSH_AWARE=False                   # test: simulated players don't commit against a foe who can push them out of reach
TEMPO_RANGED_BEAT=True             # current draft: any attack with movement earns the on-turn beat; False = only a melee attack does
DS_OPEN=True                       # Driving Strike in the open: 1 Momentum to push a foe out of reach and break its Committed Strike
def dist(a,b): return abs(a.pos-b.pos)
def speed_now(c):
    if c.held or c.grab or c.imp or c.down: return 0
    sp=c.speed+(10 if c.fleet>0 else 0)+(5 if (MOMENTUM and _doctrine(c)=="vanguard" and hold2(c)) else 0)
    if c.slow: sp=sp//2//5*5
    return sp
def _clamp(x): return max(WALLS[0],min(WALLS[1],x)) if WALLS else x
def approach(c,t,budget,stop=None):
    stop=c.reach if stop is None else stop
    need=dist(c,t)-stop
    if need<=0 or budget<=0: return 0
    mv=min(need,budget); c.pos+= mv if t.pos>c.pos else -mv
    for f in getattr(c,"foes_ref",[]):                      # Ready: "attack the first foe that comes within my reach"
        if getattr(f,"readied",False) and not f.down and not c.down and dist(c,f)<=f.reach:
            f.readied=False; f.react=False; f.harry=False; S=c.S_ref; h0=S["hit"]; attack(f,c,S); S["ready_hit"]=S.get("ready_hit",0)+(S["hit"]>h0); S["ready"]=S.get("ready",0)+1
    return mv
COMMIT_MOM=0            # test: Committed Strike costs this much Momentum (0 = free, as Established)
COMMIT_RESERVE=True     # with COMMIT_MOM: simulated players don't spend the Momentum a Committed Strike needs on Crushing Blows
USE_READY=False         # test: fighters with ready_ai Ready an attack instead of Sprinting when they can't reach
COMMIT_NOREPEAT=False   # test: you can't declare a Committed Strike on two turns in a row
COMMIT_LEAVE="fizzle"   # current rule: a strike whose target left reach redirects or fizzles. "trigger" (proposed): leaving
                         # the reach of a creature whose Committed Strike targets you makes it resolve at once
def _leave_trigger(c):
    if COMMIT_LEAVE not in ("trigger","trigger_weak"): return    # trigger_weak: the strike lands as a plain attack (no +2, no carry)
    for f in c.foes_ref:
        if f.commit and f.commit[0] is c and not f.down and not c.down and dist(c,f)<=f.reach:
            ct,ch=f.commit; f.commit=None; f.harry=ch; f.react=True; S=c.S_ref
            h0=S["hit"]; attack(f,c,S,committed=(COMMIT_LEAVE=="trigger")); S["c_trigger"]=S.get("c_trigger",0)+1
def retreat(c,budget):
    if budget<=0: return 0
    _leave_trigger(c)
    x=_clamp(c.pos+c.back*budget); m=abs(x-c.pos); c.pos=x; return m
def push(a,t,ft,S,gdmg):
    dirn=1 if t.pos>a.pos else -1 if t.pos<a.pos else t.back
    x=t.pos+dirn*ft; hit_wall=False
    if WALLS and (x<WALLS[0] or x>WALLS[1]): hit_wall=True; x=_clamp(x)
    t.pos=x
    if hit_wall and gdmg>0:
        t.g=max(0,t.g-gdmg); S["coll"]=S.get("coll",0)+1; S["coll_g"]=S.get("coll_g",0)+gdmg
    if t.held and dist(t,t.held)>t.held.reach: release(t.held)
    return hit_wall
def echappe(t,a,S):
    tspend(t,1,S,"echappe"); retreat(t,10)
def pas_de_deux(a,t,S):
    for x in t.side:
        if x is t or x.down or not TEMPO or "pasdedeux" not in x.kit or x.tempo<2 or dist(x,t)>10: continue
        if (t.g==0 or t.hp<=3) and x.g>=4 and x.hp>t.hp:
            tspend(x,2,S,"pasdedeux"); x.pos,t.pos=t.pos,x.pos; return x
    return t
def _wall_gap(a,t):
    if not WALLS: return None
    dirn=1 if t.pos>a.pos else -1 if t.pos<a.pos else t.back
    return (WALLS[1]-t.pos) if dirn>0 else (t.pos-WALLS[0])
def throw(c,t,S):
    sv=(c.atk,c.die,c.dmg,c.fam,c.cat); c.atk,c.die,c.dmg,c.fam,c.cat=c.t_atk,6,c.t_dmg,"spear","thrown"
    c.rng=True; c.javs-=1; S["throws"]=S.get("throws",0)+1; h0=S["hit"]
    attack(c,t,S); hit=S["hit"]>h0
    c.atk,c.die,c.dmg,c.fam,c.cat=sv; c.rng=False
    if hit and MOMENTUM and _doctrine(c)=="hurler":
        dgain(c,1,S)
        if hold2(c) and not t.down: t.stag=True; S["m_stagthrow"]=S.get("m_stagthrow",0)+1   # Hold II: Staggering Throw
    return hit
def melee_hit_followups(c,t,S,hit):
    """Legacy driving follow-ups. Current attacks resolve Driving Strike in attack()."""
    if not (hit and MOMENTUM and MOM_MODE == "legacy" and "drive" in c.mkit and not t.down and c.mom>0 and c.mpolicy=="spend"): return
    gap=_wall_gap(c,t); n=0
    if gap is not None and gap//5+1<=c.mom: n=c.mom                       # into the wall: spend everything (Guard damage = Momentum)
    elif DS_OPEN and t.commit is not None and c.mom>=1: n=1                # push it out of reach to break its Committed Strike
    if n<=0: return
    c.mom-=n; S["m_drive"]=S.get("m_drive",0)+n
    if _doctrine(t)=="vanguard" and t.mom>=2: return                          # Immovable (same size)
    coll=push(c,t,5*n,S,n)
    if coll and _doctrine(c)=="vanguard":
        dgain(c,2,S)
        if c.mom>=2 and not t.prone: c.mom-=2; t.prone=True; S["m_ram"]=S.get("m_ram",0)+1   # Release: Battering Ram


def _current_drive(c, t, S):
    if "drive" not in c.mkit or c.mpolicy != "spend" or c.mom <= 0 or t.down:
        return
    if MOM_DRIVE_POLICY is not None:
        spend = MOM_DRIVE_POLICY(c, t, S)
        if type(spend) is not int or not 0 <= spend <= c.mom:
            raise ValueError("Driving Strike policy must return an integer within available Momentum")
    else:
        gap = _wall_gap(c, t)
        if gap is not None and gap // 5 + 1 <= c.mom:
            spend = c.mom
        elif DS_OPEN and t.commit is not None:
            spend = min(c.mom, max(1, (t.reach - dist(c, t)) // 5 + 1))
        else:
            spend = 0
    if spend:
        c.mom -= spend
        S["m_drive"] = S.get("m_drive", 0) + spend
        push(c, t, 5 * spend, S, 0)


_POSITION_EVENTS = ContextVar("positional_events", default=None)


def fight_pos(s1,s2,maxr=60,*,events=None):
    """events binds an initialized live session. Omit for the original simulation."""
    global PRONE_ATK, MOVE
    old_prone, old_move = PRONE_ATK, MOVE
    token = _POSITION_EVENTS.set(events)
    PRONE_ATK=1; MOVE=True
    try:
        return _fight_pos(s1, s2, maxr)
    finally:
        _POSITION_EVENTS.reset(token)
        PRONE_ATK, MOVE = old_prone, old_move


def _fight_pos(s1, s2, maxr):
    global CUR_RND
    CUR_RND = 0
    allc=s1+s2
    events = _POSITION_EVENTS.get()
    if events is None:
        for c in allc: c.reset()
        for c in s1: c.side=s1; c.pos=0; c.back=-1
        for c in s2: c.side=s2; c.pos=START_DIST; c.back=1
    else:
        events.attach(tuple(allc))
        for c in s1: c.side=s1; c.back=-1
        for c in s2: c.side=s2; c.back=1
    S=dict(att=0,hit=0,pc=0,oc=0,brk=None,rnd=0,exp_hp=0,bleed_hp=0,bandaged=0)
    while S["rnd"]<maxr:
        if _expedition_stop(s1, s2, S):
            break
        S["rnd"]+=1; CUR_RND=S["rnd"]
        if _current_momentum():
            for c in allc:
                c._momentum_gained = 0
        for c in allc:
            c.t_on=False; c.t_off=False; c.plie_used=False; c._ea=False; c.m_rgain=0; c.hit_round=set(); c.acted=False
            if TEMPO and "enavant" in c.kit and not c.down and c.tempo>=2 and c.tempo>=c.tmax-1:
                tspend(c,2,S,"enavant"); c._ea=True
        order = sorted(allc,key=lambda c:(100 if c._ea else 0)+d(20)+c.init+random.random(),reverse=True)
        if events is not None: events.initiative(tuple(order), CUR_RND)
        for c in order:
            if c.down:
                if events is not None: events.turn_end(c, S, "skipped")
                continue
            if events is not None:
                # After the GM closes combat, retain the remaining slots in order.
                # Never grant normal enemy actions in the outside-round phase.
                if events.ended:
                    events.turn_end(c, S, "outside")
                    continue
                if events.turn_start(c, S):
                    events.turn_end(c, S, "supplied")
                    continue
            foes=[f for f in (s2 if c in s1 else s1) if not f.down]
            if not foes:
                if events is None: break
                events.encounter_boundary(S)
                if not events.ended: break
                events.turn_end(c, S, "outside")
                continue
            standing_at_start = c.standing
            c.acted=True; c.foes_ref=foes; c.S_ref=S; c.readied=False; c.shotexp=False; c.sprinted=False
            c.react=True; c.ward=False; c.attacked=False; c.mgain=0; c.moved=0; c.moved_toward=0; c.meleed=False; c.m_attempt=False
            c.allies_alive=any(x is not c and not x.down for x in c.side)
            if ENDURE and c.bleed and not c.endure and c.spare_grit()>0 and _endure_wanted(c):
                c.grit-=1; c.spent+=1; c.endure=ENDURE_TICKS; c.endures+=1; S["endure"]=S.get("endure",0)+1
            # Shake It Off at the start of the turn for Impaled / Slowed when it matters (out of reach of every foe)
            for fx,attr in (("impale","imp"),("slow","slow")):
                if getattr(c,attr) and SHAKE and not c.ranged and min(dist(c,f) for f in foes)>c.reach and c.spare_grit()>0:
                    setattr(c,attr,False); c.grit-=1; c.spent+=1; c.shakes+=1; S["shake"]=S.get("shake",0)+1
            mv=speed_now(c)
            if c.prone and not c.held: c.prone=False; mv=max(0,mv-c.speed//2); S["stand"]=S.get("stand",0)+1
            if c.pending: c.pending=False; c.g=min(c.gmax-c.sund,c.g+RALLY)
            _momentum_start(c, S)
            if c.fd is not None:                                            # Ironstring Full Draw resolves
                ft=c.fd; c.fd=None
                if not ft.down:
                    c.rng=True; c.harry=False; c.fd=ft; attack(c,ft,S,committed=True); c.fd=None; c.rng=False
                    S["m_fulldraw"]=S.get("m_fulldraw",0)+1
            if c.commit is not None:                                        # Committed Strike resolves first
                ct,ch=c.commit; c.commit=None
                if not ct.down and dist(c,ct)>c.reach and COMMIT_FOLLOW and dist(c,ct)-c.reach<=min(COMMIT_FOLLOW,mv):
                    mv-=approach(c,ct,mv)
                if ct.down or dist(c,ct)>c.reach:
                    alt=[f for f in foes if not f.down and dist(c,f)<=c.reach]
                    if alt: ct=min(alt,key=lambda f:(f.g,f.hp)); S["c_redirect"]=S.get("c_redirect",0)+1
                    else: ct=None; S["c_fizzle"]=S.get("c_fizzle",0)+1
                if ct is not None:
                    c.harry=ch; h0=S["hit"]; attack(c,ct,S,committed=True); melee_hit_followups(c,ct,S,S["hit"]>h0)
                    S["c_resolved"]=S.get("c_resolved",0)+1
                foes=[f for f in (s2 if c in s1 else s1) if not f.down]
                if not foes:
                    _momentum_end(c)
                    if events is not None:
                        events.turn_end(c, S, "native")
                        if events.ended: continue
                    break
            c.harry=False
            # ---- target choice
            if c.ranged: t=min(foes,key=lambda f:(f.g,f.hp))
            else:
                reach_now=[f for f in foes if dist(c,f)-c.reach<=mv]
                t=min(reach_now,key=lambda f:(f.g,f.hp)) if reach_now else min(foes,key=lambda f:dist(c,f))
            if GRAPPLE and c.held and not c.held.down: t=c.held
            threatened=any(f.commit and f.commit[0] is c for f in foes)
            m="ward" if threatened else choose(c,t); c.ward=(m=="ward"); c.harry=(m=="harry")
            if LIGHT_BOTH and c.cat=="finesse" and c.ward: c.harry=True
            if c.noward: c.ward=False; c.react=False; c.noward=False; S["m_ruin_bite"]=S.get("m_ruin_bite",0)+1
            if c.dazed_start and S["rnd"]==1: c.ward=False; c.harry=False; c.react=False
            needs_bind = _needs_bind(c, foes)
            melee_threat=[f for f in foes if not f.ranged]
            if c.ranged:
                # ---------------- archer
                near=min(melee_threat,key=lambda f:dist(c,f)) if melee_threat else None
                c.engaged = near is not None and dist(c,near)<=near.reach
                if c.engaged and near.down: c.engaged=False
                if c.engaged and "noward" in RANGED_ENGAGED_MODE:
                    if c.ward: c.ward=False; c.harry=True
                danger = near is not None and dist(c,near)<=speed_now(near)+near.reach
                if c.g==0 and c.grit>0 and not c.standing and not c.shattered and (RALLY_CAP is None or c.rallies<RALLY_CAP):
                    c.grit-=1; c.spent+=1; c.rallies+=1; c.pending=True
                elif needs_bind: c.band-=1; c.bleed=0; S["bandaged"]+=1
                else:
                    smart_ok = 0<t.g<=c.die//2+1+c.dmg+(HARRY if c.harry else 0)+2
                    if MOMENTUM and _doctrine(c)=="ironstring" and "fulldraw" not in IRON_OFF and c.mpolicy=="spend" and c.mom>=2 and smart_ok and not c.engaged and not danger:
                        c.mom-=2; c.fd=t; c.ward=False; c.react=False                       # Release: Full Draw (Committed)
                    else:
                        c.shotexp = c.engaged and "def" in RANGED_ENGAGED_MODE
                        c.rng=True; h0=S["hit"]; attack(c,t,S); hit=S["hit"]>h0; c.rng=False
                        if hit and MOMENTUM and _doctrine(c)=="ironstring" and not t.down:
                            dgain(c,2 if c.broke else 1 if c.last_hit_t is t else 0,S)
                            if c.mom>=2 and "pin" not in IRON_OFF and not t.ranged and dist(c,t)>t.reach and not t.imp and c.mpolicy=="spend":
                                c.mom-=2; t.imp=True; S["m_pin"]=S.get("m_pin",0)+1        # Release: Pinning Shot
                            if c.mom>=2 and "drawweight" not in IRON_OFF:              # Hold I: Draw Weight (5 ft push)
                                if not (_doctrine(t)=="vanguard" and t.mom>=2): push(c,t,5,S,1)
                        c.last_hit_t = t if hit else None
                if c.kiter and danger:
                    need=speed_now(near)+near.reach-dist(c,near)+5
                    mv-=0; c.moved+=retreat(c,min(mv,need)); mv-=min(mv,need)
                    if TEMPO and dist(c,near)<=speed_now(near)+near.reach and c.tempo>=1 and "chasse" in c.kit:
                        tspend(c,1,S,"chasse"); c.moved+=retreat(c,10)
            elif c.javs>0 and (dist(c,t)>c.reach or (HURL_MELEE and _doctrine(c)=="hurler")) and dist(c,t)<=JAV_RANGE+mv and not c.held and not needs_bind and not (c.g==0 and c.grit>0 and c.rallies<1):
                # ---------------- thrower: (step into range,) throw, then close
                if dist(c,t)>JAV_RANGE: mv-=approach(c,t,mv,stop=JAV_RANGE)
                quick = MOMENTUM and _doctrine(c)=="hurler" and c.mom>=2
                if not quick: c.ward=False; c.harry=False                       # drawing the javelin uses the Minor action
                throw(c,t,S)
                if MOMENTUM and _doctrine(c)=="hurler" and c.mom>=2 and c.mpolicy=="spend" and not t.down and 10<=dist(c,t)-c.reach<=mv+c.speed:
                    c.mom-=2; S["m_tandc"]=S.get("m_tandc",0)+1                       # Release: Throw and Charge (Juggernaut free)
                    mv-=approach(c,t,mv); approach(c,t,c.speed)
                    if dist(c,t)<=c.reach: h0=S["hit"]; attack(c,t,S); melee_hit_followups(c,t,S,S["hit"]>h0)
                else:
                    mv-=approach(c,t,mv)
                if dist(c,t)<=c.reach and MOMENTUM and _doctrine(c)=="hurler": dgain(c,1,S)  # threw, then closed to melee
            else:
                # ---------------- melee
                gap=dist(c,t)-c.reach
                if VG_FARM and MOMENTUM and _doctrine(c)=="vanguard" and gap<=0 and mv>=20 and not c.held and not c.grab:
                    retreat(c,10); mv-=10; gap=dist(c,t)-c.reach
                did_jugg=False; can_attack=True
                if gap>0:
                    if gap<=mv: c.moved_toward+=approach(c,t,mv); mv-=gap
                    elif TEMPO and "chasse" in c.kit and gap<=mv+10 and c.tempo>=1:
                        tspend(c,1,S,"chasse"); c.moved_toward+=approach(c,t,mv+10); mv=0
                    elif MOMENTUM and MOM_MODE == "legacy" and "jugg" in c.mkit and c.mom>=2 and c.mpolicy=="spend" and gap<=mv+speed_now(c) and gap>=10:
                        c.mom-=2; S["m_jugg"]=S.get("m_jugg",0)+1; c.moved_toward+=approach(c,t,mv+speed_now(c)); mv=0; did_jugg=True
                    else:
                        c.moved_toward+=approach(c,t,mv); mv=0; can_attack=False
                        if USE_READY and getattr(c,"ready_ai",False):
                            c.readied=True; c.ward=False; c.react=False; S["ready_decl"]=S.get("ready_decl",0)+1; c.sprinted=True
                            if _current_momentum(): c.m_attempt = True
                        elif not c.nosprint and not c.prone and not c.held and speed_now(c)>0 and not needs_bind:
                            c.moved_toward+=approach(c,t,speed_now(c)); S["sprint"]=S.get("sprint",0)+1
                            c.sprinted=True
                in_reach = dist(c,t)<=c.reach
                smart_ok = (COMMIT_POLICY=="always") or (0<t.g<=c.die//2+1+c.dmg+(HARRY if c.harry else 0)+2)
                escapable = STEP_OUT and COMMIT_AWARE and not t.acted and speed_now(t)>=t.reach+COMMIT_FOLLOW+5
                if PUSH_AWARE and MOMENTUM and ((_doctrine(t)=="ironstring" and t.mom>=2 and "drawweight" not in IRON_OFF) or ("drive" in t.mkit and t.mom>=1)): escapable=True
                if COMMIT_NOREPEAT and getattr(c,"commit_last",-9)>=S["rnd"]-1: escapable=True
                wants_commit = in_reach and not did_jugg and not escapable and smart_ok and (COMMIT_MOM==0 or (MOMENTUM and c.mom>=COMMIT_MOM)) and not getattr(c,"nocommit",False) and COMMIT=="all" and c.g>0 and not c.standing
                if not can_attack and not getattr(c,"sprinted",False):
                    if needs_bind: c.band-=1; c.bleed=0; S["bandaged"]+=1
                elif getattr(c,"sprinted",False): pass
                elif did_jugg:
                    h0=S["hit"]; attack(c,t,S); melee_hit_followups(c,t,S,S["hit"]>h0)
                elif c.g==0 and c.grit>0 and not c.standing and not c.shattered and (RALLY_CAP is None or c.rallies<RALLY_CAP):
                    c.grit-=1; c.spent+=1; c.rallies+=1; c.pending=True
                elif needs_bind: c.band-=1; c.bleed=0; S["bandaged"]+=1
                elif GRAPPLE and c.held and ((c.restrained and not PIN_SHORT) or ESCAPE_GRABBED): escape(c,S)
                elif GRAPPLE and c.style=="grappler" and in_reach: grapple_turn(c,t,S)
                elif SHOVE_AI and in_reach and "shove" in c.kit and shove_wanted(c,t,foes): do_shove(c,t,S,shove_wanted(c,t,foes))
                elif wants_commit:
                    c.commit=(t,c.harry); S["c_decl"]=S.get("c_decl",0)+1; c.commit_last=S["rnd"]; c.mom-=COMMIT_MOM; c.m_attempt=True
                    if COMMIT_NO_REACT: c.ward=False; c.react=False
                elif in_reach:
                    if TEMPO and "offbeat" in c.kit and t.ward and t.react and not t.ff:
                        reserve=CODA_COST if "coda" in c.kit else 2 if "pirouette" in c.kit else 0
                        if c.tempo>=reserve+1: tspend(c,1,S,"offbeat"); t.ff=True
                    h0=S["hit"]; attack(c,t,S); melee_hit_followups(c,t,S,S["hit"]>h0)
                    if _relentless(c):
                        foes2=[f for f in foes if not f.down and dist(c,f)<=c.reach+5]
                        if foes2:
                            c.mom-=MOM_RA_COST; S["m_relentless"]=S.get("m_relentless",0)+1
                            if MOM_RA_MINOR: c.ward=False; c.harry=False; c.react=False
                            t2=min(foes2,key=lambda f:(f.g,f.hp)); approach(c,t2,5); h0=S["hit"]; attack(c,t2,S); melee_hit_followups(c,t2,S,S["hit"]>h0)
                c.sprinted=False
                if c.style=="hitrun" and c.attacked and mv>0 and not c.down:      # hit-and-run AI: spend leftover movement getting away
                    retreat(c,mv); mv=0; S["hitrun"]=S.get("hitrun",0)+1
                if MOMENTUM and _doctrine(c)=="vanguard" and c.attacked and c.moved_toward>=10: dgain(c,1,S)
                # step out of reach of a Committed Strike aimed at me
                if STEP_OUT:
                    for f in foes:
                        if f.commit and f.commit[0] is c and not f.down:
                            need=f.reach+COMMIT_FOLLOW+5-dist(c,f)
                            if 0<need<=mv: retreat(c,need); mv-=need; S["stepout"]=S.get("stepout",0)+1
            # ---- end of turn bookkeeping (as in fight())
            if MOMENTUM and _doctrine(c):
                if DOC_V2 and _doctrine(c)=="bulwark" and c.ward: dgain(c,1,S)
                attempted=c.attacked or (_doctrine(c)=="bulwark" and c.ward)
                if not attempted and c.m_rgain==0: c.mom=max(0,c.mom-1)
            elif MOMENTUM and MOM_MODE == "legacy" and c.mmax>0:
                if c.mgain: c.mom=min(c.mmax,c.mom+c.mgain); S["m_gain"]=S.get("m_gain",0)+c.mgain
                elif not c.attacked and not getattr(c,"m_attempt",False): c.mom=max(0,c.mom-1)
            if TEMPO and c.tmax>0 and c.attacked and (c.meleed or TEMPO_RANGED_BEAT) and not c.grab and not c.imp and not c.t_on and not c.down: tgain(c,S,"on")
            if TEMPO and not (c.t_on or c.t_off) and c.tempo>0: c.tempo-=1
            if c.endure: c.endure-=1; endured=True
            else: endured=False
            if c.bleed and not c.down and not endured:
                S["bleed_hp"]+=c.bleed; was=c.standing; hp_hit(c,c.bleed,breaks=BLEED_BREAKS,hit=False)
                if was: c.standing=True
            if GRAPPLE and c.held and _doctrine(c.held)=="brawler" and not c.down: dgain(c.held,1,S)
            if c.fleet>0: c.fleet-=1
            c.stag=False; c.ff=False; c.grab=False; c.exp=False; c.imp=False; c.slow=False; c.shattered=False
            _record_full_turn(c)
            if standing_at_start and c.standing: c.standing=False; c.down=True
            _momentum_end(c)
            if events is not None: events.turn_end(c, S, "native")
        if events is not None and events.ended: break
        if not(any(not c.down for c in s1) and any(not c.down for c in s2)): break
    S["timeout"] = any(not c.down for c in s1) and any(not c.down for c in s2)
    _momentum_finish(allc)
    if events is not None:
        if events.ended: S["timeout"] = False
        events.exit(S)
    return any(not c.down for c in s1) and not any(not c.down for c in s2), S

# ======================= Declare-then-act round (PROTOTYPE, PROPOSED 2026-10-19) =======================
# Each round: 1) Declaration, slowest first: every creature announces its Minor (Harry or Ward) and its Major (attack a
# named foe, Committed Strike on a named foe, Rally, bind a wound). Later declarers hear earlier ones.
# 2) Action, fastest first: each creature carries out what it declared. Committed actions (Committed Strike, Rally)
# resolve at the END of the round, fastest first; until then: no reaction and -2 Defense (Strike), broken by a hit to HP.
# A declared target that has fallen: strike the nearest other foe. Everyone is engaged (no movement in this prototype).
# AI: "blind" = the old rule of thumb, ignoring declarations; "reader" = uses every declaration it has heard.
WHEEL_DECLARE="slow_first"   # "fast_first": the quickest declare first AND act first (speed vs information)
WHEEL_GUARD_DR=0; WHEEL_COUNTER_CARRY=False; WHEEL_RIPOSTE_ALL=False; WHEEL_RIPOSTE_ONCE=False   # tuning levers (2026-10-20)
FEINT_RATE=0.5   # how often a monster with 'feint' and 2 Tempo feints
WHEEL_BREAK="weaken"   # "weaken": a hit on a committing creature doesn't cancel the strike; it lands as a plain attack (no +2, no carry, no crash-through)
WHEEL=False; WHEEL_ANYHIT=True; WHEEL_GUARD_DEF=2; WHEEL_RIPOSTE=True; WHEEL_COMMIT_IGNORES=True; WHEEL_GUARD_REGAIN=1
DTA_INIT="round"      # "round": initiative rerolled each round; "encounter": rolled once
DTA_ADAPT=False       # test: a reader may spend 1 Focus to change its declared Major when its turn comes
def _blind_plan(c,foes):
    if getattr(c,"forced",None): m=c.forced; return m[0],(m[1],None if m[1] in ("rally","bind") else min(foes,key=lambda f:(f.g,f.hp)))
    t=min(foes,key=lambda f:(f.g,f.hp))
    needs_bind = _needs_bind(c)
    if c.g==0 and c.grit>0 and not c.standing and not c.shattered and (RALLY_CAP is None or c.rallies<RALLY_CAP): maj=("rally",None)
    elif needs_bind: maj=("bind",None)
    else:
        smart_ok=(0<t.g<=c.die//2+1+c.dmg+HARRY+2)
        maj=("commit",t) if (smart_ok and c.g>0 and not c.standing and not getattr(c,"nocommit",False)) else ("attack",t)
    mi=choose(c,t)
    if maj[0] in ("commit","rally"): mi="harry" if maj[0]=="commit" else "ward"
    return mi,maj
def _reader_plan(c,foes,heard):
    """heard: {creature: (minor, major)} for creatures that declared before c."""
    on_me=[f for f in foes if f in heard and heard[f][1][1] is c]
    commits_on_me=[f for f in on_me if heard[f][1][0]=="commit"]
    unheard=[f for f in foes if f not in heard]
    needs_bind = _needs_bind(c)
    # target: break a Committed foe whose Guard is gone (a hit to HP breaks it); avoid Warding foes if another is open
    def score(f):
        p=heard.get(f); s=0
        if p and p[1][0] in ("commit","rally") and (f.g==0 or f.exp): s-=100        # break it
        if p and p[1][0]=="commit" and p[1][1] is c: s-=20                            # the one coming for me
        if p and p[0]=="ward" and (f.block or f.dodge or f.parry): s+=6              # it's braced
        if p and p[1][0]=="commit": s-=4                                              # -2 Defense, no reaction
        return (s, f.g, f.hp)
    t=min(foes,key=score)
    if c.g==0 and c.grit>0 and not c.standing and not c.shattered and (RALLY_CAP is None or c.rallies<RALLY_CAP):
        # Rally only if nobody I've heard will hit my HP before it resolves (else fight on)
        if not on_me or unheard: maj=("rally",None)
        else: maj=("attack",t)
    elif needs_bind: maj=("bind",None)
    else:
        smart_ok=(0<t.g<=c.die//2+1+c.dmg+HARRY+2)
        braced = t in heard and heard[t][0]=="ward" and t.block
        risky = c.g==0 and (on_me or unheard)                                          # a hit to HP would break it
        maj=("commit",t) if (smart_ok and c.g>0 and not c.standing and not braced and not risky and not getattr(c,"nocommit",False)) else ("attack",t)
    # Minor: Ward if I know I'm being attacked; Harry if I know nobody can be coming
    if maj[0]=="rally": mi="ward"
    elif maj[0]=="commit": mi="harry"
    elif commits_on_me: mi="ward"
    elif not unheard and not on_me: mi="harry"
    elif on_me and c.g<=c.gmax//2+1: mi="ward"
    elif not on_me and len(unheard)==0: mi="harry"
    else: mi=choose(c,t)
    return mi,maj
def fight_dta(s1,s2,maxr=60,ai1="blind",ai2="blind"):
    global CUR_RND
    CUR_RND = 0
    allc=s1+s2
    for c in allc:
        c.reset()
        for k,v in getattr(c,"pre",{}).items(): setattr(c,k,v)
    for c in s1: c.side=s1; c.ai=ai1
    for c in s2: c.side=s2; c.ai=ai2
    S=dict(att=0,hit=0,pc=0,oc=0,brk=None,rnd=0,exp_hp=0,bleed_hp=0,bandaged=0)
    ini={c:d(20)+c.init+random.random() for c in allc}
    while S["rnd"]<maxr:
        if _expedition_stop(s1, s2, S):
            break
        S["rnd"]+=1; CUR_RND=S["rnd"]
        if _current_momentum():
            for c in allc:
                c._momentum_gained = 0
        if DTA_INIT=="round": ini={c:d(20)+c.init+random.random() for c in allc}
        live=[c for c in allc if not c.down]
        order=sorted(live,key=lambda c:ini[c]+(1000 if getattr(c,"declare_last",False) else 0))   # slowest first (test: declare_last = hears everyone)
        heard={}
        for c in order:                                         # ---- declaration phase
            foes=[f for f in (s2 if c in s1 else s1) if not f.down]
            if not foes: break
            c.react=True; c.attacked=False; c.mgain=0
            c.allies_alive=any(x is not c and not x.down for x in c.side)
            mi,maj = _reader_plan(c,foes,heard) if c.ai=="reader" else _blind_plan(c,foes)
            if c.dazed_start and S["rnd"]==1: mi="none"
            if c.noward: mi="harry" if mi=="ward" else mi; c.noward=False; c.react=False
            c.plan=(mi,maj); heard[c]=c.plan
            c.ward=(mi=="ward"); c.harry=(mi=="harry")
            if LIGHT_BOTH and c.cat=="finesse" and c.ward: c.harry=True
            if maj[0]=="commit": c.commit=(maj[1],c.harry); c.ward=False; c.react=False; S["c_decl"]=S.get("c_decl",0)+1
            elif maj[0]=="rally": c.grit-=1; c.spent+=1; c.rallies+=1; c.pending=True; S["rally"]=S.get("rally",0)+1
        for c in sorted(live,key=lambda c:-ini[c]):             # ---- action phase, fastest first
            if c.down: continue
            foes=[f for f in (s2 if c in s1 else s1) if not f.down]
            if not foes: break
            standing_at_start = c.standing
            _momentum_start(c, S, attempted=c.plan[1][0] == "commit")
            if ENDURE and c.bleed and not c.endure and c.spare_grit()>0 and _endure_wanted(c):
                c.grit-=1; c.spent+=1; c.endure=ENDURE_TICKS; c.endures+=1
            if c.prone and not c.held: c.prone=False
            mi,maj=c.plan
            if maj[0]=="attack":
                t=maj[1] if (maj[1] is not None and not maj[1].down) else min(foes,key=lambda f:(f.g,f.hp))
                if DTA_ADAPT and c.ai=="reader" and c.focus>0:
                    alt=[f for f in foes if f.commit and (f.g==0 or f.exp)]
                    if alt and t not in alt: t=alt[0]; c.focus-=1; S["adapt"]=S.get("adapt",0)+1
                attack(c,t,S)
                if _current_momentum():
                    _prototype_relentless(c, foes, S)
            elif maj[0]=="bind" and c.band>0: c.band-=1; c.bleed=0; S["bandaged"]+=1
            if c.endure: c.endure-=1; endured=True
            else: endured=False
            if c.bleed and not c.down and not endured:
                S["bleed_hp"]+=c.bleed; was=c.standing; hp_hit(c,c.bleed,breaks=BLEED_BREAKS,hit=False)
                if was: c.standing=True
            c.stag=False; c.ff=False; c.grab=False; c.exp=False; c.imp=False; c.shattered=False
            c._deferred_turn_credit = c.commit is not None
            if not c._deferred_turn_credit:
                _record_full_turn(c)
                _momentum_end(c)
            if standing_at_start and c.standing: c.standing=False; c.down=True
        for c in sorted(live,key=lambda c:-ini[c]):             # ---- Committed actions resolve, fastest first
            if c.down or c.plan is None:
                c.commit=None; c.pending=False; _momentum_end(c)
                c._deferred_turn_credit = False
                continue
            if c.commit is not None:
                ct,ch=c.commit; c.commit=None
                foes=[f for f in (s2 if c in s1 else s1) if not f.down]
                if ct.down and foes: ct=min(foes,key=lambda f:(f.g,f.hp))
                if not ct.down: c.harry=ch; attack(c,ct,S,committed=True); S["c_land"]=S.get("c_land",0)+1
            elif c.plan[1][0]=="commit": S["c_broken"]=S.get("c_broken",0)+1
            if c._deferred_turn_credit:
                _record_full_turn(c)
                c._deferred_turn_credit = False
            _momentum_end(c)
            if c.pending: c.pending=False; c.g=min(c.gmax-c.sund,c.g+RALLY)
            elif c.plan[1][0]=="rally": S["rally_broken"]=S.get("rally_broken",0)+1
        if not(any(not c.down for c in s1) and any(not c.down for c in s2)): break
    S["timeout"]=any(not c.down for c in s1) and any(not c.down for c in s2)
    _momentum_finish(allc)
    return any(not c.down for c in s1) and not any(not c.down for c in s2), S

# ======================= The counter-wheel (PROTOTYPE, PROPOSED 2026-10-19) =======================
# On top of the declare-then-act round, each creature declares ONE stance a round:
#  PRESS  - attack a named foe (Harry included). No defensive reaction.
#  GUARD  - no attack. Ward against every attack this round (a reaction each), +WHEEL_GUARD_DEF Defense against
#           non-Committed attacks, Riposte: when a melee attack against you misses, attack that foe at once.
#           Regain WHEEL_GUARD_REGAIN Guard at the end of the round if you weren't hit.
#  COMMIT - Committed Strike on a named foe: lands at the end of the round, +2 to hit, Guard overflow carries to HP,
#           ignores Parry/Block/Dodge and the Guard stance's bonus. Until it lands: no reaction, -2 Defense, and ANY hit breaks it.
#  Intended wheel: Press beats Commit (any hit breaks it), Guard beats Press (bonus + riposte), Commit beats Guard (crashes through).
# Rally (Grit) and binding a wound remain separate Majors.
WPAY={"press":{"press":0,"guard":-2,"commit":2.5},"guard":{"press":2,"guard":-0.5,"commit":-3},"commit":{"press":-2.5,"guard":3,"commit":0.5}}
WHEEL_V2=dict(WHEEL_GUARD_DEF=2,WHEEL_GUARD_DR=1,WHEEL_RIPOSTE=True,WHEEL_RIPOSTE_ALL=True,WHEEL_RIPOSTE_ONCE=True,WHEEL_COUNTER_CARRY=True,WHEEL_COMMIT_IGNORES=False,
              WPAY={"press":{"press":0,"guard":-0.9,"commit":0.9},"guard":{"press":0.9,"guard":0,"commit":-3.6},"commit":{"press":-0.9,"guard":3.6,"commit":0}},
              WPRIOR={"press":0.66,"guard":0.17,"commit":0.17})
def use_wheel_v2():
    g=globals()
    for k,v in WHEEL_V2.items(): g[k]=v
WPRIOR={"press":0.5,"guard":0.3,"commit":0.2}
def _w_blind(c,foes):
    if getattr(c,"forced",None): return (c.forced, None if c.forced=="guard" else min(foes,key=lambda f:(f.g,f.hp)))
    t=min(foes,key=lambda f:(f.g,f.hp))
    needs_bind = _needs_bind(c)
    if c.g==0 and c.grit>0 and not c.standing and not c.shattered and (RALLY_CAP is None or c.rallies<RALLY_CAP): return ("rally",None)
    if needs_bind: return ("bind",None)
    if (0<t.g<=c.die//2+1+c.dmg+HARRY+2) and not c.standing and not getattr(c,"nocommit",False): return ("commit",t)
    if 0<c.g<=c.gmax//3: return ("guard",None)
    return ("press",t)
def _w_mix(c,foes):
    t=min(foes,key=lambda f:(f.g,f.hp)); p=_w_blind(c,foes)
    if p[0] in ("rally","bind"): return p
    k=random.random()
    return ("press",t) if k<WPRIOR["press"] else ("guard",None) if k<WPRIOR["press"]+WPRIOR["guard"] else ("commit",t)
def _w_random(c,foes):
    t=min(foes,key=lambda f:(f.g,f.hp)); p=_w_blind(c,foes)
    if p[0] in ("rally","bind"): return p
    k=random.random()
    return ("press",t) if k<0.5 else ("guard",None) if k<0.8 else ("commit",t)
WHEEL_INFO="full"   # "telegraph": only Committed actions (and Rally, binding) are visible; Press and Guard look alike
def _w_reader(c,foes,heard):
    if WHEEL_INFO=="telegraph":
        vis={}
        for f,p in heard.items():
            if p[0] in ("commit","rally","bind") or f in c.side: vis[f]=p
            elif "readfight" in c.kit and c.focus>0 and f not in c.side and not getattr(c,"_rf",False):
                c.focus-=1; c._rf=True; vis[f]=p                                    # Focus: Read the Fight (once a round)
        heard=vis
    needs_bind = _needs_bind(c)
    on_me=[f for f in foes if f in heard and heard[f][1] is c and heard[f][0] in ("press","commit")]
    unheard=[f for f in foes if f not in heard]
    if c.g==0 and c.grit>0 and not c.standing and not c.shattered and (RALLY_CAP is None or c.rallies<RALLY_CAP):
        if not on_me and not unheard: return ("rally",None)
        if not on_me and random.random()<0.6: return ("rally",None)
    if needs_bind and not on_me: return ("bind",None)
    best=None
    for t in foes:
        st=heard[t][0] if t in heard else None
        for mine in ("press","guard","commit"):
            if mine=="commit" and (c.standing or getattr(c,"nocommit",False)): continue
            if st is not None: v=WPAY[mine].get(st,0) if st in WPAY[mine] else (2 if mine!="guard" else -1)   # vs rally/bind: hit it
            else: v=sum(p*WPAY[mine][k] for k,p in WPRIOR.items())
            # threats to me from other heard foes
            for f in on_me:
                if f is t: continue
                v += WPAY[mine][heard[f][0]]*0.6
            if mine=="commit" and 0<t.g<=c.die//2+1+c.dmg+HARRY+2: v+=1.5                 # it would break through
            if mine=="press" and t.g==0: v+=1
            if mine=="guard" and c.g<=c.gmax//3: v+=1
            if mine=="guard" and not on_me and not unheard: v-=4                          # nobody is coming: don't idle
            v+= -0.05*(t.g+t.hp) if mine!="guard" else 0
            if best is None or v>best[0]: best=(v,mine,t)
    _,mine,t=best
    return (mine, None if mine=="guard" else t)
def fight_wheel(s1,s2,maxr=60,ai1="blind",ai2="blind"):
    global WHEEL
    old_wheel = WHEEL
    WHEEL = True
    try:
        return _fight_wheel(s1, s2, maxr, ai1, ai2)
    finally:
        WHEEL = old_wheel


def _fight_wheel(s1, s2, maxr, ai1, ai2):
    global CUR_RND
    CUR_RND = 0
    allc=s1+s2
    for c in allc:
        c.reset(); c.stance=None; c.commit_weak=False
        for k,v in getattr(c,"pre",{}).items(): setattr(c,k,v)
    for c in s1: c.side=s1; c.ai=ai1
    for c in s2: c.side=s2; c.ai=ai2
    S=dict(att=0,hit=0,pc=0,oc=0,brk=None,rnd=0,exp_hp=0,bleed_hp=0,bandaged=0)
    ini={c:d(20)+c.init+random.random() for c in allc}
    pol={"blind":lambda c,f,h:_w_blind(c,f),"random":lambda c,f,h:_w_random(c,f),"mix":lambda c,f,h:_w_mix(c,f),"reader":_w_reader}
    while S["rnd"]<maxr:
        if _expedition_stop(s1, s2, S):
            break
        S["rnd"]+=1; CUR_RND=S["rnd"]
        if _current_momentum():
            for c in allc:
                c._momentum_gained = 0
        if DTA_INIT=="round": ini={c:d(20)+c.init+random.random() for c in allc}
        live=[c for c in allc if not c.down]
        heard={}
        dkey=(lambda c:ini[c]) if WHEEL_DECLARE=="slow_first" else (lambda c:-ini[c])
        for c in sorted(live,key=lambda c:dkey(c)+(1000 if getattr(c,"declare_last",False) else 0)):   # declare
            foes=[f for f in (s2 if c in s1 else s1) if not f.down]
            if not foes: break
            c.react=True; c.attacked=False; c.hit_this_round=False; c.riposted=False; c._rf=False; c.t_on=False; c.t_off=False; c.plie_used=False; c.m_rgain=0; c.hit_round=set()
            c.allies_alive=any(x is not c and not x.down for x in c.side)
            plan=pol[c.ai](c,foes,heard)
            if (c.dazed_start and S["rnd"]==1 or c.noward) and plan[0]=="guard": plan=("press",min(foes,key=lambda f:(f.g,f.hp)))
            shown=plan
            if TEMPO and "feint" in c.kit and c.tempo>=2 and plan[0] in ("press","guard","commit") and random.random()<FEINT_RATE:
                fake={"commit":"press","press":"guard","guard":"commit"}[plan[0]]
                tgt=plan[1] or min(foes,key=lambda f:(f.g,f.hp))
                shown=(fake, None if fake=="guard" else tgt); tspend(c,2,S,"feint")
            c.plan=plan; heard[c]=shown; c.stance=plan[0]; S["st_"+plan[0]]=S.get("st_"+plan[0],0)+1
            c.ward = plan[0]=="guard"; c.harry = plan[0] in ("press","commit")
            if c.noward: c.ward=False; c.noward=False
            if plan[0]=="commit": c.commit=(plan[1],True); c.commit_weak=False; c.react=False
            elif plan[0]=="rally": c.grit-=1; c.spent+=1; c.rallies+=1; c.pending=True
        for c in live:                                                                 # Focus: Adapt after everyone has declared
            if c.plan is not None and "adapt" in c.kit and c.focus>0 and not c.down and c.plan[0] in ("press","guard","commit"):
                foes=[f for f in (s2 if c in s1 else s1) if not f.down]
                others={f:p for f,p in heard.items() if f is not c}
                np=_w_reader(c,foes,others)
                if np[0]!=c.plan[0] and np[0] in ("press","guard","commit"):
                    c.focus-=1; S["adapt"]=S.get("adapt",0)+1
                    if c.plan[0]=="commit": c.commit=None
                    c.plan=np; heard[c]=np; c.stance=np[0]; c.ward=np[0]=="guard"; c.harry=np[0]!="guard"; c.react=np[0]!="commit"
                    if np[0]=="commit": c.commit=(np[1],True); c.commit_weak=False
        for c in sorted(live,key=lambda c:-ini[c]):                                    # act, fastest first
            if c.down: continue
            foes=[f for f in (s2 if c in s1 else s1) if not f.down]
            if not foes: break
            standing_at_start = c.standing
            _momentum_start(c, S, attempted=c.plan[0] == "commit")
            c.attacked=False; c.mgain=0; c.t_on=False; c.t_off=getattr(c,"t_off",False)
            if ENDURE and c.bleed and not c.endure and c.spare_grit()>0 and _endure_wanted(c):
                c.grit-=1; c.spent+=1; c.endure=ENDURE_TICKS; c.endures+=1
            if c.prone and not c.held: c.prone=False
            kind,t=c.plan
            if kind=="press":
                if t is None or t.down: t=min(foes,key=lambda f:(f.g,f.hp))
                h0=S["hit"]
                if t.stance=="guard": t.react=True                                       # Guard: a reaction against every attack
                if TEMPO and "offbeat" in c.kit and t.stance=="guard" and c.tempo>=1 and not t.ff: tspend(c,1,S,"offbeat"); t.ff=True   # Off Beat strips the guard's reactions
                attack(c,t,S)
                hit_now=S["hit"]>h0
                if hit_now: t.hit_this_round=True
                if WHEEL_RIPOSTE and t.stance=="guard" and not t.down and not c.down and (not hit_now or WHEEL_RIPOSTE_ALL) and not (WHEEL_RIPOSTE_ONCE and getattr(t,"riposted",False)):
                    t.riposted=True
                    S["riposte"]=S.get("riposte",0)+1; hh=t.harry; t.harry=False; h1=S["hit"]; attack(t,c,S); t.harry=hh
                    if S["hit"]>h1: c.hit_this_round=True
            elif kind=="bind" and c.band>0: c.band-=1; c.bleed=0; S["bandaged"]+=1
            if MOMENTUM and MOM_MODE == "legacy" and c.mmax>0 and not _doctrine(c):
                if c.mgain: c.mom=min(c.mmax,c.mom+c.mgain)
                elif not c.attacked and kind!="commit": c.mom=max(0,c.mom-1)
            elif MOMENTUM and _doctrine(c) and not c.attacked and kind!="commit" and c.m_rgain==0: c.mom=max(0,c.mom-1)
            if _current_momentum() and kind == "press":
                _prototype_relentless(c, foes, S)
            if TEMPO and c.tmax>0 and c.attacked and not c.t_on and not c.down: tgain(c,S,"on")
            if TEMPO and not (c.t_on or c.t_off) and c.tempo>0: c.tempo-=1
            if c.endure: c.endure-=1; endured=True
            else: endured=False
            if c.bleed and not c.down and not endured:
                S["bleed_hp"]+=c.bleed; was=c.standing; hp_hit(c,c.bleed,breaks=BLEED_BREAKS,hit=False)
                if was: c.standing=True
            c.stag=False; c.ff=False; c.grab=False; c.exp=False; c.imp=False; c.shattered=False
            c._deferred_turn_credit = c.commit is not None
            if not c._deferred_turn_credit:
                _record_full_turn(c)
                _momentum_end(c)
            if standing_at_start and c.standing: c.standing=False; c.down=True
        for c in sorted(live,key=lambda c:-ini[c]):                                    # Committed actions land
            if c.down or c.plan is None:
                c.commit=None; c.pending=False; _momentum_end(c)
                c._deferred_turn_credit = False
                continue
            if c.commit is not None:
                ct,ch=c.commit; c.commit=None
                foes=[f for f in (s2 if c in s1 else s1) if not f.down]
                if ct.down and foes: ct=min(foes,key=lambda f:(f.g,f.hp))
                if not ct.down:
                    sv=(ct.ward,ct.react); weak=getattr(c,"commit_weak",False); c.commit_weak=False
                    if WHEEL_COMMIT_IGNORES and not weak: ct.ward=False; ct.react=False
                    c.harry=True; h0=S["hit"]; attack(c,ct,S,committed=not weak); ct.ward,ct.react=sv
                    S["c_land"]=S.get("c_land",0)+1
                    if S["hit"]>h0: ct.hit_this_round=True; S["c_hit_"+str(ct.stance)]=S.get("c_hit_"+str(ct.stance),0)+1
            elif c.plan[0]=="commit": S["c_broken"]=S.get("c_broken",0)+1
            if c._deferred_turn_credit:
                _record_full_turn(c)
                c._deferred_turn_credit = False
            _momentum_end(c)
            if c.pending: c.pending=False; c.g=min(c.gmax-c.sund,c.g+RALLY)
        for c in live:
            if not c.down and c.stance=="guard" and not c.hit_this_round: c.g=min(c.gmax-c.sund,c.g+WHEEL_GUARD_REGAIN)
            c.stance=None
        if not(any(not c.down for c in s1) and any(not c.down for c in s2)): break
    S["timeout"]=any(not c.down for c in s1) and any(not c.down for c in s2)
    _momentum_finish(allc)
    return any(not c.down for c in s1) and not any(not c.down for c in s2), S

# ======================= Expedition recovery (Proposed, test-only, 2026-12-07) =======================
EXPEDITION = False       # test option 2026-12-07: enable the multi-fight driver and shared party inventory.
EXPEDITION_SHORT_REST = True  # test option 2026-12-07: ordinary Short Rest step inside the opt-in driver.
EXPEDITION_TEND = False  # test option 2026-12-07: enable Brief Rest Medicine treatment.
EXPEDITION_BANDAGE_BOOST = False  # test option 2026-12-07: arm B only; enable requested overnight bandage recovery.
EXPEDITION_WITHDRAW = False     # test option 2026-12-07: enable withdrawal with a supplied typical-hit model.
EXPEDITION_TRACK_TURNS = True   # test option 2026-12-07: count full turns in opted-in expeditions.
_EXPEDITION_CONTEXT = ContextVar("calibration_expedition", default=None)


class _ExpeditionState:
    def __init__(self, party, bandages, typical_hit, objective_complete):
        self.party = party
        self.members = frozenset(party)
        self.bandages = bandages
        self.typical_hit = typical_hit
        self.objective_complete = objective_complete
        self.injuries = {}
        self.tend_days = {fighter: set() for fighter in party}


def _expedition_for(fighter):
    state = _EXPEDITION_CONTEXT.get()
    return state if state is not None and fighter in state.members else None


def _expedition_objective(state, foes, stats):
    if state.objective_complete is None:
        return not any(not f.down for f in foes)
    return bool(state.objective_complete(state.party, foes, stats))


def _expedition_stop(side, foes, stats):
    state = _EXPEDITION_CONTEXT.get()
    if state is None or tuple(side) != state.party:
        return False
    if not any(not c.down for c in side) or _expedition_objective(state, foes, stats):
        return True
    living_foes = tuple(f for f in foes if not f.down)
    if not living_foes:
        return True
    if not EXPEDITION_WITHDRAW:
        return False
    for c in side:
        if c.down:
            continue
        if callable(state.typical_hit):
            hp_damage = state.typical_hit(c, living_foes, stats)
            if type(hp_damage) is not int or hp_damage < 0:
                raise ValueError("typical_hit must return nonnegative net HP damage")
        else:
            # A scalar represents an ordinary non-overflow hit. An exposed
            # character faces HP damage even with Guard above zero.
            hp_damage = state.typical_hit if c.g <= 0 or c.exp else 0
        if c.hp <= hp_damage:
            stats["withdrew"] = True
            stats["withdrew_at_round"] = stats["rnd"] + 1
            return True
    return False


def _record_full_turn(fighter):
    if EXPEDITION_TRACK_TURNS and not fighter.down and _EXPEDITION_CONTEXT.get() is not None:
        fighter.turns_acted += 1


def _scripted_roll(sides, result):
    if result is None:
        return d(sides)
    if type(result) is not int or not 1 <= result <= sides:
        raise ValueError(f"scripted d{sides} roll must be an integer from 1 to {sides}")
    return result


def _heal_hp(fighter, amount):
    if fighter.down or fighter.hp <= 0:
        return 0
    healed = min(amount, max(0, fighter.hpmax - fighter.hp))
    fighter.hp += healed
    return healed


def _normal_rest_hp(fighter):
    return max(1, tens(fighter.A["Vigor"]) // 2)


def short_rest(fighter, *, grit_roll=None, focus_roll=None, hp_denied=False):
    """Recover HP and roll for Grit/Focus. Call on a fighter with current combat state."""
    result = dict(hp=0, grit=0, focus=0)
    if not EXPEDITION_SHORT_REST or fighter.down or fighter.hp <= 0:
        return result
    g = _scripted_roll(100, grit_roll)
    f = _scripted_roll(100, focus_roll)
    if not hp_denied:
        result["hp"] = _heal_hp(fighter, _normal_rest_hp(fighter))
    if g <= fighter.A["Vigor"] and fighter.grit < fighter.gritmax:
        fighter.grit += 1
        result["grit"] = 1
    if f <= fighter.A["Acuity"] and fighter.focus < fighter.focusmax:
        fighter.focus += 1
        result["focus"] = 1
    return result


def tend(fighter, medicine, *, day, roll=None, healing_roll=None, retry_failed=False):
    """Try one Brief Rest treatment per patient per day, tracking the attempt by default."""
    if not EXPEDITION_TEND or fighter.down or fighter.hp <= 0 or fighter.hp >= fighter.hpmax:
        return 0
    if type(medicine) is not int or not 0 <= medicine <= 100:
        raise ValueError("medicine must be a d100 success chance from 0 to 100")
    state = _expedition_for(fighter)
    if state is not None:
        days = state.tend_days[fighter]
    else:
        if not hasattr(fighter, "_tend_days"):
            fighter._tend_days = set()
        days = fighter._tend_days
    if day in days:
        return 0
    success = _scripted_roll(100, roll) <= medicine
    if success:
        amount = _scripted_roll(4, healing_roll)
        days.add(day)
        return _heal_hp(fighter, amount)
    if not retry_failed:
        days.add(day)
    return 0


def _expedition_sheet(party):
    return [
        dict(name=c.name, hp=c.hp, guard=c.g, grit=c.grit, focus=c.focus,
             injuries=tuple(c.injuries) + tuple(c.combat_injuries),
             turns_acted=c.turns_acted, down=c.down)
        for c in party
    ]


def _expedition_rest(state, plan, day):
    details = []
    bandages_before = state.bandages
    for c in state.party:
        options = plan.get(c, {})
        tended = 0
        if "medicine" in options:
            tended = tend(c, options["medicine"], day=options.get("day", day),
                         roll=options.get("medicine_roll"), healing_roll=options.get("tend_roll"),
                         retry_failed=options.get("retry_failed_tend", False))
        denied = options.get("hp_denied", False)
        recovery = short_rest(c, grit_roll=options.get("grit_roll"),
                              focus_roll=options.get("focus_roll"), hp_denied=denied)
        bandage_hp = 0
        if EXPEDITION_BANDAGE_BOOST and options.get("bandage") and state.bandages > 0:
            bandage_hp = _heal_hp(c, _normal_rest_hp(c) if denied else 2)
            if bandage_hp:
                state.bandages -= 1
        details.append(dict(name=c.name, tend_hp=tended, short_rest=recovery, bandage_hp=bandage_hp))
    return dict(recovery=details, party=_expedition_sheet(state.party),
                bandages_before=bandages_before, bandages_after=state.bandages)


def run_expedition(party, encounters, *, rests=None, bandages=2, typical_hit=None,
                   objective_complete=None, fight_fn=fight, maxr=60):
    """Run the opt-in recovery experiment and return encounter and rest records.

    encounters is a sequence of enemy rosters. rests contains one mapping per
    interval, keyed by Fighter. Per-patient options are grit_roll, focus_roll,
    hp_denied, medicine, medicine_roll, tend_roll, day, retry_failed_tend and
    bandage. Bandages are shared, with competing requests resolved in party order.
    typical_hit is either ordinary non-overflow damage (integer) or a callback
    (fighter, living_foes, round_stats) returning net HP damage for that fighter.
    objective_complete, if given, is a side-effect-free predicate taking
    (party, foes, round_stats). Use any of the four built-in fight entry points.
    """
    if not EXPEDITION:
        raise ValueError("Set EXPEDITION=True for the test-only expedition driver")
    party = tuple(party)
    encounters = tuple(tuple(foes) for foes in encounters)
    if not party or not encounters or len(set(party)) != len(party):
        raise ValueError("Provide a nonempty party of distinct fighters and at least one encounter")
    if type(bandages) is not int or bandages < 0:
        raise ValueError("bandages must be a nonnegative integer")
    if EXPEDITION_WITHDRAW and not (
        callable(typical_hit) or type(typical_hit) is int and typical_hit > 0
    ):
        raise ValueError("Withdrawal needs a positive typical_hit or a net-HP-damage callback")
    if rests is None:
        rests = ({},) * (len(encounters) - 1)
    else:
        rests = tuple(rests)
    if len(rests) != len(encounters) - 1 or any(set(rest) - set(party) for rest in rests):
        raise ValueError("Provide one rest plan per interlude, keyed only by party members")
    state = _ExpeditionState(party, bandages, typical_hit, objective_complete)
    initial_pools = [(c.hp_pool, c.grit_pool, c.focus_pool) for c in party]
    report = dict(encounters=[], rests=[])
    token = _EXPEDITION_CONTEXT.set(state)
    try:
        for index, foes in enumerate(encounters):
            starting_bandages = state.bandages
            _, stats = fight_fn(list(party), list(foes), maxr)
            complete = _expedition_objective(state, foes, stats)
            if all(c.down for c in party):
                outcome = "wipe"
            elif stats.get("withdrew", False):
                outcome = "withdrawal_with_casualties" if any(c.down or c.hp <= 0 for c in party) else "safe_withdrawal"
            elif complete:
                outcome = "completion"
            elif stats["rnd"] >= maxr and any(not f.down for f in foes):
                outcome = "timeout"
            else:
                outcome = "objective_incomplete"
            stats["timeout"] = outcome == "timeout"
            report["encounters"].append(
                dict(outcome=outcome, objective_complete=complete, stats=stats,
                     party=_expedition_sheet(party), bandages_before=starting_bandages,
                     bandages_after=state.bandages)
            )
            if outcome in ("wipe", "timeout", "objective_incomplete") or index == len(rests):
                break
            report["rests"].append(_expedition_rest(state, rests[index], index + 1))
            for c in party:
                state.injuries[c] = tuple(c.combat_injuries)
                c.hp_pool = 0 if c.down or c.hp <= 0 else c.hp
                c.grit_pool, c.focus_pool = c.grit, c.focus
        report["bandages_left"] = state.bandages
        return report
    finally:
        for c, pools in zip(party, initial_pools):
            c.hp_pool, c.grit_pool, c.focus_pool = pools
        _EXPEDITION_CONTEXT.reset(token)
