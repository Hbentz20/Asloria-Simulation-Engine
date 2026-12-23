"""Single opt-in binding for the positional driver. No policy, RNG, or I5 expectations.

An order is a tuple of actual Fighters. Supply U1 actions or leave a slot
to the engine. Only an explicit declaration ends combat. Outside slots
use the already resolved order. All dice for the adapter are caller inputs.
"""
from evacuation import Tape, Unsupported, HostError

class EvacuationEvents:
    def __init__(self, session, *, actions, declare, rolls, departure=(),
                 observe=None, on_declared=None):
        self.session = session
        self._by_fighter = {v:k for k,v in session.f.items()}
        self._patient = session.p
        self._member = session.member
        self.actions = actions       # (round, key) -> sequence of (verb, *args)
        self.declare = declare       # (round, just-completed key or None) -> bool
        self.rolls = rolls           # (round, "fall" or "end") -> tuple of dice
        self.departure = departure   # ordered requests (duration, pace)
        self.observe = observe or (lambda *args:None)
        self.on_declared = on_declared
        self.order = ()
        self.number = 0
        self.ended = False
        self.attached = False
        self.seen = set()
        self.legs = []
        self.last = None

    def emit(self, kind, **payload):
        x = self.session
        if x.p is not self._patient or x.member is not self._member or any(
                x.f[key] is not a for a,key in self._by_fighter.items()):
            raise RuntimeError("Detached evacuation state")
        self.observe(kind, self, payload)

    def attach(self, actors):
        x = self.session
        if x.host and (x.host.session is not x or not x.host.in_rounds or self.departure):
            raise HostError('Host owns rounds and departure')
        if self.attached or x.phase != 'encounter' or x.p is not x.f['P']:
            raise ValueError('Expected a fresh binding to a live session')
        if len(actors)!=len(self._by_fighter) or set(actors)!=set(self._by_fighter):
            raise ValueError('Roster differs from initialized session')
        self.attached = True
        self.emit('attached')

    def initiative(self, order, number):
        if number != self.number+1:
            raise ValueError('Round sequence')
        self.number = number
        self.order = order
        ids = [self._by_fighter[c] for c in order]
        hands = [k for k in ids if k in ('R','B')]
        if number == 1 and not (self.session.host and self.session.host.played):
            self.session.order = hands
        else:
            self.session.begin_round(hands)
        if self.session.host:self.session.host.played=True
        self.emit('initiative', order=ids, round=number)

    def _actions(self, key):
        x = self.session
        cmds = self.actions.get((self.number,key))
        if cmds is None:
            return False
        if not x.do(key,'start'):
            raise RuntimeError('Invalid turn start')
        for command in cmds:
            if command[0] in ('end','start','next_round'):
                raise Unsupported('Turn boundaries belong to the driver')
            if not x.do(key,*command):
                raise RuntimeError(('Illegal U1 action', key, command))
            self.emit('action', actor=key, command=command)
        return True

    def turn_start(self, actor, stats):
        key = self._by_fighter[actor]
        if actor.down or self.ended:
            raise RuntimeError('No regular turn')
        if self._actions(key):
            return True
        x = self.session
        if x.holders and key == 'F':
            raise Unsupported('X03: supply a target for a screened patient')
        # Native actions may continue, but cannot silently separate a held pair.
        self._positions = {k:x.f[k].pos for k in [*x.holders,'P']} if x.holders else {}
        return False

    def encounter_boundary(self, stats):
        if not self.ended and self.declare(self.number, self.last):
            x = self.session
            self.emit('before_declaration')
            self.ended = x.host.defeated() if x.host else x.exit_combat(ended=True)
            self.emit('declared')
            if self.on_declared is not None:
                self.on_declared(x)

    def turn_end(self, actor, stats, route):
        x = self.session
        key = self._by_fighter[actor]
        slot = self.number, key
        if slot in self.seen:
            raise RuntimeError('Duplicate native turn end')
        self.seen.add(slot)
        self.last = key
        if x.host and x.host.session is not x:raise HostError('STALE_BINDING')
        if x.host and not x.host.in_rounds:
            # The clock has stopped. Empty residual slots cannot deal damage.
            return
        if route=='native':
            if any(x.f[k].pos != pos for k,pos in self._positions.items()):
                raise Unsupported('X06: unaccounted native displacement during evacuation')
            # The driver already resolved ordinary damage and active Bleeding.
            # Detect a new fall once, before deciding whether this patient slot is due.
            if x.p.down and x.ebb=='none':
                if key=='P':
                    x.patient_turn_ended=True
                d = Tape(*self.rolls[self.number,'fall'])
                x.fall(d)
                d.finish()
                x.health_sync()
                self.emit('fall', actor=key, overkill=x.p.overkill)
            x.native_hits = stats['hit']
        x.sync_conditions()
        if key=='P':
            if route in ('skipped','outside'):
                x.do('P','start')
            if route=='native' and not x.pending_ebb:
                # An ordinary live turn already received its engine end effects.
                x.patient_turn_ended=True
                x.health_sync()
            else:
                supplied = self.rolls.get((self.number,'end'),())
                if x.host:x.patient_end(*supplied,stats=stats)
                else:x.do("P","end",*supplied)  # preserve the archived unhosted counters
        elif route=='supplied':
            x.script_end(key,Tape(),stats)
        elif route=='outside':
            if x.host is None:self._actions(key)
            elif not actor.down and key!='F':
                # A successful stabilization can close rounds during this slot.
                x.host.finishing_slot=True
                try:
                    if not self._actions(key):x.do(key,'start')
                    x.script_end(key,Tape(),stats)
                finally:x.host.finishing_slot=False
        self.emit('turn_end', actor=key, route=route, round=self.number)
        if not self.ended:
            self.encounter_boundary(stats)

    def exit(self, stats):
        x = self.session
        self.emit('exit', declared=self.ended)
        if not self.ended:
            return
        if x.host:return  # host owns subsequent rounds and explicit march
        if x.pending_ebb or (self.number,'P') not in self.seen:
            raise Unsupported('Missing patient boundary before handoff')
        for hours,pace in self.departure:
            self.emit('travel_request', hours=hours, pace=pace)
            accepted = x.leg(hours,pace)
            self.legs.append(accepted)
            self.emit('travel_response', hours=hours, pace=pace, accepted=accepted)

