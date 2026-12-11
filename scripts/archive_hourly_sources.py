"""Archive only exact WP02 source bytes, fail closed on changed files."""
import hashlib, json, shutil, tempfile, urllib.request, zipfile
from pathlib import Path
from urllib.parse import urlparse
import sys

def acquire(manifest, dest):
    entries=manifest["archives"]
    if len(entries)!=14 or len({(e["station"],e["group"]) for e in entries})!=14:
        raise ValueError("unexpected manifest combinations")
    if dest.exists(): raise FileExistsError(dest)
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage=Path(tmp)/"snapshot"; stage.mkdir()
        for e in entries:
            url=e["url"]; u=urlparse(url)
            if u.scheme!="https" or u.hostname!="opendata.dwd.de" or not u.path.startswith("/climate_environment/CDC/observations_germany/climate/hourly/"):
                raise ValueError("unexpected source URL")
            name=Path(u.path).name
            if not name.endswith(".zip"): raise ValueError("not a ZIP")
            p=stage/"raw"/e["group"]/name
            p.parent.mkdir(parents=True,exist_ok=True)
            with urllib.request.urlopen(url,timeout=90) as f, p.open("wb") as out:
                data=f.read(e["bytes"]+1); out.write(data)
            if len(data)!=e["bytes"] or hashlib.sha256(data).hexdigest()!=e["sha256"]:
                raise ValueError("source changed: "+url)
            with zipfile.ZipFile(p) as z:
                if z.testzip(): raise ValueError("CRC failure")
            print("VERIFIED",e["group"],e["station"],len(data),e["sha256"],flush=True)
        (stage/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
        shutil.move(str(stage),str(dest))
    print("ALL_ARCHIVES_VERIFIED",len(entries),sum(e["bytes"] for e in entries),flush=True)

if __name__=="__main__":
    acquire(json.loads(Path(sys.argv[1]).read_text()),Path(sys.argv[2]))
