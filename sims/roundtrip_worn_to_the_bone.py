"""Round-trip expedition test for Worn to the Bone (2026-12-07). Proposed finding only.
Party of 4 travels out N days, spends D days at the site, travels back N days. Each day may bring a fight
(fight_pos, so Worn's Speed penalty matters). Each night is a Short Rest, a rough night (chance R: no HP back),
or a safe night (passes the Long Rest safety test: no tally). Worn to the Bone floor from the tally of
Short Rests + rough nights: 7 Weary (no combat effect), 14 Worn (Speed -10), 21 Spent (-2 attacks).
Assumptions: no other Fatigue sources (Frenzy etc.), so Fatigue = the floor. A PC dropped in a fight is
stabilized at 1 HP afterward (counted as a drop). Bandages refill each fight (engine default)."""
import os, sys, random, statistics as st
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))   # folder holding calibration_engine.py
import calibration_engine as E

def A(**k):
    a = dict(Might=50, Poise=50, Vigor=50, Acuity=50); a.update(k); return a
def party():
    return [E.Fighter("Duelist", A(Might=60, Acuity=55, Poise=55, Vigor=55), "sword", "light", grit="vigor"),
            E.Fighter("Defender", A(Might=60, Acuity=55, Vigor=60, Poise=45), "sword", "plate", shield=True, grit="vigor"),
            E.Fighter("Spearman", A(Might=60, Acuity=55, Poise=50, Vigor=55), "spear", "medium", grit="vigor"),
            E.Fighter("Skirmisher", A(Poise=60, Acuity=60, Vigor=50, Might=40), "dagger", "none", grit="vigor")]
def foes(n):
    return [E.Fighter(f"Raider{i}", A(Might=55, Poise=50, Vigor=50, Acuity=50), random.choice(("sword", "club", "spear")),
                      "light", grit=1) for i in range(n)]

def set_floor(p, base, level):
    for c in p:
        atk, speed = base[c]
        c.atk = atk - (2 if level >= 3 else 0)
        c.speed = max(0, speed - (10 if level >= 2 else 0))

def floor_of(tally, on):
    if not on: return 0
    return 3 if tally >= 21 else 2 if tally >= 14 else 1 if tally >= 7 else 0

def trip(N, D, R=0.25, P_TRAVEL=0.3, P_SITE=0.6, safe_mid=0, wttb=True, nfoes=3):
    p = party(); base = {c: (c.atk, c.speed) for c in p}
    for c in p: c.hp_pool = None; c.grit_pool = None; c.focus_pool = None
    for c in p: c.reset()
    days = [("travel", "night")] * N + [("site", "night")] * D + [("travel", "night")] * N
    if safe_mid:   # sanctuaries: safe_mid nights per leg are spent at a safe stop instead of in the open (no tally)
        for leg in (0, N + D):
            for i in range(safe_mid): days[leg + N // 2 - safe_mid // 2 + i] = ("travel", "safe")
    tally = 0; drops = 0; fights = 0; spent_fights = 0; worn_fights = 0
    for kind, night in days:
        lvl = floor_of(tally, wttb); set_floor(p, base, lvl)
        pr = P_TRAVEL if kind == "travel" else P_SITE if kind == "site" else 0
        if random.random() < pr:
            fights += 1; spent_fights += lvl >= 3; worn_fights += lvl >= 2
            for c in p:
                c.hp_pool = max(1, c.hp) if c.hp_pool is not None else None
            win, S = E.fight_pos(p, foes(nfoes))
            if not win: return dict(wipe=1, drops=drops + sum(c.down for c in p), fights=fights, spent=spent_fights, worn=worn_fights, tally=tally, hp=0)
            for c in p:
                if c.down or c.hp <= 0: drops += 1; c.hp = 1; c.down = False
                c.hp_pool = c.hp; c.grit_pool = c.grit; c.focus_pool = c.focus
        # night
        if night == "safe":
            for c in p:   # HP back as on a Short Rest, but the night doesn't add to the tally
                c.hp = min(c.hpmax, c.hp + max(1, E.tens(c.A["Vigor"]) // 2)); c.hp_pool = c.hp
        else:
            tally += 1
            rough = random.random() < R
            for c in p:
                E.short_rest(c, hp_denied=rough); c.hp_pool = c.hp; c.grit_pool = c.grit; c.focus_pool = c.focus
    return dict(wipe=0, drops=drops, fights=fights, spent=spent_fights, worn=worn_fights, tally=tally,
                hp=st.mean(c.hp / c.hpmax for c in p))

def run(label, n=600, **kw):
    random.seed(1207); res = [trip(**kw) for _ in range(n)]
    w = 100 * st.mean(r["wipe"] for r in res); d = st.mean(r["drops"] for r in res)
    f = st.mean(r["fights"] for r in res)
    sp = 100 * sum(r["spent"] for r in res) / max(1, sum(r["fights"] for r in res))
    wo = 100 * sum(r["worn"] for r in res) / max(1, sum(r["fights"] for r in res))
    hp = 100 * st.mean(r["hp"] for r in res if not r["wipe"]) if any(not r["wipe"] for r in res) else 0
    print(f"{label:<44} wipe {w:5.1f}% | PC drops/trip {d:4.2f} | fights {f:4.1f} | fights at Worn+ {wo:4.0f}% Spent {sp:4.0f}% | HP at end {hp:3.0f}%")

if __name__ == "__main__":
    E.MOMENTUM = False
    # Calibration: one fresh fight
    random.seed(1); W = 0; L = []
    for _ in range(2000):
        p = party(); w, S = E.fight_pos(p, foes(3)); W += w; L.append(sum(c.hpmax - max(0, c.hp) for c in p))
    print(f"Calibration: fresh party vs 3 raiders wins {W/20:.0f}%, HP lost per fight {st.mean(L):.1f} (party max {sum(c.hpmax for c in party())})\n")
    print("Cost of each floor in one fight (fresh HP, party of 4 vs 3 raiders, 3000 fights)")
    for lvl, name in ((0, "no floor / Weary"), (2, "Worn (Speed -10)"), (3, "Spent (-2 attacks, Speed -10)")):
        random.seed(5); W = 0; L = []
        for _ in range(3000):
            p = party(); base = {c: (c.atk, c.speed) for c in p}; set_floor(p, base, lvl)
            w, S = E.fight_pos(p, foes(3)); W += w; L.append(sum(c.hpmax - max(0, c.hp) for c in p));
        print(f"  {name:<32} win {W/30:5.1f}% | party HP lost {st.mean(L):4.1f}")
    print()
    for N, D in ((3, 2), (5, 3), (7, 3), (9, 4), (12, 4)):
        nights = 2 * N + D
        print(f"Round trip {N} days out, {D} at the site, {N} back ({nights} nights)")
        run("  no floor (old rule)", N=N, D=D, wttb=False)
        run("  Worn to the Bone", N=N, D=D)
        run("  Worn to the Bone + 2 safe nights per leg", N=N, D=D, safe_mid=2)
        print()
