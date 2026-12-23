"""Opt-in U1 sidecar. Operates on live, already initialized campaign Fighters.
No calls to Fighter.reset, autonomous combat, campaign policies or RNG here.
One casualty per session. Caller supplies legal event order and resolved geometry.
"""
from dataclasses import dataclass,field,asdict,replace
from fractions import Fraction
from types import FunctionType
from copy import copy
from bisect import bisect_left
import calibration_engine as E
import travel_v02 as T
import travel_v02_stabilization as S

class Unsupported(Exception): pass
class HostError(ValueError): pass

@dataclass(frozen=True)
class RestNotice:
    session: str
    rest: str
    participants: tuple[str,...]

BANDS=('Ordinary','Significant','Severe','Over')
LEVELS=('Grazed','Bleeding','Grievous','Mortal','dead')
class Tape:
    def __init__(self,*values): self.values=list(values)
    def randint(self,lo,hi):
        if not self.values:raise Unsupported('Missing scripted input')
        v=self.values.pop(0)
        if type(v)!=int or not lo<=v<=hi:raise ValueError((lo,v,hi))
        return v
    def die(self,n):return self.randint(1,n)
    def finish(self):
        if self.values:raise ValueError(('unused die',self.values))
@dataclass
class Gear:
    # Per-item rated Burden. The casualty's possessions always stay separate.
    worn:dict=field(default_factory=dict)
    pack:dict|None=None
    ground:dict|None=None
    weapon:bool=False
    def total(self):return sum(self.worn.values())+sum((self.pack or {}).values())
@dataclass
class Turn:
    major:int=1
    minor:int=1
    spent:int=0
    drop:bool=False
    able:bool=True
    reach:bool=True
    trained:bool=True
    target:int=60
    knows:bool=False
    incap:bool=False

def exercise_import():
    # A regression smoke check that never initializes a simulation or rolls a die.
    if Gear({'plate':4},{'food':1}).total()!=5: raise AssertionError('gear')

