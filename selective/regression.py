"""Only aggregate outputs from the unmodified 4D sources, without translation."""
import json
import subprocess
from pathlib import Path
from lab.phase4d_source import pairs
from selective.design import ROOT
if __name__=="__main__":
    batch=pairs(ROOT/"work/census", Path.home()/".codex")
    assert len(batch)==16
    result=subprocess.run(["node",str(ROOT/"selective/project.mjs"),"private"],
        input=json.dumps([v[:2] for v in batch.values()]).encode("ascii"),
        capture_output=True,check=True,timeout=90)
    report=json.loads(result.stdout)
    assert report["cases"]==16 and all(type(v) is int for v in report.values())
    print(json.dumps(report))
    with (ROOT/"work/phase4e/regression.json").open("x",encoding="utf8") as f:
        json.dump(report,f,indent=2)
