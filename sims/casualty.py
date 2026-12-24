"""Explicit Draft U1 host for sims.positional. No policy or initiative loop."""
from contextlib import contextmanager
from .positional import engine, _load, _DRIVER, _CLEARED

for name in ("travel_v02", "travel_v02_validation", "travel_v02_stabilization"):
    _load(_DRIVER, name)
u = _load(_CLEARED, "evacuation")
events = _load(_CLEARED, "u1_events")
base = _load(_CLEARED, "test_host")
Evacuation, Gear, Camp = u.Evacuation, u.Gear, u.T.Camp
Unsupported, HostError = u.Unsupported, u.HostError


@contextmanager
def _atomic(host):
    """Journal the mutable session graph, preserving even external Fighter aliases.

    An action can be refused after a Ward, bandage or injury roll was applied.
    Restore the entire failed driver call, including nested inventories and logs.
    """
    saved = {}
    def remember(obj):
        if id(obj) in saved:
            return
        if isinstance(obj, (list, set, dict)):
            saved[id(obj)] = obj, obj.copy()
            for child in obj.values() if isinstance(obj, dict) else obj:
                remember(child)
        elif isinstance(obj, tuple):
            for child in obj:
                remember(child)
        elif hasattr(obj, "__dict__") and not callable(obj):
            remember(vars(obj))

    remember(host)
    rnd = engine.CUR_RND
    rng = engine.random
    if hasattr(rng, "getstate"):
        state = rng.getstate()
    else:
        remember(rng)  # fixed-input test tape
    try:
        yield
    except BaseException:
        engine.CUR_RND = rnd
        if hasattr(rng, "getstate"):
            rng.setstate(state)
        for obj, old in saved.values():
            obj.clear()
            if isinstance(obj, list):
                obj.extend(old)
            else:
                obj.update(old)
        raise


def _commands(actor, commands):
    for cmd in commands:
        if not isinstance(cmd, (tuple, list)) or not cmd:
            raise HostError("COMMAND")
        op, *args = cmd
        if op in ("prone", "grab", "incap") and args and args != [actor]:
            raise Unsupported(f"{op} is self-only")
        if op in ("start", "end", "next_round"):
            raise Unsupported("Driver owns turn boundaries")
        if op == "move":
            if len(args) not in (1, 2) or type(args[0]) is not int:
                raise HostError("DISTANCE")
            if len(args) == 2 and args[1] not in ("", "approach", "test", "push", "shove"):
                raise Unsupported("X06: unresolved terrain or displacement")
        if op in ("help", "join", "haul", "release", "sprint", "ward", "drop",
                  "recover", "stand", "interact") and args:
            raise HostError("UNEXPECTED_ARGUMENT")


