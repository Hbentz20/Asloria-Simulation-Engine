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


def _commands(commands):
    for cmd in commands:
        if not isinstance(cmd, (tuple, list)) or not cmd:
            raise HostError("COMMAND")
        op, *args = cmd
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
    def _actions(self, key):
        # A downed actor or an already closed round cannot silently accept a command.
        try:
            used = super()._actions(key)
        except (KeyError, IndexError, TypeError) as error:
            raise HostError("Malformed or incomplete U1 input") from error
        if used:
            self.consumed.add((self.number, key))
        return used

    def turn_start(self, actor, stats):
        key = self._by_fighter[actor]
        x = self.session
        x._refresh_reach()
        if (self.number, key) not in self.actions:
            if key in x.holders or (key == "P" and x.holders) or actor.grab or actor.held:
                raise Unsupported("X06: supply held or linked movement explicitly")
        return super().turn_start(actor, stats)

    def turn_end(self, actor, stats, route):
        super().turn_end(actor, stats, route)
        x = self.session
        x._refresh_reach()
        if any(x.f[k].down and x.f[k].hp <= 0 for k in x.host.group if k != "P"):
            raise Unsupported("Second Dying actor needs another patient session")

    def exit(self, stats):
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
            _commands(cmds)
        if any(k not in ("end", "fall") or not 1 <= r <= maxr for r, k in rolls):
            raise HostError("ROLL_SLOT")
        if end_after is not None and (not isinstance(end_after, tuple) or len(end_after) != 2
                                      or end_after[1] not in x.f or not 1 <= end_after[0] <= maxr):
            raise HostError("END_SLOT")
        binding = _Events(x, actions=actions, rolls=rolls,
                          declare=lambda r, k: (r, k) == end_after,
                          observe=lambda kind, b, data: self.event(kind, **data))
        binding.consumed = set()
        with _atomic(self):
            return engine.fight_pos(s1, s2, maxr, events=binding)

    def defeated(self):
        if self.state not in ("combat", "hidden"):
            raise HostError("ALREADY_CLOSED")
        return super().defeated()

    def new_fight(self):
        with _atomic(self):
            return super().new_fight()

    def outside_round(self, order, commands, rolls):
        # Only after leaving combat, with the host's resolved order.
        for cmds in commands.values():
            if not isinstance(cmds, (list, tuple)):
                raise HostError("COMMAND")
            _commands(cmds)
        with _atomic(self):
            return super().outside_round(order, commands, rolls)

    def march(self, hours, pace):
        with _atomic(self):
            return super().march(hours, pace)