class Evacuation:
    def __init__(self,fighters,inventory,*,awake,walk,size,ebb='none',travelers=None):
        self.host=None
        self.receipts={}
        self.standing_at_start={}
        self.f=fighters
        self.gear=inventory
        self.turns={k:Turn() for k in self.f}
        self._positional_reach=set()
        self.p=self.f['P']
        self.awake,self.walk,self.size,self.ebb=awake,walk,size,ebb
        self.trav=travelers if travelers is not None else {i:T.Traveler(f.name,min(7,E.mod(f.A['Might'])+E.mod(f.A['Vigor']))) for i,f in self.f.items()}
        self.member=S.Member(self.trav['P'],self.p.hp,self.p.grit,self.p.focus)
        for loc,sev in self.p.injuries+self.p.combat_injuries:
            self.member.injuries[loc]=dict(light=1,serious=2,maiming=3)[sev]
        self.holders=[]
        self.support=False
        self.round=1
        self.order=['R','B']
        self.turn='R'
        self.team=False
        self.moved=set()
        self.phase='encounter'
        self.rolls=self.skillrolls=self.grave_score=self.wounds=self.saves=0
        self.pending_ebb=True if ebb in LEVELS[:4] else False
        self.patient_turn_ended=False
        self.miles=Fraction(0)
        self.leg_done=False
        self.last_checks=[]
        self.leg_roster=[]
        self.native_hits=0
        self.rejoined=ebb=='none'
        self.health_sync()
    def health_sync(self):
        self.member.hp=self.p.hp
        self.member.grit=self.p.grit
        self.member.focus=self.p.focus
        self.member.traveler=self.trav['P']
    def own(self,i):
        cap=self.f[i].A['Might']//5
        return bisect_left((cap,cap+4,cap+8),self.gear[i].total())
    def mode(self):
        if not self.holders:return 'none'
        if len(self.holders)==2:return 'pair'
        if self.support:return 'support'
        if self.own(self.holders[0])>=2 or self.size>0:return 'drag'
        return 'carry'
    def load(self,i):
        level=self.own(i)
        if i in self.holders:level=max(level,1 if self.mode() in ('pair','support') else 2)
        return level
    def speed(self,i,*,extra=None):
        f=self.f[i]
        if self.turns[i].incap or f.grab or f.held or f.imp or f.down or self.load(i)==3:return 0
        # D5. Only the engine's two defined bonuses have values.
        if extra is not None:raise Unsupported('X05: only defined native modifiers are supported')
        bonus=10*int(f.fleet>0)+5*int(E.MOMENTUM and E._doctrine(f)=='vanguard' and E.hold2(f))
        # Basic fighter.speed includes engine injury modifiers. A pre-halved leg
        # needs the unmodified base for flat-before-half composition.
        badleg=any(l=='legs' and s in ('serious','maiming') for l,s in f.injuries+f.combat_injuries)
        if badleg and not hasattr(f,'u1_base_speed'):raise Unsupported('Missing pre-injury Speed')
        base=f.u1_base_speed if badleg else f.speed
        base+=bonus
        base-=10*int(self.load(i)==2)+10*int(self.trav[i].fatigue>=2)
        return max(5,(base//(2 if f.slow or badleg else 1))//5*5)
    def left(self,i):return max(0,self.speed(i)*(2 if self.f[i].sprinted else 1)-self.turns[i].spent)
    def joint(self):
        ids=self.holders+(['P'] if self.support else [])
        return min((self.speed(i) for i in ids),default=0)
    def hands(self,i):return 2-int(i in self.holders)-int(self.gear[i].weapon)-int(self.f[i].shield)
    def able(self,i):
        a=self.f[i]
        return self.turns[i].able and not(a.down or a.prone or self.turns[i].incap) and self.own(i)<3
    def release(self,i):
        if i not in self.holders:return False
        self.holders.remove(i)
        self.support=False
        if self.holders and not self.able(self.holders[0]):self.holders.clear()
        return True
    def sync_conditions(self):
        # Combat 63, Wrestle. Only infer a release for an identified hold.
        foe=self.f.get('F')
        if foe is not None and foe.grabbing is not None:
            victim=foe.grabbing
            if victim.held is foe and (foe.down or self.turns['F'].incap
                                      or E.dist(foe,victim)>foe.reach):
                E.release(foe)
        for i in self.holders[:]:
            a=self.f[i]
            if a.prone or a.down or self.turns[i].incap:self.release(i)
        if self.support and not(self.awake and self.walk):self.release(self.holders[0])
    def take(self,i,method):
        u=self.turns[i]
        if (self.size is None and method=='haul') or u.able is None:raise Unsupported('X04: supply size and eligibility')
        if i=='P' or self.phase!='encounter' or not self.able(i) or not u.reach:return False
        if i not in self.holders and self.hands(i)<1:return False
        if method in ('help','join') and self.f[i].sprinted:raise Unsupported('Sprint before a switch to a restricted method')
        if method=='join':
            if not self.holders:raise Unsupported('X01')
            if not u.minor or self.support or i in self.holders or len(self.holders)!=1:return False
            u.minor=0
            self.holders.append(i)
        else:
            if self.holders and self.holders!=[i]:return False
            if method=='help':
                if not (u.minor and self.awake and self.walk):return False
                u.minor=0
            else:
                if not u.major:return False
                u.major=0
            self.holders=[i]
            self.support=method=='help'
        return True
    def _refresh_reach(self):
        # Legacy scripts supply reach directly until a push establishes distance.
        for k in self._positional_reach:
            self.turns[k].reach=E.dist(self.f[k],self.p)<=self.f[k].reach

    def push(self,i,feet):
        # D3/D3a. The caller supplies a resolved signed displacement.
        if (self.phase!='encounter' or type(feet)!=int or not feet or i not in self.holders
            or self.p.held or self.p.grab):
            raise Unsupported('X06: expected a resolved push on a hauler, bearer or supporter')
        if len(self.holders)==2:
            other=next(k for k in self.holders if k!=i)
            if self.turns[other].able is None or (self.able(other) and self.size is None):
                raise Unsupported('X04: supply solo eligibility and casualty size')
            self.release(i)
        elif not self.support:
            self.p.pos+=feet
            self._positional_reach.update(k for k in self.f if k!='P')
        self.f[i].pos+=feet
        self._positional_reach.add(i)
        self._refresh_reach()
        if self.support and not self.turns[i].reach:
            self.release(i)
        return True

    def advance(self,i,feet,terrain=''):
        if terrain in ('push','shove'):return self.push(i,feet)
        if terrain in ('forced','pull'):
            raise Unsupported('X06: forced movement')
        if i=='P' and self.holders:return False
        if self.phase!='encounter' or feet<=0 or feet>self.left(i) or self.turns[i].incap:return False
        carriers=[i]
        if i in self.holders:
            if self.p.grab or self.p.held:return False
            if self.mode()=='drag' and terrain not in ('','approach'):return False
            if self.support and self.turns[i].spent+feet>self.joint():return False
            if len(self.holders)==2:
                if i!=self.turn or self.team or self.moved.intersection(self.holders):return False
                if max(self.holders,key=self.order.index)!=i or feet>self.joint():return False
                self.team=True
                carriers=self.holders
            self.p.pos+=feet
        # An approach from the right travels toward the patient. Its cost is unsigned.
        step=feet
        if (terrain=='approach' and i in self._positional_reach
            and i not in self.holders and self.f[i].pos>self.p.pos):
            step=-feet
        for j in carriers:
            self.turns[j].spent+=feet
            self.f[j].pos+=step
            self.moved.add(j)
        if terrain=='approach' and i not in self._positional_reach:self.turns[i].reach=True
        self._refresh_reach()
        return True
    def begin_round(self,order):
        if self.pending_ebb:raise Unsupported('Resolve the outstanding patient turn before advancing a round')
        self.order=list(order)
        self.round+=1
        self.moved.clear()
        self.team=False
        self.pending_ebb=self.ebb in LEVELS[:4]
        self.patient_turn_ended=False
        for i,u in self.turns.items():
            u.spent=0
            self.f[i].sprinted=False
    def can_ward(self,i,method):
        f=self.f[i]
        if not f.ward or not f.react or f.down or f.ff or self.turns[i].incap:return False
        if method=='dodge':return bool(f.dodge and not(f.grab or f.held or f.prone))
        if method=='block':return bool(f.shield and f.block)
        if method=='parry':return bool(self.gear[i].weapon and f.g and f.parry)
        return False
    def grave(self,dice):
        loc=S.LOCATIONS[dice.die(10)-1]
        self.grave_score=dice.values[0]+20
        S.grave_wound(self.member,loc,dice)
        self.wounds+=1
    def injury(self,margin,dice,extra=0):
        before=dict(self.member.injuries)
        S.add_injury(self.member,dice,margin,extra)
        for loc,level in self.member.injuries.items():
            if before.get(loc)==level:continue
            if loc in before:raise Unsupported('Repeated injury requires rebuilding derived sheet')
            E._add_combat_injury(self.p,loc,('light','serious','maiming')[level-1])
            self.p.g=min(self.p.g,self.p.gmax)
            self.p.focus=min(self.p.focus,self.p.focusmax)
    def fall(self,dice):
        score=dice.die(100)+5*self.p.overkill+20*int(self.p.fall_ow)-3*E.tens(self.p.A['Vigor'])
        self.ebb=LEVELS[bisect_left((40,70,90),score)]
        self.p.hp=0
        self.awake=self.walk=self.rejoined=False
        self.p.prone=True
        self.p.react=self.p.ward=False
        self.pending_ebb=not self.patient_turn_ended
        self.sync_conditions()
    def stabilize(self,dice):
        level=self.ebb
        self.member.pending=level.lower()
        self.member.fall_day=1
        self.member.wake_delay=0 if level=='Mortal' else dice.die(4)
        if level=='Mortal':self.grave(dice)
        if level in ('Bleeding','Grievous'):self.injury(self.p.overkill,dice,30 if level=='Grievous' else 0)
        self.ebb='stable'
        self.p.down=True
        self.p.hp=0
        self.p.stab_at=self.round
        self.pending_ebb=False
        self.rejoined=False
        self.health_sync()
    def patient_end(self,*rolls,stats=None):
        d=Tape(*rolls)
        if self.patient_turn_ended:raise Unsupported('Duplicate patient turn end')
        self.patient_turn_ended=True
        if self.ebb in LEVELS[:4] and self.pending_ebb:
            die=d.die(6)
            self.rolls+=1
            self.pending_ebb=False
            j=LEVELS.index(self.ebb)
            if die<=(1,2,2,3)[j]:self.ebb=LEVELS[j+1]
            elif die==6 and j==0:self.stabilize(d)
            elif die==6 and j==1:self.ebb='Grazed'
        elif not self.p.down:
            self.script_end('P',d,stats)
        d.finish()
        self.health_sync()

    def script_end(self,i,dice,stats=None):
        """Native positional end effects for supplied turns only, once per slot."""
        f=self.f[i]
        if self.host and (self.host.session is not self or not self.host.in_rounds):raise HostError('NO_ROUNDS')
        if E.GRAPPLE or E.TEMPO or E.MOMENTUM:
            raise Unsupported('Scripted turn requires baseline combat flags')
        endured=f.endure>0
        if endured:f.endure-=1
        if f.bleed and not f.down and not endured:
            if stats is not None:stats['bleed_hp']+=f.bleed
            hp=FunctionType(E.hp_hit.__code__,dict(vars(E),CUR_RND=self.round,d=dice.die),argdefs=E.hp_hit.__defaults__)
            hp(f,f.bleed,breaks=E.BLEED_BREAKS,hit=False)
        if f.fleet>0:f.fleet-=1
        # A hostile Grab has its own release event. Neither the scripted
        # flag nor the linked hold expires with the target's turn.
        f.stag=f.ff=f.exp=f.imp=f.slow=f.shattered=False
        E._record_full_turn(f)
        if self.standing_at_start.get(i) and f.standing:
            f.standing=False
            f.down=True
        if i=='P' and f.down and self.ebb=='none':self.fall(dice)
        self.sync_conditions()
        dice.finish()

    def complete_brief_rest(self,notice=None,**legacy):
        """Accept a recorded completion only. Never award rest or move a clock."""
        if legacy or not isinstance(notice,RestNotice):raise HostError('REST_FORMAT')
        h=self.host
        if h is None or h.session is not self or h.sid!=notice.session:
            raise HostError('REST_SESSION')
        if type(notice.rest)!=str or not notice.rest:raise HostError('REST_ID')
        if notice.rest in self.receipts:
            if self.receipts[notice.rest]!=notice:raise HostError('REST_CONFLICT')
            return False
        if self.phase!='outside rounds' or h.in_rounds or h.dying:raise HostError('REST_PHASE')
        if h.records.get(notice.rest)!=notice or h.delivering!=notice:
            raise HostError('REST_UNCONFIRMED')
        for i in notice.participants:self.f[i].bleed=0
        self.receipts[notice.rest]=notice
        return True

    def care(self,i,op,*rolls):
        u=self.turns[i]
        a=self.f[i]
        if i in self.holders or not u.reach or not u.major or a.down or u.incap:return False
        if op in ('injury','hp'):return False # Rest procedures never enter the combat action adapter.
        dying=self.ebb in LEVELS[:4]
        if self.ebb=='dead' or (not dying and not self.p.bleed):return False
        if op=='bind' and not self.p.bleed:return False
        dice=Tape(*rolls)
        if op=='tend':
            if not u.trained:return False
            if dying:u.knows=True
            self.skillrolls+=1
            n=dice.die(100)
            success=n==1 or (n<100 and n<=u.target)
        else:
            if a.band<1:return False
            a.band-=1
            success=True
        u.major=0
        if success:
            # The condition is distinct from the severity and the pending nightly cost.
            self.p.bleed=0
            if dying and op!='bind':self.stabilize(dice)
        dice.finish()
        return True

    def strike(self,target,total,damage,responder='',method='',*rolls):
        """Scripted ordinary melee, final attack total. Shield/Dodge before roll.
        Positive-HP hits use the real attack code and HP pipeline on the target.
        No monkeypatches. Scoped function globals inject the dice, not the result.
        """
        if target not in self.f:raise Unsupported('X03: explicit target required')
        if not isinstance(responder,str) or (responder and responder not in self.f):
            raise Unsupported('X02: select a single responder')
        if method and method not in ('dodge','block','parry'):
            raise Unsupported('X02: no combined Ward calculation')
        patient=target=='P'
        victim=self.f[target]
        screen=self.holders if patient and self.holders else [target]
        defenses={i:self.f[i].df for i in screen}
        defense=max(defenses.values())
        react=bool(responder in screen and self.can_ward(responder,method))
        # D4. Exactly one eligible reaction applies to the higher screen.
        if react and method in ('dodge','block'):
            self.f[responder].react=False
            defense+=2 if method=='dodge' else self.f[responder].block
        hit=total>=defense
        if method=='parry':
            react=bool(react and hit and victim.g>0)
            if react:self.f[responder].react=False
        critical=total==defense
        tape=Tape(*rolls)
        route='threshold only'
        if hit and patient and self.ebb in LEVELS[:4] and damage is not None:
            self.ebb=LEVELS[LEVELS.index(self.ebb)+1]
            self.grave(tape)
            route='Ebb and native grave_wound'
        elif hit and damage is not None:
            if victim.down or victim.hp<=0:raise Unsupported('No ordinary hit on downed body')
            if victim.grabbing or victim.held or victim.standing or victim.exp:raise Unsupported('Nonordinary damage state')
            if E.APPLY_COMBAT_INJURIES or E.MOMENTUM or E.TEMPO:raise Unsupported('Use default campaign flags')
            if victim.hp<=damage and not victim.g and victim.grit and E.STAND:raise Unsupported('Stay Standing choice required')
            attacker=copy(self.f['F'])
            attacker.focus=0
            attacker.side=[attacker]
            dmgdie=damage-attacker.dmg
            dice=Tape(total-attacker.atk,dmgdie)
            stats=dict(att=0,hit=0,pc=0,oc=0,brk=None,rnd=self.round,exp_hp=0)
            # Temporary screen changes only the to-hit lookup. Recipient armor and
            # Guard remain native. Disable automatic personal defensive choices.
            fields=('df','prone','ward','gr','shotexp','stag','restrained')
            saved={k:getattr(victim,k) for k in fields}
            prior=victim.inj_thr
            try:
                victim.df=defense
                victim.ward=victim.prone=victim.shotexp=victim.stag=victim.restrained=False
                if react and method=='parry':victim.gr+=self.f[responder].parry
                # Preserve native hp_hit behavior while keeping the correct round stamp.
                hp=FunctionType(E.hp_hit.__code__,dict(vars(E),CUR_RND=self.round,d=dice.die),argdefs=E.hp_hit.__defaults__)
                native=FunctionType(E.attack.__code__,dict(vars(E),d=dice.die,hp_hit=hp),argdefs=E.attack.__defaults__)
                native(attacker,victim,stats)
                dice.finish()
            finally:
                for k,v in saved.items():setattr(victim,k,v)
            if not stats['hit']:raise AssertionError('Native attack disagrees with screen')
            critical=bool(stats['pc'])
            self.native_hits+=1
            route='calibration_engine.attack'
            if patient and victim.inj_thr>prior:self.injury(victim.thr_sizes[-1],tape)
            if patient and victim.down:self.fall(tape)
            self.sync_conditions()
        tape.finish()
        self.health_sync()
        return dict(used=react,hit=hit,defense=defense,precision=critical,target=victim.name,route=route)
    def do(self,i,op,*args):
        if self.host and (self.host.session is not self or not self.host.in_rounds):
            raise HostError('NO_ROUNDS')
        self.sync_conditions()
        f=self.f[i]
        u=self.turns[i]
        gear=self.gear[i]
        if self.phase=='travel':raise Unsupported('End of one-leg adapter')
        if op=='declare' and self.host:raise Unsupported('X02: name the single reaction on the attack')
        if op=='hit':return self.strike('P' if i=='F' else i,*args)
        if op in ('overpower','break_hostile_grab'):raise Unsupported('X07')
        if op=='push':return self.push(i,*args)
        if op in ('forced_move','displace'):raise Unsupported('X06')
        if op in ('transfer_patient_gear','infer_capacity'):raise Unsupported('X04')
        if op=='choose_target':raise Unsupported('X03')
        if op=='combined_ward':raise Unsupported('X02')
        if op=='next_round':
            self.begin_round(['R','B'] if args[0]=='B' else ['B','R'])
        elif op=='start':
            self.turn=i
            self.standing_at_start[i]=f.standing
            if not f.down and not u.incap:
                u.major=u.minor=1
                u.spent=0
                f.ward=f.sprinted=u.drop=False
                f.react=True
        elif op=='end':
            if i=='P':self.patient_end(*args)
            elif not f.down:self.script_end(i,Tape(*args))
        elif op in ('haul','help','join'):return self.take(i,op)
        elif op=='release':return self.release(i)
        elif op=='move':return self.advance(i,*args)
        elif op=='sprint':
            if (not u.major or f.grab or f.held or f.down or f.prone or f.nosprint or u.incap or
                (self.support and (i=='P' or i in self.holders)) or (len(self.holders)==2 and i in self.holders)):return False
            f.sprinted=True
            u.major=0
        elif op=='drop':
            if u.drop or gear.pack is None:return False
            gear.ground,gear.pack=gear.pack,None
            u.drop=True
        elif op=='recover':
            if gear.ground is None or not u.minor or gear.pack is not None:return False
            gear.pack,gear.ground=gear.ground,None
            u.minor=0
        elif op=='equipment':return 2-int(i in self.holders)-int(f.shield)>=args[0]
        elif op=='interact':
            if not u.minor:return False
            u.minor=0
        elif op=='ward':
            if not u.minor or not f.react or f.down or f.noward or f.readied or f.commit or u.incap:return False
            u.minor=0
            f.ward=True
        elif op=='probe_dodge':return self.can_ward(i,'dodge')
        elif op=='declare':
            if i not in self.holders or args[1]!='before' or not self.can_ward(i,args[0]):return False
            f.react=False
        elif op=='grab':f.grab=True
        elif op=='ungrab':
            # Host supplies an already resolved release or successful Escape.
            if f.held is not None and f.held.grabbing is f:E.release(f.held)
            f.grab=False
        elif op=='prone':f.prone=True
        elif op=='incap':
            u.incap=True
            u.major=u.minor=0
            f.ward=f.react=False
        elif op=='stand':
            if not f.prone:return False
            u.spent+=self.speed(i)//2
            f.prone=False
        elif op in ('hp','injury','tend','bandage','bind'):return self.care(i,op,*args)
        elif op!='inspect':raise Unsupported(op)
        self.sync_conditions()
        return True
    def exit_combat(self,*,ended):
        """The caller supplies the GM's decision. A handoff does not itself end an encounter."""
        if self.host and (self.host.session is not self or not self.host.closing):raise HostError('HOST_END_ONLY')
        self.phase='outside rounds' if ended else 'encounter'
        if ended:
            for f in self.f.values():
                f.sund=0
                f.g=f.gmax
                f.rallies=f.stands=0
        self.health_sync()
        return ended
    def leg(self,hours,pace):
        """One fresh-day, safe, supplied road leg. Refuse to extrapolate a missing rule."""
        if self.host and (self.host.session is not self or not self.host.departing):raise HostError('HOST_LEG_ONLY')
        self.sync_conditions()
        if self.phase!='outside rounds' or self.leg_done or not self.holders:return False
        if self.ebb=='dead' or self.p.grab or self.p.held:return False
        if self.ebb in LEVELS[:4]:return False # Stay in the round procedure.
        if any(f.bleed for i,f in self.f.items() if i!='F'):
            raise Unsupported('D1: end all party Bleeding before marching')
        if any(not self.able(i) or not self.speed(i) for i in self.holders):return False
        if self.mode()=='drag':raise Unsupported('No overland drag extrapolation')
        if not 0<hours<=8:raise Unsupported('Outside short leg envelope')
        participants=[i for i in self.f if i!='F']
        if any(self.trav[i].food_hours or self.trav[i].water_hours or self.trav[i].food_deprived or
               self.trav[i].water_deprived for i in participants):raise Unsupported('Nonfresh supply clock')
        walkers=[i for i in participants if i!='P' or self.support]
        if any((self.f[i].down or self.trav[i].fatigue==5 or not self.speed(i)) for i in walkers):return False
        if any(self.load(i)>dict(cautious=2,normal=1,hurried=0)[pace] for i in walkers):return False
        if self.ebb=='stable' and not self.awake and self.member.pending!='mortal' and (not self.member.wake_delay or hours>=self.member.wake_delay):
            raise Unsupported('Split at wake or recovery boundary')
        if T.march_schedule(hours,pace):raise Unsupported('Requires separate marching blocks')
        def no_save(*args):raise AssertionError('Unscheduled save')
        leg=T.resolve_leg([self.trav[i] for i in walkers],T.Day(hours,pace),no_save)
        if leg.halted:raise Unsupported('Collapse during handoff')
        self.trav.update(zip(walkers,leg.party,strict=True))
        self.last_checks=[c.name for c in leg.checks]
        self.leg_roster=[t.name for t in leg.party]
        self.miles+=3*T.progress(leg.hours,pace,'road')
        if self.ebb=='stable' and not self.awake and self.member.pending!='mortal':self.member.wake_delay-=hours
        self.leg_done=True
        self.phase='travel'
        self.health_sync()
        return True

