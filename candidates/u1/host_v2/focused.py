"""December 23 fixed-input source review. Run before replay.sh in a fresh interpreter."""
from pathlib import Path
from dataclasses import replace
from collections import Counter
import random,sys,tempfile,zipfile,json,subprocess,hashlib
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'controlled'
ROWS=[]
LOG={}
def record(key,expected,actual):
    assert all(v['id']!=key for v in ROWS)
    ok=json.dumps(expected,sort_keys=True)==json.dumps(actual,sort_keys=True)
    ROWS.append(dict(id=key,expected=expected,observed=actual,status='PASS' if ok else 'FAIL'))
    if not ok:raise AssertionError(ROWS[-1])
def run():
    if not __debug__ or sys.version_info[:3]!=(3,12,16) or sys.implementation.name!='cpython':
        raise RuntimeError('Requires CPython 3.12.16 with assertions')
    for name in ('ENGINE.sha256','INPUTS.sha256'):
        subprocess.run(['sha256sum','--quiet','-c',name],cwd=BASE,check=True)
    rng=random.getstate()
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(BASE/'accepted.zip') as z:z.extractall(tmp)
        n=Path(tmp)/'native'
        sys.path[:0]=list(map(str,(HERE,BASE/'sims',n,n/'frozen')))
        import test_host as H,evacuation as U,u1_events,calibration_engine as E,accept
        from fixtures import fixture,snapshot
        assert all(Path(m.__file__).parent==HERE for m in (U,H,u1_events))
        assert E is accept.E is U.E and Path(E.__file__).parent==BASE/'sims'
        def make(key,method='Solo',**kw):
            x=fixture(method,'Walk',**kw)
            h=H.Host(x,key)
            LOG[key]=h.log
            return h,x
        def refuse(key,reason,fn):
            try:fn()
            except (H.HostError,U.Unsupported) as err:result=str(err).split(':')[0]
            else:result='accepted'
            record(key,reason,result)
        def brief(h,who):
            h.start_rest(who)
            for _ in range(9):assert h.minute() is None
            return h.minute()
        def counts(h):return [h.used[k] for k in 'RBMP']
        def slots(x,end=False):
            # No combat decisions. The first slot is F, with a scripted GM breath check.
            foe=x.f['F']
            ev=u1_events.EvacuationEvents(x,actions={(1,k):[] for k in x.f},
                 declare=lambda r,k:end and foe.down and k=='F',rolls={})
            with accept.script(E,accept.FixedDice([(20,d) for d in (16,12,8,4,20)])):
                E.fight_pos([x.f[k] for k in 'RBMP'],[foe],maxr=1,events=ev)
            return ev
        # Unequal use is deliberate. Two distinct rough-night causes have the
        # same Brief Rest result. Only the qualifying night restores HP/Fatigue.
        for label,camp,rough in [('sleep',H.T.Camp(sleep_hours=5),True),
                    ('threat',H.T.Camp(no_active_threat=False),True),
                    ('short',H.T.Camp(sleep_hours=6),False)]:
            key='Reset.'+label
            h,x=make(key)
            h.defeated()
            for k in 'RB':
                f=x.f[k]
                f.hp,f.gritmax,f.grit,f.focus=6,5,2,2
                x.trav[k]=replace(x.trav[k],fatigue=2)
            first=brief(h,'RB')
            brief(h,'RP')
            record(key+'.unequal',[2,1,0,1],counts(h))
            refuse(key+'.third','REST_LIMIT',lambda:h.start_rest('RM'))
            record(key+'.atomic',[2,1,0,1],counts(h))
            brief(h,'B')
            record(key+'.other eligible',[2,2,0,1],counts(h))
            h.overnight(camp,morning={'R':(50,51),'B':(51,50),'M':(35,45),'P':(35,45)})
            record(key+'.zero',[0,0,0,0],counts(h))
            def pools():
                return [[x.f[i].hp,x.trav[i].fatigue,x.f[i].grit,x.f[i].focus] for i in 'RB']
            initial=[[6,2,3,2],[6,2,2,3]] if rough else [[8,1,3,2],[8,1,2,3]]
            record(key+'.hp fatigue grit focus',initial,pools())
            x.f['R'].bleed=1
            record(key+'.old receipt',[False,1],[x.complete_brief_rest(first),x.f['R'].bleed])
            fresh=brief(h,'RBMP')
            record(key+'.first restored',[True,[1]*4,0,initial],
                   [fresh.rest!=first.rest,counts(h),x.f['R'].bleed,pools()])
            brief(h,'RBMP')
            record(key+'.second restored',[2]*4,counts(h))
            refuse(key+'.third again','REST_LIMIT',lambda:h.start_rest('P'))
        h,x=make('victory',P_guard=0,P_bleed=2)
        x.f['F'].hp=0
        x.f['F'].down=True
        ev=slots(x,True)
        record('A.immediate',[True,'clear',0,0,6,2],[ev.ended,h.state,h.minutes,len(h.records),x.p.g,x.p.bleed])
        h.start_rest(h.group)
        for _ in range(9):h.minute()
        record('A.minute nine',[9,0,6,2],[h.minutes,len(h.records),x.p.g,x.p.bleed])
        notice=h.minute()
        record('A.minute ten',[10,1,6,0,6],[h.minutes,len(h.records),x.p.g,x.p.bleed,x.p.hp])
        record('A.order',['opened','encounter ended','brief started','brief recorded','brief delivered'],
               [event['event'] for event in h.log])
        h,x=make('guard',P_guard=0,P_bleed=2)
        h.defeated()
        record('C.actual encounter end',[6,6],[x.p.g,x.p.gmax])
        x.p.g=2  # artificial notice-only sentinel, never a combat result
        brief(h,'P')
        record('C.sentinel untouched',[2,6,0],[x.p.g,x.p.hp,x.p.bleed])
        for cause in ('release','escape','incap','down','distance'):
            h,x=make('linked.'+cause)
            foe=x.f['F']
            foe.grabbing=x.p
            x.p.held=foe
            foe.pos=foe.reach
            slots(x)
            record('B.'+cause+'.held at reach',[True,False],
                   [x.p.held is foe,x.do('R','move',5)])
            if cause=='release':E.release(foe)
            if cause=='escape':x.do('P','ungrab') # host has already resolved success
            if cause=='incap':x.do('F','incap')
            if cause=='down':foe.down=True
            if cause=='distance':foe.pos=foe.reach+5
            x.sync_conditions()
            record('B.'+cause+'.ended',[True,True,True,5],
                   [x.p.held is None,foe.grabbing is None,x.do('R','move',5),x.p.pos])
        h,x=make('scripted flag')
        x.do('R','grab')
        x.f['R'].stag=True
        slots(x)
        record('B.turn expiry',[True,False,0,False],[x.f['R'].grab,x.f['R'].stag,x.speed('R'),x.do('R','move',5)])
        for label,opts,expected in [('ordinary',{},['carry',2,15]),('larger',{'P_size':1},['drag',2,15]),
                                     ('ineligible',{'B_able':False},['none',0,25]),
                                     ('over',{'B_burden':17},['none',3,0])]:
            h,x=make('pair.'+label,'Pair',**opts)
            x.do('R','push',5)
            record('D.'+label,expected+[5,0,0,0,0],
                   [x.mode(),x.load('B'),x.speed('B'),x.f['R'].pos,x.f['B'].pos,x.p.pos,
                    x.turns['R'].spent,x.turns['B'].spent])
        for name,kw in [('unknown size',{'P_size':None}),('unknown ability',{'B_able':None})]:
            h,x=make(name,'Pair',**kw)
            before=snapshot(x)
            refuse('D.'+name,'X04',lambda:x.do('R','push',5))
            record('D.'+name+' unchanged',True,before==snapshot(x))
        # D3a. Fixed positions in feet. No roll or new effect follows a push.
        h,x=make('support','None')
        r=x.turns['R']
        record('E.begin Support',[True,'support',0,1,1,25],
               [x.do('R','help'),x.mode(),r.minor,x.hands('R'),x.load('R'),x.joint()])
        record('E.walk together',[True,5,5,5],[x.do('R','move',5),x.f['R'].pos,x.p.pos,r.spent])
        record('E.push to reach limit',[True,10,5,'support',['R'],True,1,1],
               [x.do('R','push',5),x.f['R'].pos,x.p.pos,x.mode(),list(x.holders),x.support,
                x.hands('R'),x.load('R')])
        record('E.no extra effect',[10,6,False,False,6,0,True,True],
               [x.f['R'].hp,x.p.hp,x.f['R'].prone,x.p.prone,x.f['R'].g,x.p.g,x.awake,x.walk])
        record('E.preserve voluntary movement',[5,25,0,['R'],1,0],
               [r.spent,x.left('R'),x.turns['P'].spent,sorted(x.moved),r.major,r.minor])
        record('E.push beyond reach',[True,15,5,'none',False,5,0],
               [x.do('R','push',5),x.f['R'].pos,x.p.pos,x.mode(),r.reach,r.spent,r.minor])
        record('E.approach alone',[True,10,5,'none',True,10],
               [x.do('R','move',5,'approach'),x.f['R'].pos,x.p.pos,x.mode(),r.reach,r.spent])
        record('E.no free restart',[True,False,'none'],[r.reach,x.do('R','help'),x.mode()])
        x.do('R','next_round','B')
        x.do('R','start')
        record('E.new Interact',[1,True,0,1,'support',25,False],
               [r.minor,x.do('R','help'),r.minor,r.major,x.mode(),x.joint(),x.do('R','sprint')])
        h,x=make('supportFar','Help')
        r=x.turns['R']
        record('E.shove opposite direction',[True,-10,0,False,0,30,[],1,1],
               [x.do('R','move',-10,'shove'),x.f['R'].pos,x.p.pos,r.reach,r.spent,x.left('R'),
                sorted(x.moved),r.major,r.minor])
        record('E.beyond reach',[False,1,'none'],[x.do('R','help'),r.minor,x.mode()])
        record('E.return and Interact',[True,5,True,0,'support',-5,0],
               [x.do('R','move',5,'approach'),r.spent,x.do('R','help'),r.minor,x.mode(),x.f['R'].pos,x.p.pos])
        # Same displacement, different reach or starting position.
        for start,reach,keep in [(0,5,False),(0,10,True),(-5,5,True)]:
            x=fixture('Help','Walk')
            a,r=x.f['R'],x.turns['R']
            a.pos,a.reach=start,reach
            record(f'E.push10 start={start} reach={reach}',
                   [True,start+10,0,keep,keep,0,0,1],
                   [x.do('R','push',10),a.pos,x.p.pos,r.reach,x.support,
                    r.spent,x.turns['P'].spent,r.minor])
        for label,cmd in [('patient',('P','push',5)),('zero',('R','push',0)),('pull',('R','move',5,'pull'))]:
            h,x=make('reject.'+label,'Help')
            before=snapshot(x)
            refuse('E.reject '+label,'X06',lambda:x.do(*cmd))
            record('E.unchanged '+label,True,before==snapshot(x))
        assert random.getstate()==rng
if __name__=='__main__':
    run()
    for file,data in [('focused.json',ROWS),('focused_events.json',LOG)]:
        (HERE/'results'/file).write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
    print('Focused checks',len(ROWS),'PASS',dict(Counter(r['id'].split('.')[0] for r in ROWS)))