class _Events(events.EvacuationEvents):
    def __init__(self, session, **kwargs):
        super().__init__(session, **kwargs)
        self.consumed = set()
        self.checked = {k: session.f[k].inj_thr for k in session.host.group}
        self.injury_dice = {r: u.Tape(*values) for (r, kind), values in self.rolls.items()
                            if kind == "injury"}
        self.original_attack = engine.attack
        self.target = None

    def _threshold(self, key, before, source, attacker, dice=None):
        """Count only new HP threshold events. A fall is a separate Ebb event."""
        x = self.session
        f = x.f[key]
        if f.inj_thr == self.checked[key]:
            return
        if f.inj_thr != self.checked[key] + 1 or len(f.thr_sizes) != f.inj_thr:
            raise HostError(f"THRESHOLD_LEDGER {key}")
        margin = f.thr_sizes[-1]
        try:
            if source == "native":
                tape = self.injury_dice.get(self.number)
                if tape is None or len(tape.values) < 2:
                    raise Unsupported("missing native Injury dice (d10, d100)")
                dice = (tape.die(10), tape.die(100))
            elif len(dice) != 2:
                raise Unsupported("expected scripted Injury dice (d10, d100)")
            location, severity = dice
            tape = u.Tape(location, severity)
            if key == "P":
                # The cleared strike already consumed the inline pair for P.
                if source == "native":
                    x.injury(margin, tape)
                    tape.finish()
            else:
                # Use the same table and immediate sheet effects as Evacuation.injury.
                record = u.S.Member(x.trav[key], f.hp, f.grit, f.focus)
                u.S.add_injury(record, tape, margin)
                tape.finish()
                (loc, level), = record.injuries.items()
                if (any(old == loc for old, _ in f.injuries + f.combat_injuries)
                        or u.S.rank(x.host.graves.get(key, {}).get(loc, "scar")) >= 2):
                    raise Unsupported("Repeated location needs resolved progression")
                engine._add_combat_injury(f, loc, ("light", "serious", "maiming")[level-1])
        except (KeyError, IndexError, ValueError, TypeError, Unsupported) as error:
            raise HostError(f"UNRESOLVED_THRESHOLD {key}: {error}") from error
        if len(f.combat_injuries) != before + 1:
            raise HostError(f"UNRESOLVED_THRESHOLD {key}: missing Injury record")
        loc, level = f.combat_injuries[-1]
        if loc != u.S.LOCATIONS[location-1] or (key == "P" and
                x.member.injuries.get(loc) != {"light": 1, "serious": 2, "maiming": 3}[level]):
            raise HostError(f"UNRESOLVED_THRESHOLD {key}: inconsistent Injury")
        if loc == "legs" and level != "light" and not hasattr(f, "u1_base_speed"):
            f.u1_base_speed = f._combat_injury_base["speed"]
        f.g = min(f.g, max(0, f.gmax - f.sund))
        f.focus = min(f.focus, f.focusmax)
        x.health_sync()
        self.checked[key] += 1
        self.emit("threshold_injury", actor=attacker, target=key, source=source,
                  round=x.round, margin=margin,
                  hit=f.inj_thr, threshold=f.wt, damage=f.wt+margin, dice=[location, severity],
                  location=loc, severity=level)

    def _verify_thresholds(self):
        for key, count in self.checked.items():
            if self.session.f[key].inj_thr != count:
                raise HostError(f"UNRESOLVED_THRESHOLD {key}: unverified hit")

    def _native_attack(self, attacker, victim, stats, committed=False):
        # Observe each real attack before any follow-up. Never retarget it.
        key = self._by_fighter[victim]
        if attacker is self.session.f["F"] and self.session.holders:
            if self.target is None:
                raise Unsupported("X03: supply a target for a screened patient")
            if key != self.target:
                raise Unsupported("X03: native target differs from declaration")
            self.consumed.add((self.number, "F"))
        before = len(victim.combat_injuries)
        result = self.original_attack(attacker, victim, stats, committed)
        if key in self.checked:
            self._threshold(key, before, "native", self._by_fighter[attacker])
        return result

    def _hit(self, actor, *args):
        x = self.session
        target = "P" if actor == "F" else actor
        if args and isinstance(args[0], str):
            target, *args = args
            if actor != "F" or target not in self.checked:
                raise Unsupported("X03: invalid scripted target")
        f = x.f[target]
        before = len(f.combat_injuries)
        # The established inline order is total, damage, responder, method,
        # then Injury location/severity and any separate patient fall dice.
        evidence = args[4:]
        try:
            result = x.strike(target, *(args if target == "P" else args[:4]))
        except (Unsupported, ValueError, IndexError, TypeError) as error:
            if f.inj_thr != self.checked[target]:
                raise HostError(f"UNRESOLVED_THRESHOLD {target}: {error}") from error
            raise
        if target != "P" and evidence and f.inj_thr == self.checked[target]:
            raise HostError("Unused Injury dice")
        self._threshold(target, before, "scripted", "F", evidence[:2] if target == "P" else evidence)
        return result

    def _actions(self, key):
        commands = self.actions.get((self.number, key))
        if commands is None:
            return False
        x = self.session
        if not x.do(key, "start"):
            raise HostError("Invalid turn start")
        for command in commands:
            op, *args = command
            try:
                if op == "push" and (key == "F" or len(args) != 1):
                    if (key != "F" or len(args) != 2 or args[0] not in x.holders
                            or self.ended or x.turns[key].incap):
                        raise Unsupported("X06: expected a resolved foe push on a holder")
                    ok = x.push(*args)
                elif op == "hit":
                    ok = self._hit(key, *args)
                else:
                    ok = x.do(key, *command)
            except (KeyError, IndexError, TypeError) as error:
                raise HostError("Malformed or incomplete U1 input") from error
            if not ok:
                raise RuntimeError(("Illegal U1 action", key, command))
            self._verify_thresholds()
            self.emit("action", actor=key, command=command)
        self.consumed.add((self.number, key))
        return True

    def turn_start(self, actor, stats):
        key = self._by_fighter[actor]
        x = self.session
        x._refresh_reach()
        commands = self.actions.get((self.number, key))
        self.target = None
        if commands and commands[0][0] == "native_target":
            # X03 stays closed. The supplied target must agree with the driver.
            if (key != "F" or len(commands) != 1 or len(commands[0]) != 2
                    or commands[0][1] not in x.holders or actor.grab or actor.held):
                raise Unsupported("X03: expected one declared native holder target")
            self.target = commands[0][1]
            self._positions = {k: x.f[k].pos for k in [*x.holders, "P"]}
        else:
            if commands is None and (key in x.holders or (key == "P" and x.holders)
                                     or actor.grab or actor.held):
                raise Unsupported("X06: supply held or linked movement explicitly")
            if super().turn_start(actor, stats):
                return True
        # Only the native slot uses the observer. The cleared scripted path
        # clones engine.attack with its own fixed dice and needs the original.
        engine.attack = self._native_attack
        return False

    def turn_end(self, actor, stats, route):
        engine.attack = self.original_attack
        self._verify_thresholds()
        if (route == "native" and self.session.p.down and self.session.ebb == "none"
                and (self.number, "fall") not in self.rolls):
            raise HostError("Missing native fall roll")
        super().turn_end(actor, stats, route)
        self._verify_thresholds()
        x = self.session
        x._refresh_reach()
        if any(x.f[k].down and x.f[k].hp <= 0 for k in x.host.group if k != "P"):
            raise Unsupported("Second Dying actor needs another patient session")

    def exit(self, stats):
        self._verify_thresholds()
        for tape in self.injury_dice.values():
            tape.finish()
        super().exit(stats)
        if any(commands and slot not in self.consumed for slot, commands in self.actions.items()):
            raise HostError("UNPLAYED_COMMAND")
        if self.session.pending_ebb:
            raise Unsupported("Missing due patient slot")


