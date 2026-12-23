"""Fixed-input acceptance. The supplied initiative tape always orders R, B, M, P, F."""
from dataclasses import replace
import evacuation as U
from u1_events import EvacuationEvents
from fixtures import fixture,snapshot
from evacuation import E,T,Tape,RestNotice,HostError,Unsupported
from copy import deepcopy

def run(accept,check,H,save):
    rows=[]
    logs={}
    def test(code,expected,actual):
        passed=expected==actual
        rows.append(dict(id=code,expected=expected,observed=actual,status='PASS' if passed else 'FAIL'))
        if not passed:
            save('failure.json',rows)
            raise AssertionError(rows[-1])
    def rejects(code,expected,fn):
        try:fn()
        except (HostError,Unsupported,RuntimeError) as e:got=str(e).split(':')[0]
        else:got='accepted'
        test(code,expected,got)
    def host(code,profile='Solo',patient='Walk',**kw):
        x=fixture(profile,patient,**kw)
        h=H.Host(x,code)
        logs[code]=h.log
        return h,x
    def battle(x,actions=None,rolls=None,declare=None,order='RBMPF',departure=()):
        acts={(1,i):[] for i in order}
        for k,v in (actions or {}).items():acts[1,k]=v
        def trace(kind,b,payload):
            if x.host:
                x.host.event(kind,**payload)
        b=EvacuationEvents(x,actions=acts,rolls=rolls or {},departure=departure,
            declare=lambda r,last:bool(declare and declare==last),observe=trace)
        tape=accept.FixedDice([(20,20-4*order.index(i)) for i in 'RBMPF'])
        with accept.script(E,tape):
            _,st=E.fight_pos([x.f[i] for i in 'RBMP'],[x.f['F']],maxr=1,events=b)
        return st,b
    def minutes(h,n=10,**flags):
        note=None
        for _ in range(n):note=h.minute(**flags) or note
        return note
    def brief(h,group='RBMP'):
        h.start_rest(group)
        return minutes(h)
    def morning(h,sleep=6,dice=()):
        return h.overnight(T.Camp(sleep_hours=sleep),grave_dice=dice,
                           morning={i:(35,45) for i in h.group})
    def bleeds(x):return [x.f[i].bleed for i in 'RBMP']
    def refusal(x):
        return battle(x,{'R':[('join',)]})
    before=(E._POSITION_EVENTS.get(),E.MOVE,E.PRONE_ATK)
    x=fixture()
    init=snapshot(x)
    rejects('X01 simultaneous lift','X01',lambda:refusal(x))
    test('CLEAN-EX',[True]*3,[before==(E._POSITION_EVENTS.get(),E.MOVE,E.PRONE_ATK),snapshot(x)==init,
         check.legacy(E,[17,4],0,False)==check.legacy(check.original(),[17,4],0,False)])
    x=fixture('Pair','Fall',R_ward=True,B_ward=True)
    rejects('X02 no stacking','X02',lambda:x.strike('P',17,None,['R','B'],'dodge'))
    z=x.strike('P',17,None,'R','dodge')
    test('D4 lower Dodge',[18,True,False,False,True],[z['defense'],z['used'],z['hit'],x.f['R'].react,x.f['B'].react])
    z=x.strike('P',17,None,'R','dodge')
    test('D4 spent reaction',[16,False,True],[z['defense'],z['used'],z['hit']])
    x=fixture('Pair','Walk',R_shield=True,R_ward=True)
    z=x.strike('P',18,None,'R','block')
    test('D4 lower Block',[19,False],[z['defense'],z['hit']])
    x=fixture('Solo')
    ev=EvacuationEvents(x,actions={},declare=lambda *_:False,rolls={})
    ev.attach(tuple(x.f.values()))
    ev.initiative(tuple(x.f.values()),1)
    rejects('X03 unchosen target','X03',lambda:ev.turn_start(x.f['F'],{}))
    rejects('X04 unknown size','X04',lambda:fixture(P_size=None).do('R','haul'))
    rejects('X04 gear','X04',lambda:x.do('R','transfer_patient_gear'))
    rejects('X05 undefined modifier','X05',lambda:x.speed('R',extra='unknown'))
    rejects('X06 generic force','X06',lambda:x.do('B','move',5,'forced'))
    rejects('X06 casualty pull','X06',lambda:x.do('P','move',5,'pull'))
    rejects('X07 hostile contest','X07',lambda:fixture('Solo',P_grip=True).do('R','overpower'))
    x=fixture('Solo',R_slow=True)
    x.f['R'].fleet=1
    test('D5 (30-10+10)/2',15,x.speed('R'))
    x.f['R'].speed=27
    test('D5 round down',10,x.speed('R'))
    x.f['R'].speed=5
    test('D5 minimum',5,x.speed('R'))
    x.f['R'].grab=True
    test('D5 immobilized',0,x.speed('R'))
    x=fixture('Solo')
    x.do('R','move',5)
    x.do('R','push',-10)
    test('D3 Haul push',[-5,-5,5,15,['R']], [x.f['R'].pos,x.p.pos,x.turns['R'].spent,x.left('R'),x.holders])
    x=fixture('Pair')
    x.do('R','push',10)
    test('D3 pair release',[['B'],10,0,0,0,[],False],[list(x.holders),x.f['R'].pos,x.p.pos,x.f['B'].pos,
        x.turns['R'].spent,sorted(x.moved),x.team])
    test('Pair survivor becomes a Severe solo hauler',['carry',2,15,0],
         [x.mode(),x.load('B'),x.speed('B'),x.turns['B'].spent])
    test('Surviving bearer can continue',[True,True,5,5,10],
         [x.do('B','start'),x.do('B','move',5),x.f['B'].pos,x.p.pos,x.f['R'].pos])
    x=fixture('Pair',B_able=False)
    x.do('R','push',10)
    test('Pair survivor ineligible alone',[[],'none',0,0,10],
         [x.holders,x.mode(),x.p.pos,x.f['B'].pos,x.f['R'].pos])
    x=fixture('Pair',R_burden=17)
    x.do('B','push',-5)
    test('Pair survivor over capacity',[[],'none',3,0],[x.holders,x.mode(),x.load('R'),x.p.pos])
    x=fixture('Help','Walk')
    original=snapshot(x)
    rejects('X06 unresolved Support pull','X06',lambda:x.do('R','move',5,'pull'))
    test('Support pull refusal preserves state',True,snapshot(x)==original)
    x=fixture('None','Walk')
    battle(x,{'R':[('help',),('move',5),('push',-10)]})
    test('D3a native Support push after a 5 ft walk',
         ['none',[],False,-5,5,5,25,0,1,0,0],
         [x.mode(),x.holders,x.support,x.f['R'].pos,x.p.pos,x.turns['R'].spent,
          x.left('R'),x.turns['R'].minor,x.turns['R'].major,x.load('R'),x.turns['P'].spent])
    x=fixture('Solo')
    x.do('R','push',5)
    test('D3 push does not consume later team move',[True,True,True,10],
         [x.do('B','start'),x.do('B','join'),x.do('B','move',5),x.p.pos])
    x=fixture(patient='Walk',P_bleed=2)
    a=x.do('M','tend',61)
    q=x.p.bleed
    x.do('B','start')
    b=x.do('B','tend',60)
    x.do('P','end')
    test('BL-T',[True,2,True,0,6,0],[a,q,b,x.p.bleed,x.p.hp,x.rolls])
    h,x=host('day','None',P_bleed=1,R_guard=1)
    r=x.f['R']
    r.bleed=2
    r.sund=2
    r.stag=r.exp=r.ff=r.shattered=r.slow=True
    r.fleet=1
    x.f['B'].bleed=1
    x.f['M'].bleed=3
    ids=x,x.p,x.member,x.gear
    stats,binding=battle(x,{'R':[('haul',)]})
    test('D1 bearer tick plus party',[8,9,7,5,7,1,0],[r.hp,x.f['B'].hp,x.f['M'].hp,x.p.hp,stats['bleed_hp'],r.g,x.turns['R'].major])
    test('Script expiration',[False]*5+[0],[r.stag,r.exp,r.ff,r.shattered,r.slow,r.fleet])
    rejects('Duplicate turn','Duplicate native turn end',lambda:binding.turn_end(r,stats,'supplied'))
    rejects('Premature notice','REST_PHASE',lambda:x.complete_brief_rest(RestNotice(h.sid,'early',('P',))))
    rejects('Automatic departure','Host owns rounds and departure',lambda:battle(x,departure=((1,'cautious'),)))
    rejects('Direct termination','HOST_END_ONLY',lambda:x.exit_combat(ended=True))
    h.lose_contact()
    h.start_rest('RBMP')
    minutes(h,9)
    test('D1 pause D2 nine',[8,5,1,2,'encounter',0,0],[r.hp,x.p.hp,r.g,r.sund,x.phase,len(h.records),h.used['R']])
    h.regain_contact()
    test('D2 same encounter',[True,1,2,0,[2,1,3,1]],[h.session is x,r.g,r.sund,h.absent,bleeds(x)])
    battle(x)
    test('D1 resumed',[6,8,4,4,2],[r.hp,x.f['B'].hp,x.f['M'].hp,x.p.hp,x.round])
    h.lose_contact()
    rest=brief(h)
    test('D2 overlap',[19,6,0,1,'outside rounds',[0]*4,6,4,False],
        [h.minutes,r.g,r.sund,h.used['R'],x.phase,bleeds(x),r.hp,x.p.hp,bool(x.member.returned)])
    test('D2 order',['encounter ended','brief recorded','brief delivered'],[v['event'] for v in h.log[-3:]])
    test('No rest side effects',[True,True,True,True],[v is w for v,w in zip(ids,(x,x.p,x.member,x.gear))])
    r.bleed=1
    test('BL-R repeat',[False,1,19,1],[x.complete_brief_rest(rest),r.bleed,h.minutes,h.used['R']])
    rejects('Changed participants','REST_CONFLICT',lambda:x.complete_brief_rest(replace(rest,participants=('P',))))
    rejects('Fabricated notice','REST_UNCONFIRMED',lambda:x.complete_brief_rest(replace(rest,rest='other')))
    rejects('Boolean notice','REST_FORMAT',lambda:x.complete_brief_rest(qualified=True))
    rejects('Cross session','REST_SESSION',lambda:x.complete_brief_rest(replace(rest,session='other')))
    rejects('D1 bearer cannot march','D1',lambda:h.march(1,'cautious'))
    brief(h)
    rejects('Rest limit','REST_LIMIT',lambda:h.start_rest('RBMP'))
    h.march(1,'cautious')
    test('Day march',['9/4',89,4,True],[str(x.miles),h.minutes,x.p.hp,x.member is ids[2]])
    morning(h)
    test('Day overnight',[569,6,8,0],[h.minutes,x.p.hp,r.hp,h.used['P']])
    rejects('Second night','NIGHT_PHASE',lambda:morning(h))
    old=x
    x=h.new_fight()
    test('New session',[False,True,True,True],[x is old,x.p is old.p,x.member is old.member,x.gear is old.gear])
    rejects('Old session action','NO_ROUNDS',lambda:old.do('R','move',5))
    rejects('Old receipt','REST_SESSION',lambda:x.complete_brief_rest(rest))
    h.defeated()
    brief(h)
    test('Rest limit renewed',1,h.used['P'])
    h,x=host('defeated',P_bleed=2)
    x.f['R'].bleed=1
    x.f['M'].bleed=1
    battle(x,declare='R')
    test('Defeat stops residual slots',[0,6,10,1,0],[h.minutes,x.p.hp,x.f['M'].hp,x.f['M'].bleed,len(h.records)])
    test('Defeated party Guard refreshed before isolated probe',[6,6,0],[x.p.g,x.p.gmax,h.minutes])
    # Artificial sentinel AFTER the encounter refresh. Only tests notice side effects.
    x.p.g=2
    h.start_rest('RP')
    minutes(h,9)
    h.minute(quiet=False)
    test('Noise interruption',[0,0,2,2],[h.used['P'],len(h.records),x.p.bleed,x.p.g])
    rejects('Unknown participant','REST_PARTICIPANTS',lambda:h.start_rest(('Z',)))
    rejects('Repeat participant','REST_PARTICIPANTS',lambda:h.start_rest(('P','P')))
    brief(h,'RP')
    test('Subset, no Guard, HP or pool grant',[[0,0,1,0],2,6,1,0,20],
         [bleeds(x),x.p.g,x.p.hp,h.used['P'],h.used['M'],h.minutes])
    h,x=host('moving',P_bleed=1,R_guard=0)
    h.lose_contact()
    h.start_rest('RP')
    minutes(h,9)
    h.minute(stationary=False)
    test('Moving out of contact',[6,1,0,'clear'],[x.f['R'].g,x.p.bleed,len(h.records),h.state])
    rejects('Patient cannot march','D1',lambda:h.march(1,'cautious'))
    h,x=host('separate',P_bleed=2)
    x.f['R'].endure=1
    x.f['R'].bleed=2
    battle(x,declare='F')
    test('Endure and patient tick',[10,0,4],[x.f['R'].hp,x.f['R'].endure,x.p.hp])
    test('All foes defeated, before separate rest',['clear',0,6,6,2,0,0],
         [h.state,h.minutes,x.p.g,x.p.gmax,x.p.bleed,len(h.records),h.used['P']])
    h.start_rest(h.group)
    minutes(h,9)
    test('Defeated minute nine, no reward',[9,6,2,0,0],
         [h.minutes,x.p.g,x.p.bleed,len(h.records),h.used['P']])
    notice=h.minute()
    test('Defeated minute ten, separate notice',[10,6,4,0,1,1,True],
         [h.minutes,x.p.g,x.p.hp,x.p.bleed,len(h.records),h.used['P'],notice==x.receipts[notice.rest]])
    test('Defeated then ten minutes',[10,0,0],[h.minutes,x.f['R'].bleed,x.p.bleed])
    h,x=host('dying','Solo','Fall',P_ebb='Grazed')
    x.f['R'].bleed=2
    battle(x,rolls={(1,'end'):(3,)},declare='F')
    test('Dying keeps rounds',[1,True,8],[x.rolls,h.in_rounds,x.f['R'].hp])
    rejects('Dying blocks rest','REST_ROUNDS',lambda:h.start_rest('RP'))
    rejects('Dying rejects notice','REST_PHASE',lambda:x.complete_brief_rest(RestNotice(h.sid,'pending',('P',))))
    rejects('Dying blocks clock','REST_ROUNDS',lambda:h.minute())
    h.outside_round('RBMP',{},(6,4))
    test('D1 outside round',[2,False,6,'stable',4],[x.rolls,h.in_rounds,x.f['R'].hp,x.ebb,x.member.wake_delay])
    brief(h)
    test('Stable remains inactive',[False,0,False,0],[x.rejoined,x.p.hp,x.member.active,x.f['R'].bleed])
    h,x=host('hostile_grab')
    x.f['R'].stag=True
    battle(x,{'R':[('grab',)],'P':[('grab',)]})
    test('Scripted bearer Grab outlasts Staggered',[True,False,0,['R'],False],
         [x.f['R'].grab,x.f['R'].stag,x.speed('R'),list(x.holders),x.do('R','move',5)])
    battle(x)
    test('Both Grabs persist into next round',[True,True,0,0],
         [x.f['R'].grab,x.p.grab,x.speed('R'),x.p.pos])
    x.do('R','ungrab')
    test('Patient Grab alone still prevents evacuation',[20,False,0],
         [x.speed('R'),x.do('R','move',5),x.p.pos])
    x.do('P','ungrab')
    test('Resolved releases restore voluntary movement',[True,5,5],
         [x.do('R','move',5),x.f['R'].pos,x.p.pos])
    h,x=host('linked_grab')
    x.f['F'].grabbing=x.p
    x.p.held=x.f['F']
    battle(x)
    test('Linked hostile Grab persists',[True,True,False],
         [x.p.held is x.f['F'],x.f['F'].grabbing is x.p,x.do('R','move',5)])
    E.release(x.f['F'])
    test('Hostile releases linked hold',[True,True,5],
         [x.p.held is None,x.do('R','move',5),x.p.pos])
    h,x=host('release')
    x.f['R'].bleed=2
    x.f['R'].hp=2
    battle(x)
    test('Incapacitated bearer releases',[0,True,[],True],[x.f['R'].hp,x.f['R'].down,x.holders,h.dying])
    h,x=host('bind',P_bleed=1)
    battle(x,{'M':[('bind',)]},order='RPMBF')
    test('BL-B',[5,0,0],[x.p.hp,x.p.bleed,x.f['M'].band])
    for sleep in (6,5):
        h,x=host('mortal'+str(sleep),'None','Fall',P_ebb='Mortal',P_bleed=1)
        battle(x,{'R':[('haul',)],'M':[('bandage',3,10)]},declare='F')
        m=x.member
        test('Mortal stabilized '+str(sleep),['mortal',0,0,False,0,'scar'],[m.pending,m.hp,m.wake_delay,x.rejoined,x.p.bleed,m.grave['torso']])
        first_notice=brief(h)
        brief(h)
        test('Two used before sleep '+str(sleep),[2]*4,[h.used[i] for i in h.group])
        rejects('Third refused before sleep '+str(sleep),'REST_LIMIT',lambda:h.start_rest(h.group))
        h.march(1,'cautious')
        test('Mortal transported '+str(sleep),[0,0,False,False,'9/4',True],
             [m.hp,m.wake_delay,x.awake,m.active,str(x.miles),x.member is m])
        pools=morning(h,sleep)
        test('Mortal wake '+str(sleep),[0,1,3 if sleep==6 else 1,True,sleep==6,sleep==6,0],
            [pools['P']['before'],pools['P']['wake'],m.hp,x.awake,x.rejoined,m.active,h.used['P']])
        # Core Rules 22. Both overnight outcomes reset each person's allowance.
        test('Overnight reset for all '+str(sleep),[0]*4,[h.used[i] for i in h.group])
        x.f['R'].bleed=2
        test('Old notice stays spent '+str(sleep),[False,2,0],
             [x.complete_brief_rest(first_notice),x.f['R'].bleed,h.used['R']])
        n=brief(h)
        test('First restored rest '+str(sleep),[[1]*4,0,True,3 if sleep==6 else 1,sleep==6],
             [[h.used[i] for i in h.group],x.f['R'].bleed,n.rest!=first_notice.rest,x.p.hp,x.rejoined])
        brief(h)
        test('Second restored rest '+str(sleep),[2]*4,[h.used[i] for i in h.group])
        rejects('Third refused after reset '+str(sleep),'REST_LIMIT',lambda:h.start_rest(h.group))
    for label,level,sleep,want in [('EB-G','Grazed',6,3),('EB-R','Bleeding',5,1),('EB-Q','Bleeding',6,1)]:
        h,x=host(label,'Solo','Fall',P_ebb=level)
        x.stabilize(Tape(4,6,30) if level=='Bleeding' else Tape(4))
        h.defeated()
        brief(h)
        h.march(1,'cautious')
        morning(h,sleep)
        test(label,[want,0,sleep==6,0,{'weapon_arm':1} if level=='Bleeding' else {}],
             [x.member.hp,x.member.wake_delay,x.rejoined,x.p.bleed,x.member.injuries])
    for sleep in (5,6):
        h,x=host('maiming'+str(sleep))
        x.injury(0,Tape(3,96))
        h.defeated()
        brief(h)
        test('No early progression '+str(sleep),[{'torso':3},{}],[dict(x.member.injuries),dict(x.member.grave)])
        morning(h,sleep,(21,))
        test('Maiming deadline '+str(sleep),[{},dict(torso='lingering'),4,6 if sleep==5 else 8],
             [x.member.injuries,x.member.grave,x.p.gmax,x.p.hp])
    h,x=host('late_care','Solo','Fall')
    x.f['M'].bleed=2
    battle(x,{'M':[('bandage',1)]},declare='R')
    test('Final stabilization slot completes',[8,0,False,0],[x.f['M'].hp,x.rolls,h.in_rounds,x.f['M'].band])
    receipt=brief(h)
    test('Clock owns delay', '5/6',str(x.member.wake_delay))
    x.complete_brief_rest(receipt)
    test('Duplicate cannot advance clock',[10,'5/6'],[h.minutes,str(x.member.wake_delay)])
    minutes(h,50)
    test('Wake without battle eligibility',[1,True,False,0],[x.p.hp,x.awake,x.rejoined,x.member.wake_delay])
    h,x=host('aborted_rest')
    h.defeated()
    h.start_rest('RBMP')
    minutes(h,9)
    h.march(1,'cautious')
    test('Travel interrupts',[0,0,69],[len(h.records),h.used['P'],h.minutes])
    h,x=host('rest_across_sessions')
    h.defeated()
    brief(h)
    h.start_rest('P')
    minutes(h,9)
    x=h.new_fight()
    test('Fight interrupts and preserves budget',[1,1,0],[len(h.records),h.used['P'],h.quiet])
    h.defeated()
    brief(h)
    rejects('Third across fights','REST_LIMIT',lambda:h.start_rest('P'))
    h,x=host('before_confirmed')
    h.defeated()
    h.start_rest('P')
    minutes(h,9)
    rejects('Early forged delivery','REST_UNCONFIRMED',lambda:x.complete_brief_rest(RestNotice(h.sid,h.sid+'/R1',('P',))))
    h,x=host('pregame')
    x.f['R'].sund=2
    x.p.sund=3
    x.f['R'].g=x.p.g=0
    h.lose_contact()
    minutes(h,9)
    h.regain_contact()
    test('No Sunder reset at nine',[2,3,0,0],[x.f['R'].sund,x.p.sund,x.f['R'].g,x.p.g])
    h.defeated()
    test('All Sunder ends',[0,0,6,6],[x.f['R'].sund,x.p.sund,x.f['R'].g,x.p.g])
    h,x=host('bleeding_second')
    x.f['R'].bleed=2
    h.defeated()
    minutes(h,10)
    test('Time alone is not a rest',[10,2,0],[x.f['R'].hp,x.f['R'].bleed,len(h.records)])
    x=h.new_fight()
    battle(x)
    test('Fresh session resumes damage',[8,2],[x.f['R'].hp,x.f['R'].bleed])
    h,x=host('maiming_bearer')
    E._add_combat_injury(x.f['R'],'torso','maiming')
    h.defeated()
    rejects('Missing Grave Wound die','Missing scripted input',lambda:morning(h,5))
    test('No partial night',[0,False,4],[h.minutes,h.slept,x.f['R'].gmax])
    morning(h,5,(20,))
    test('Bearer rough night',[{'R':{'torso':'scar'}},6,4],
         [h.graves,x.f['R'].gmax,x.f['R'].g])
    h,x=host('declared')
    x.f['R'].ward=True
    rejects('No standalone Ward stacking','X02',lambda:x.do('R','declare','dodge','before'))
    h,x=host('post_ebb','Solo','Fall')
    h.defeated()
    h.outside_round('RBMP',{},(6,3))
    test('First due outside slot',[1,'stable',3],[x.rolls,x.ebb,x.member.wake_delay])
    h,x=host('ephemeral')
    x.f['R'].bleed=1
    x.f['R'].standing=True
    x.f['R'].hp=0
    battle(x)
    test('Stay Standing expires',[True,False,[]],[x.f['R'].down,x.f['R'].standing,x.holders])
    test('CLEAN-OK',True,before==(E._POSITION_EVENTS.get(),E.MOVE,E.PRONE_ATK))
    save('host_checks.json',rows)
    save('events.json',logs)
    print('Host acceptance',len(rows),'PASS')
