"""Test-only clock, encounter and rest authority. One patient, one road leg, one night.
An explicit GM signal means all foes are defeated and survivors can breathe.
No inference from combat results, a minute without contact, or one Tend.
"""
from collections import Counter
from copy import deepcopy
from dataclasses import asdict
from fractions import Fraction
from evacuation import E,T,S,LEVELS,Evacuation,HostError,RestNotice,Tape,Unsupported

def require(ok,reason):
    if not ok:raise HostError(reason)

class Host:
    def __init__(self,x,run_id,*,clean_sheets=None):
        require(isinstance(run_id,str) and run_id.strip(),'RUN_ID')
        self.run_id=run_id
        self.records={}
        self.used=Counter()
        self.log=[]
        self.sequence=self.minutes=0
        self.road=0
        self.slept=False
        self.closing=self.departing=False
        self.delivering=None
        self.group=tuple(i for i in x.f if i!='F')
        # Needed only if a location changes. Never replace the live Fighter.
        self.clean={i:deepcopy((clean_sheets or {}).get(i,x.f[i])) for i in self.group}
        self.graves={}
        self._open(x)

    def event(self,kind,**details):
        self.log.append(dict(sequence=len(self.log)+1,minute=self.minutes,session=self.sid,event=kind,**details))

    def _open(self,x):
        require(x.host is None and x.phase=='encounter','SESSION_REUSE')
        self.sequence+=1
        self.sid=f'{self.run_id}/S{self.sequence}'
        self.session=x
        x.host=self
        self.state='combat'
        self.played=False
        self.finishing_slot=False
        self.absent=self.quiet=0
        self.resting=()
        self.event('opened')

    @property
    def dying(self):
        x=self.session
        return x.ebb in LEVELS[:4] or any(x.f[i].hp<=0 and x.f[i].down for i in self.group if i!='P')

    @property
    def in_rounds(self):
        return self.state=='combat' or self.dying or self.finishing_slot

    def new_fight(self):
        require(self.state=='clear' and not self.dying and self.delivering is None,'FIGHT_PHASE')
        self.interrupt('new fight')
        old=self.session
        require(old.ebb!='dead','DEAD')
        x=Evacuation(old.f,old.gear,awake=old.awake,walk=old.walk,size=old.size,
                     ebb=old.ebb,travelers=old.trav)
        x.member=old.member
        x.rejoined=old.rejoined
        x.holders=old.holders.copy()
        x.support=old.support
        x._positional_reach=old._positional_reach.copy()
        for i,u in old.turns.items():
            for key in ('able','reach','trained','target','knows','incap'):
                setattr(x.turns[i],key,getattr(u,key))
        old.phase='closed'
        self._open(x)
        return x

    def _close(self,reason):
        require(self.state in ('combat','hidden'),'ALREADY_CLOSED')
        self.closing=True
        try:self.session.exit_combat(ended=True)
        finally:self.closing=False
        self.state='clear'
        self.event('encounter ended',reason=reason)
        return True

    def defeated(self):
        self.interrupt('separate rest required')
        return self._close('foes defeated and moment to breathe')

    def lose_contact(self):
        require(self.state=='combat','CONTACT_PHASE')
        self.state='hidden'
        self.absent=0
        self.event('contact lost')

    def regain_contact(self):
        require(self.state=='hidden','NO_OPEN_CONTACT_CLOCK')
        self.interrupt('regained contact')
        self.absent=0
        self.state='combat'
        self.event('same encounter resumed')

    def interrupt(self,reason):
        if self.resting:self.event('interrupted',reason=reason,quiet=self.quiet)
        self.resting=()
        self.quiet=0

    def start_rest(self,participants):
        ids=tuple(participants)
        require(not self.in_rounds and self.state in ('hidden','clear'),'REST_ROUNDS')
        require(not self.resting and self.session.ebb!='dead','REST_STATE')
        require(ids and all(type(i)==str and i in self.group for i in ids)
                and len(ids)==len(set(ids)),'REST_PARTICIPANTS')
        require(all(self.used[i]<2 for i in ids),'REST_LIMIT')
        self.resting=ids
        self.quiet=0
        self.event('brief started',participants=ids)

    def minute(self,*,stationary=True,quiet=True,eligible=True):
        require(self.state in ('hidden','clear'),'CLOCK_PHASE')
        if self.in_rounds:
            self.interrupt('rounds')
            raise HostError('REST_ROUNDS')
        require(all(type(k)==bool for k in (stationary,quiet,eligible)),'CLOCK_FLAGS')
        self.minutes+=1
        x=self.session
        # The host clock (never the completion notice) advances a wake delay.
        m=x.member
        if m.pending and m.pending!='mortal' and m.wake_delay>0:
            m.wake_delay=max(0,m.wake_delay-Fraction(1,60))
            if not m.wake_delay:
                x.awake=True
                x.p.hp=max(1,x.p.hp)
                x.health_sync()
                self.event('awake without rejoining')
        if not (stationary and quiet and eligible):self.interrupt('quiet, stationary or eligibility broken')
        if self.state=='hidden':
            self.absent+=1
            if self.absent==10:self._close('ten minutes without contact')
        if not self.resting:return
        self.quiet+=1
        if self.quiet<10:return
        require(self.state=='clear' and not self.in_rounds,'REST_PHASE')
        n=RestNotice(self.sid,f'{self.sid}/R{len(self.records)+1}',self.resting)
        self.records[n.rest]=n
        self.used.update(self.resting)
        self.resting=()
        self.quiet=0
        self.event('brief recorded',notice=asdict(n))
        self.delivering=n
        try:require(self.session.complete_brief_rest(n),'DELIVERY_FAILED')
        finally:self.delivering=None
        self.event('brief delivered',rest=n.rest)
        return n

    def outside_round(self,order,commands,rolls):
        """An explicit next round outside combat, using the GM-resolved order."""
        x=self.session
        require(self.state in ('hidden','clear') and self.dying,'NO_EBB_ROUND')
        require(len(order)==len(self.group) and set(order)==set(self.group),'ORDER')
        require(set(commands)<=set(order),'UNSCHEDULED')
        if any(x.f[i].down and x.f[i].hp<=0 for i in self.group if i!='P'):
            raise Unsupported('Second Dying actor requires a separate patient session')
        self.interrupt('rounds')
        hands=[k for k in order if k in ('R','B')]
        if x.pending_ebb and not self.played:x.order=hands
        else:x.begin_round(hands)
        self.played=True
        for i in order:
            if not self.dying:break
            if x.f[i].down and i!='P':continue
            self.finishing_slot=True
            try:
                x.do(i,'start')
                for cmd in commands.get(i,()):
                    require(cmd[0] not in ('start','end','next_round') and not x.f[i].down,'SCRIPT')
                    require(x.do(i,*cmd),'ILLEGAL')
                if i=='P':x.do(i,'end',*rolls)
                elif not x.f[i].down:x.script_end(i,Tape())
            finally:self.finishing_slot=False
            self.event('outside slot',actor=i,round=x.round,ebb=x.ebb)

    def march(self,hours,pace):
        require(self.state=='clear' and not self.in_rounds and not self.slept and not self.road,'MARCH_PHASE')
        require(type(hours) in (int,Fraction) and (hours*60)%1==0,'WHOLE_MINUTES')
        x=self.session
        self.departing=True
        try:require(x.leg(hours,pace),'MARCH_REFUSED')
        finally:self.departing=False
        self.interrupt('travel')
        self.road=Fraction(hours)
        self.minutes+=int(60*self.road)
        self.state='road'
        self.event('road',hours=str(hours),miles=str(x.miles))

    def overnight(self,camp,*,grave_dice=(),morning):
        """Stage rolls and validate before committing. This script has one night."""
        require(self.state in ('clear','road') and not self.dying and not self.slept,'NIGHT_PHASE')
        x=self.session
        require(x.ebb!='dead' and set(morning)==set(self.group),'NIGHT_PARTY')
        require(0<=camp.sleep_hours<=8 and camp.other_hours>=0,'NIGHT_INPUT')
        hours=Fraction(self.minutes,60)
        rough=bool(T.rest_failures(hours,camp))
        m=deepcopy(x.member)
        prior=m.pending
        if x.ebb=='stable' and not prior:raise HostError('MISSING_STABILIZATION')
        staged={i:T.rest(x.trav[i],hours,camp) for i in self.group}
        dice=Tape(*grave_dice)
        derived={}
        graves={}
        # Fixed dice are consumed in patient-first order, then in party order.
        for i in ('P',*(k for k in self.group if k!='P')):
            f=x.f[i]
            if i=='P':record=m
            else:
                record=S.Member(x.trav[i],f.hp,f.grit,f.focus)
                for loc,sev in f.injuries+f.combat_injuries:
                    if loc in record.injuries:raise Unsupported('Need resolved injury at '+loc)
                    record.injuries[loc]=dict(light=1,serious=2,maiming=3)[sev]
            for loc,level in tuple(record.injuries.items()):
                if level==3:
                    S.grave_wound(record,loc,dice)
                    del record.injuries[loc]
            if not record.grave:continue
            graves[i]=dict(record.grave)
            clean=self.clean[i]
            require(not (clean.injuries or clean.combat_injuries) and clean.A==f.A,'CLEAN_SHEET_REQUIRED')
            sheet=derived[i]=deepcopy(clean)
            for loc in sorted(set(record.injuries)|set(record.grave)):
                tier=max(record.injuries.get(loc,0),S.rank(record.grave.get(loc,'scar')))
                if tier:
                    severity='light' if tier==1 else 'serious'
                    E.apply_injury(sheet,loc,severity)
                    sheet.injuries.append((loc,severity))
        dice.finish()
        pools={}
        for i in self.group:
            f=x.f[i]
            sheet=derived.get(i,f)
            tape=Tape(*morning[i])
            g,b=tape.die(100),tape.die(100)
            tape.finish()
            hp=f.hp
            if i=='P' and prior:hp=max(1,hp)
            wake=hp
            denied=rough or (i=='P' and prior=='bleeding' and m.fall_day==1)
            if hp>0 and not denied:hp=min(sheet.hpmax,hp+E._normal_rest_hp(sheet))
            pools[i]=dict(before=f.hp,wake=wake,hp=hp,
                          grit=min(sheet.gritmax,f.grit+int(g<=sheet.A['Vigor'])),
                          focus=min(sheet.focusmax,f.focus+int(b<=sheet.A['Acuity'])))
        self.interrupt('overnight')
        self.minutes+=480
        self.slept=True
        self.state='clear'
        x.phase='outside rounds'
        x.trav.update(staged)
        x.member.injuries=m.injuries
        x.member.grave=m.grave
        self.graves=graves
        for i,sheet in derived.items():
            f=x.f[i]
            for field in E._INJURY_FIELDS:setattr(f,field,getattr(sheet,field))
            f.injuries=sheet.injuries
            f.combat_injuries=[]
            f._combat_injury_base=None
            f.g=min(f.g,f.gmax)
            f.u1_base_speed=self.clean[i].speed
        for i,v in pools.items():
            f=x.f[i]
            f.hp,f.grit,f.focus=v['hp'],v['grit'],v['focus']
        if prior:
            x.member.wake_delay=0
            x.awake=True
            if not rough:
                x.member.pending=None
                x.member.returned=True
                x.rejoined=True
                x.p.down=False
                x.ebb='none'
        # Core Rules 22, Rough night. Every overnight rest renews Brief
        # Rests. HP recovery and rejoining still require a qualifying night.
        self.used.clear()
        x.health_sync()
        self.event('overnight',rough=rough,pending_before=prior,pools=pools,
                   grave=graves,rejoined=x.rejoined)
        return pools
