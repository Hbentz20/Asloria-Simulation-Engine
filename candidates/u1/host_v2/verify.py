"""Replay original signed inputs in a disposable driver tree. No live engine edits."""
import sys, tempfile, zipfile, shutil, hashlib, json, random, subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'controlled'
ROOT=HERE.parents[2]
OUT=HERE/'results'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,d):
    (OUT/name).write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
def run():
    if not __debug__ or sys.version_info[:3]!=(3,12,16) or sys.implementation.name!='cpython':
        raise RuntimeError('Requires CPython 3.12.16 with assertions')
    OUT.mkdir(exist_ok=True)
    assert sha(BASE/'ENGINE.sha256')=='fb4dcf9f61c1d6b20b2cbf98bd2a6d31842c289daae280962818aa63404ceae7'
    assert sha(BASE/'accepted.zip')=='0fdce4b8500992b052096c2a21da05f3472c82344e1ea7a3da5887f50d996ba6'
    for manifest in ('INPUTS','ENGINE','OUTPUTS'):
        subprocess.run(['sha256sum','--quiet','-c',manifest+'.sha256'],cwd=BASE,check=True)
    rng=random.getstate()
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(BASE/'accepted.zip') as z:z.extractall(tmp)
        n=Path(tmp)/'native'
        d=n/'driver'
        shutil.copytree(BASE/'sims',d,dirs_exist_ok=True)
        for m in ['evacuation.py','u1_events.py','test_host.py']:
            shutil.copyfile(HERE/m,d/m)
        (n/'evidence').rename(n/'prior')
        sys.path[:0]=list(map(str,(d,n,HERE)))
        import travel_campaign, evacuation, u1_events, test_host, calibration_engine, check, accept
        for m in (evacuation,u1_events,test_host,calibration_engine,travel_campaign):
            assert Path(m.__file__).parent==d
        check.main()
        for name in ('acceptance.json','disabled.json','post_controls.json'):
            shutil.copyfile(n/'evidence'/name,OUT/name)
            assert sha(n/'evidence'/name)==sha(BASE/'evidence'/name),name
        actual=json.loads((n/'evidence/summary.json').read_text())
        original=json.loads((BASE/'evidence/summary.json').read_text())
        assert {k for k in actual if actual[k]!=original[k]}=={'interface'}
        assert actual['interface']==sha(HERE/'u1_events.py')
        save('candidate.json',actual)
        import acceptance
        acceptance.run(accept,check,test_host,save)
        assert random.getstate()==rng
if __name__=='__main__':run()
