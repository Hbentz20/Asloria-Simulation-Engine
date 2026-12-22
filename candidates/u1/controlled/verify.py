"""Verify local integration. No network calls. No campaign simulations."""
from pathlib import Path
import copy, sys, subprocess, hashlib, tempfile, shutil, zipfile, json, random
root=Path(__file__).resolve().parent
out=root/'evidence'
sims=root/'sims'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def check(condition,msg):
    if not condition:raise AssertionError(msg)
def save(name,data):
    out.mkdir(exist_ok=True)
    (out/name).write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
def main():
    check(__debug__,'Assertions required')
    rng=random.getstate()
    check(sha(root/'accepted.zip')=='0fdce4b8500992b052096c2a21da05f3472c82344e1ea7a3da5887f50d996ba6','Archive drift')
    with tempfile.TemporaryDirectory() as td:
        with zipfile.ZipFile(root/'accepted.zip') as z:z.extractall(td)
        n=Path(td)/'native'
        frozen=n/'frozen'
        d=n/'driver'
        base=frozen/'sims'
        pins={'base':sha(base/'calibration_engine.py'),'accepted_driver':sha(d/'calibration_engine.py'),
              'accepted_binding':sha(d/'u1_events.py'),'accepted_session':sha(frozen/'evacuation.py')}
        check(pins['base']=='c3e39f926892cdc163df0c0153848e76a10a0fa648c6128c890ebb50d5018ec6','base')
        check(pins['accepted_driver']=='7c284a202e14e037870fca1ad70f39974cfac490f9f990d2ec11e2dd15c79051','driver')
        check(pins['accepted_binding']=='da8782d1ac98c92948676125b79d89d94e29925de3c2c018d0aa72db528d86d4','binding')
        check(sha(sims/'calibration_engine.py')==pins['accepted_driver'],'integrated engine')
        # Independently reconstruct the controlled tree with no fuzz or offset.
        tmp=Path(td)/'clean'
        (tmp/'sims').mkdir(parents=True)
        for p in base.glob('*.py'):
            if p.name!='project_legacy.py':shutil.copyfile(p,tmp/'sims'/p.name)
        for name in ['positional.patch','session.patch']:
            result=subprocess.run(['patch','-p1','--batch','--fuzz=0','--no-backup-if-mismatch','-i',str(root/'patches'/name)],
                                  cwd=tmp,capture_output=True,text=True,check=True)
            check('offset' not in result.stdout,'patch offset')
        patched={p.name:sha(p) for p in (tmp/'sims').iterdir()}
        installed={p.name:sha(p) for p in sims.glob('*.py')}
        check(patched==installed,'patch drift')
        changed=sorted(k for k,v in installed.items() if not (base/k).is_file() or sha(base/k)!=v)
        check(changed==['calibration_engine.py','evacuation.py','travel_followup.py','u1_events.py'],'scope')
        # The replay loader requires driver/ as its import root. Put the whole
        # integrated sims tree there, preserving the frozen comparison inputs.
        shutil.rmtree(d)
        shutil.copytree(sims,d,ignore=shutil.ignore_patterns('__pycache__'))
        expected=n/'evidence'
        expected.rename(n/'original')
        sys.path.insert(0,str(n))
        # Load the integrated modules before the archived suite prepends its own paths.
        sys.path.insert(0,str(d))
        import travel_campaign, u1_events, calibration_engine, evacuation
        import check as prior
        import accept, evacuation as U, calibration_engine as E, u1_events, travel_v02 as T
        import travel_campaign as C, travel_followup as F, travel_v02_stabilization as S
        from fixtures import fixture,snapshot
        for m in [U,E,u1_events,T,C,F,S]:
            check(Path(m.__file__).parent==d and sha(Path(m.__file__))==installed[Path(m.__file__).name],m.__name__)
        check(F.ENGINE_SHA==installed['calibration_engine.py'],'campaign pin mismatch')
        extra=[]
        def verdict(id,desc,exp,actual):
            item=dict(id=id,scope=desc,expected=exp,actual=actual,status='PASS' if exp==actual else 'FAIL')
            extra.append(item)
            if item['status']!='PASS':
                save('failure.json',item)
                raise AssertionError(item)
        def refusal(id,call):
            try:call()
            except U.Unsupported as exc:
                verdict(id,'Unsupported request',id,str(exc).split(':')[0])
                extra[-1]['message']=str(exc)
            else:raise AssertionError(id+' accepted')
        # Failure first: trigger an unsupported simultaneous lift inside the actual
        # driver, then immediately call it without a binding.
        x=fixture()
        before=snapshot(x)
        saved=E._POSITION_EVENTS.get(),E.MOVE,E.PRONE_ATK
        binding=u1_events.EvacuationEvents(x,actions={(1,'R'):[('join',)]},declare=lambda *_:False,rolls={})
        tape=accept.FixedDice([(20,v) for v in (20,16,12,8,4)])
        with accept.script(E,tape):
            refusal('X01',lambda:E.fight_pos([x.f[k] for k in 'RBMP'],[x.f['F']],maxr=1,events=binding))
        after=E._POSITION_EVENTS.get(),E.MOVE,E.PRONE_ATK
        retained=snapshot(x)==before
        nextcall=prior.legacy(E,[17,4],0,False)
        oldcall=prior.legacy(prior.original(),[17,4],0,False)
        verdict('CLEAN-EX','Context, movement flags, no lift or spend, next ordinary call',
                [True,True,True,True],[saved==after,after[0] is None,retained,nextcall==oldcall])
        extra[-1].update(before_flags=saved[1:],after_flags=after[1:],next_call=nextcall)
        # Each probe is a refusal test only. None asserts a gameplay outcome.
        x=fixture('Pair','Fall',R_ward=True)
        refusal('X02',lambda:x.strike('P',15,None,'R','dodge'))
        x=fixture('Solo')
        ev=u1_events.EvacuationEvents(x,actions={},declare=lambda *_:False,rolls={})
        ev.attach(tuple(x.f.values()))
        ev.initiative(tuple(x.f.values()),1)
        refusal('X03',lambda:ev.turn_start(x.f['F'],{}))
        x=fixture(P_size=None)
        refusal('X04',lambda:x.do('R','haul'))
        x=fixture('Solo')
        x.f['R'].fleet=1
        refusal('X05',lambda:x.speed('R'))
        x=fixture('Solo')
        refusal('X06',lambda:x.do('B','move',5,'forced'))
        x=fixture('Solo',P_grip=True)
        refusal('X07',lambda:x.do('R','overpower'))
        # Narrow condition checks. The frozen walker case already covers bandaging.
        x=fixture(patient='Walk',P_bleed=2)
        fail=x.do('M','tend',61)
        q=[x.p.bleed,x.p.hp]
        x.do('B','start')
        ok=x.do('B','tend',60)
        t=[x.p.bleed,x.p.hp]
        x.do('P','end')
        verdict('BL-T','Trained First Aid 61 then 60 vs 60. Next patient end.',
            [True,[2,6],True,[0,6],[0,6],0],[fail,q,ok,t,[x.p.bleed,x.p.hp],x.rolls])
        x=fixture(patient='Walk',P_bleed=3)
        x.exit_combat(ended=True)
        state=[x.p.bleed]
        a=x.complete_brief_rest(qualified=False)
        state.append(x.p.bleed)
        b=x.complete_brief_rest(qualified=True)
        state.append(x.p.bleed)
        verdict('BL-R','Unqualified then completed qualifying Brief Rest',
                [False,True,[3,3,0],6,'none'],[a,b,state,x.p.hp,x.ebb])

        # Preserve live I5 members for a recovery check without rerunning I5.
        captures=[]
        factory=accept.fixture
        def remember(*args,**kwargs):
            scene=factory(*args,**kwargs)
            captures.append((scene,copy.deepcopy(scene.p)))
            return scene
        accept.fixture=remember
        try:prior.main()
        finally:accept.fixture=factory
        verdict('CLEAN-OK','Normal completion and context restoration',
                [True,True,True],[E._POSITION_EVENTS.get() is None,E.MOVE==saved[1],E.PRONE_ATK==saved[2]])
        check(len(captures)==3,'wrong paths')
        for name in ['acceptance.json','post_controls.json','disabled.json']:
            check(sha(n/'original'/name)==sha(n/'evidence'/name),name+' changed')
        old=json.loads((n/'original/summary.json').read_text())
        new=json.loads((n/'evidence/summary.json').read_text())
        check([k for k in new if old[k]!=new[k]]==['interface'],'unexpected acceptance drift')
        check(new['boundaries']==9 and new['ebb']==[1,0,1] and new['resets']==0,'H1-H3')
        check(new['control_count']==30 and new['disabled_controls']==8,'regressions')
        # Existing I5 walker. Compare the in-turn tick, item and handoff.
        native=json.loads((n/'evidence/acceptance.json').read_text())
        o=native[1]['outcomes']
        keys=['P_bleed','P_hp','P_rolls','M_bandage']
        verdict('BL-B','Existing walker H2, H1, H3. [condition, HP, Ebb rolls, bandages]',
                [[1,6,0,1],[1,5,0,1],[0,5,0,0]],
                [[o[t]['actual'][k] for k in keys] for t in ('H2','H1','H3')])
        # Existing recovery helper consumes the member and a pre-injury base sheet.
        # Copy the actual H3 member so the rough and qualifying controls are independent.
        def night(index,sleep):
            scene,base=captures[index]
            m=copy.deepcopy(scene.member)
            start=[m.hp,m.pending,m.wake_delay,m.active,dict(m.injuries),scene.p.bleed]
            tape=U.Tape(50,50)
            _,rejoin=S.recover(E,m,copy.deepcopy(base),T.Camp(sleep_hours=sleep),1,1,tape)
            tape.finish()
            return [start,[m.hp,m.pending,m.wake_delay,m.active,dict(m.injuries),scene.p.bleed],rejoin]
        injury={'weapon_arm':1}
        pending=[0,'bleeding',3,False,injury,0]
        verdict('EB-R','Bleeding survival cost, rough night with 5 hours sleep',
                [pending,[1,'bleeding',0,False,injury,0],False],night(2,5))
        verdict('EB-Q','Bleeding survival cost, qualifying night with 6 hours sleep',
                [pending,[1,None,0,True,injury,0],True],night(2,6))
        verdict('EB-G','Grazed control, same qualifying night',
                [[0,'grazed',2,False,{'torso':1},0],[3,None,0,True,{'torso':1},0],True],night(0,6))
        check(rng==random.getstate(),'RNG state changed')
        for name in ['acceptance.json','summary.json','post_controls.json','disabled.json']:
            shutil.copyfile(n/'evidence'/name,out/name)
        save('focused.json',extra)
        save('integrity.json',dict(pins=pins,installed=installed,changed=changed,patch_exact=True,
             reference_comparison=new['identical_outputs'],native_sha256=sha(out/'acceptance.json'),
             archived_native_sha256=sha(n/'original/acceptance.json'),all_focused=len(extra),
             random_state_unchanged=True,loader_pin=F.ENGINE_SHA))
        print('Controlled integration checks passed.',len(extra),'focused records including reused evidence.')
if __name__=='__main__':main()

