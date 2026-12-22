"""Optional independent verification. Supply the directory containing the original ZIPs."""
import csv, json, sys, tempfile, subprocess, zipfile
from collections import Counter
from pathlib import Path
from hashlib import sha256

assert __debug__
root=Path(__file__).resolve().parents[2]
index=json.loads((root/"manifests/sources.json").read_text())
for name, meta in index["packages"].items():
    path=Path(sys.argv[1]).resolve()/name
    assert sha256(path.read_bytes()).hexdigest()==meta["sha256"]
    with zipfile.ZipFile(path) as z:
        assert len(z.namelist())==len(meta["members"])
        assert {n:sha256(z.read(n)).hexdigest() for n in z.namelist()}==meta["members"]
        for dest, source in index["imported"].items():
            if source[0]==name:
                assert z.read(source[1])==(root/dest).read_bytes()
        if "campaign-results.json" in z.namelist():
            data=json.loads(z.read("campaign-results.json"))
            assert data["checks"]==json.loads((root/"fixtures/checks.json").read_bytes())
            assert len(data["arms"])==14
            for arm in data["arms"]:
                assert len(arm["seeds"])==600
                assert Counter(x["outcome"] for x in arm["seeds"])==arm["outcomes"]
            with tempfile.TemporaryDirectory() as td:
                for n in ("render_campaign.py","campaign-results.json"):
                    (Path(td)/n).write_bytes(z.read(n))
                subprocess.run([sys.executable,"-I","-S","-B","render_campaign.py"],cwd=td,check=True)
                for n in ("baseline-regression.json","campaign-settings.json",
                          "Expedition-Travel-Campaign-Validation.md","Claude-Handoff-Expedition-Travel-Campaign.md"):
                    assert (Path(td)/n).read_bytes()==z.read(n)
        print("PASS",name,len(meta["members"]))