class Host(base.Host):
    """One casualty. Use the inherited contact, rest and overnight operations."""
    def __init__(self, session, run_id, *, clean_sheets=None):
        if not isinstance(session, Evacuation) or set(session.f) != set("RBMPF"):
            raise HostError("ROSTER")
        if any(not isinstance(f, engine.Fighter) for f in session.f.values()):
            raise HostError("FIGHTER_ENGINE")
        super().__init__(session, run_id, clean_sheets=clean_sheets)
        session._positional_reach.update(set(session.f) - {"P"})
        session._refresh_reach()

    def _fight(self, s1, s2, maxr, actions, rolls, end_after):
        x = self.session
        if self.state != "combat" or type(maxr) is not int or maxr < 1:
            raise HostError("FIGHT_PHASE")
        if set(s1) != {x.f[k] for k in self.group} or list(s2) != [x.f["F"]]:
            raise HostError("SIDES")
        if any((engine.GRAPPLE, engine.MOMENTUM, engine.TEMPO, engine.SHOVE_AI,
                engine.STABILIZE, engine.APPLY_COMBAT_INJURIES)):
            raise Unsupported("Use baseline combat flags")
        actions = {} if actions is None else actions
        rolls = {} if rolls is None else rolls
        for (r, key), cmds in actions.items():
            if key not in x.f or not 1 <= r <= maxr or not isinstance(cmds, (tuple, list)):
                raise HostError("UNSCHEDULED")
            _commands(key, cmds)
        if any(k not in ("end", "fall", "injury") or not 1 <= r <= maxr for r, k in rolls):
            raise HostError("ROLL_SLOT")
        if end_after is not None and (not isinstance(end_after, tuple) or len(end_after) != 2
                                      or end_after[1] not in x.f or not 1 <= end_after[0] <= maxr):
            raise HostError("END_SLOT")
        binding = _Events(x, actions=actions, rolls=rolls,
                          declare=lambda r, k: (r, k) == end_after,
                          observe=lambda kind, b, data: self.event(kind, **data))
        with _atomic(self):
            try:
                return engine.fight_pos(s1, s2, maxr, events=binding)
            finally:
                engine.attack = binding.original_attack

    def defeated(self):
        if self.state not in ("combat", "hidden"):
            raise HostError("ALREADY_CLOSED")
        return super().defeated()

    def new_fight(self):
        with _atomic(self):
            return super().new_fight()

    def outside_round(self, order, commands, rolls):
        # Only after leaving combat, with the host's resolved order.
        for key, cmds in commands.items():
            if not isinstance(cmds, (list, tuple)):
                raise HostError("COMMAND")
            _commands(key, cmds)
            if any(cmd[0] in ("hit", "push", "native_target") for cmd in cmds):
                raise Unsupported("Attack and push require a combat slot")
        with _atomic(self):
            return super().outside_round(order, commands, rolls)

    def march(self, hours, pace):
        with _atomic(self):
            return super().march(hours, pace)
