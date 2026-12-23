"""Fixed U1 reach inputs. Execute from the extracted package with CPython 3.12.16."""
import json, random, sys, tempfile, zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'controlled'
def cases(fixture,Host,E):
    rows=[]
    def check(name,expected,observed):
        rows.append(dict(id=name,expected=expected,observed=observed,
                         status='PASS' if expected==observed else 'FAIL'))
    def start(profile='Pair',**opts):
        x=fixture(profile,'Walk',P_bleed=2,**opts)
        Host(x,'reach')
        return x
    # Independent actions from the same fixture. A holder cannot Tend.
    for op,cost in [('join',[0,1]),('tend',[1,0])]:
        x=start()
        r=x.turns['R']
        args=(60,) if op=='tend' else ()  # fixed d100 success at target 60
        assert x.do('R','push',10)
        def act():
            ok=x.do('R',op,*args)
            return [ok,r.minor,r.major,x.mode(),x.p.bleed,x.skillrolls]
        check(op+'.pushed',[10,0,False,0,['B'],2],
              [x.f['R'].pos,x.p.pos,r.reach,r.spent,list(x.holders),x.load('B')])
        check(op+'.at10',[False,1,1,'carry',2,0],act())
        check(op+'.approach',[True,5,True,5],
              [x.do('R','move',5,'approach'),E.dist(x.f['R'],x.p),r.reach,r.spent])
        check(op+'.at5',[True]+cost+(['pair',2,0] if op=='join' else ['carry',0,1]),act())
    x=start()
    assert x.do('B','push',-5)
    b=x.turns['B']
    check('pair.direct5',[['R'],True,0,True,0,'pair'],
          [list(x.holders),b.reach,b.spent,x.do('B','join'),b.minor,x.mode()])
    x=start('Help')
    assert x.do('R','push',-10)
    r=x.turns['R']
    check('support.at10',[-10,0,'none',False,False,1,0],
          [x.f['R'].pos,x.p.pos,x.mode(),r.reach,x.do('R','help'),r.minor,r.spent])
    check('support.return',[True,True,True,0,5,'support'],
          [x.do('R','move',5,'approach'),r.reach,x.do('R','help'),r.minor,r.spent,x.mode()])
    x=start('Solo',F_reach=False)
    x.f['F'].pos=15
    assert x.do('R','push',10)
    check('solo.bystanders',[10,10,0,True,False,False,True],
          [x.f['R'].pos,x.p.pos,x.turns['R'].spent]+[x.turns[k].reach for k in 'RBMF'])
    check('solo.distant actions',[False,1,False,1,1,2],
          [x.do('B','join'),x.turns['B'].minor,x.do('M','bind'),x.turns['M'].major,x.f['M'].band,x.p.bleed])
    assert x.do('R','push',-5)
    check('solo.back at5',[True,True,False,True,0,0,0,True,0],
          [x.turns[k].reach for k in 'BMF']+[x.do('M','bind'),x.turns['M'].major,
           x.f['M'].band,x.p.bleed,x.do('B','join'),x.turns['B'].minor])
    x=start('Solo')
    x.f['B'].reach=10
    assert x.do('R','push',10)
    check('individual reach',[True,False],[x.turns[k].reach for k in 'BM'])
    x=start()
    assert x.do('R','push',-15)
    r=x.turns['R']
    check('partial approach',[True,10,False,False,1],
          [x.do('R','move',5,'approach'),E.dist(x.f['R'],x.p),r.reach,x.do('R','join'),r.minor])
    x=start()
    assert x.do('R','push',10)
    check('patient comes closer',[True,5,True,True],
          [x.do('B','move',5),E.dist(x.f['R'],x.p),x.turns['R'].reach,x.do('R','join')])
    x=start()
    assert x.do('R','push',5)
    x.host.defeated()
    x=x.host.new_fight()
    check('retained positions after reopening',[True,10,False,False,1],
          [x.do('R','move',5),E.dist(x.f['R'],x.p),x.turns['R'].reach,x.do('R','join'),x.turns['R'].minor])
    return rows

def main():
    assert __debug__ and sys.implementation.name=='cpython' and sys.version_info[:3]==(3,12,16)
    state=random.getstate()
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(BASE/'accepted.zip') as z:z.extractall(tmp)
        n=Path(tmp)/'native'
        sys.path[:0]=list(map(str,(HERE,BASE/'sims',n,n/'frozen')))
        import evacuation as U, calibration_engine as E, test_host as H
        from fixtures import fixture
        assert Path(U.__file__).parent==HERE and U.E is E and Path(E.__file__).parent==BASE/'sims'
        rows=cases(fixture,H.Host,E)
    assert random.getstate()==state
    assert len({r['id'] for r in rows})==len(rows)
    (HERE/'results/reach.json').write_text(json.dumps(rows,indent=2)+'\n')
    failures=[r for r in rows if r['status']=='FAIL']
    print(len(rows)-len(failures),'PASS',len(failures),'FAIL')
    for r in failures:print(r['id'],r['observed'])
    return int(bool(failures))
if __name__=='__main__':sys.exit(main())
