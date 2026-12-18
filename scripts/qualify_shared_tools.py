#!/usr/bin/env python3
"""Stage two exact upstream tools, without publishing or claiming in-car compatibility."""
import copy
import hashlib
import json
import pathlib
import subprocess
import sys
import tarfile
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
UPSTREAM = "4974da7d4bfe033e7b87cbb506b847e9e66c02f7"
DEPLOY = "9af55573ceba5ed521127208040e0c049cd85742"
VERSIONS = {"idrive7-renderd": "2.1.20", "mgu-inputgate": "1.3.0"}
BASELINE = {"idrive7-renderd": "2.1.19", "mgu-inputgate": "1.2.2"}
def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()
def ver(value):
    numbers = tuple(map(int, value.split(".")))
    assert len(numbers) == 3
    return numbers
def index(catalog):
    result = {e["id"]: e for e in catalog["components"]}
    assert len(result) == len(catalog["components"]), "duplicate components"
    return result
def closure(idx, cid, seen=None):
    seen = set() if seen is None else seen
    if cid in seen:
        return seen
    assert cid in idx, cid
    seen.add(cid)
    for dep, minimum in idx[cid].get("requires", {}).items():
        assert dep in idx and ver(idx[dep]["version"]) >= ver(minimum), (cid, dep, minimum)
        closure(idx, dep, seen)
    return seen
def fetch_exact(entry, out):
    artifact = entry["artifact"]
    u = urllib.parse.urlsplit(artifact["url"])
    assert u.scheme == "https" and u.netloc == "github.com" and "/releases/download/" in u.path
    assert 0 < artifact["size"] <= 200 * 1024 * 1024
    path = out / (entry["id"] + "@" + entry["version"] + ".tgz")
    assert path.name == artifact["name"]
    with urllib.request.urlopen(artifact["url"], timeout=90) as response, path.open("wb") as target:
        remaining=artifact["size"]
        while remaining:
            chunk=response.read(min(remaining, 1024*1024))
            assert chunk, "truncated archive"
            target.write(chunk)
            remaining-=len(chunk)
        assert not response.read(1), "oversized archive"
    assert digest(path)==artifact["sha256"], entry["id"]
    return path
def read_component(package):
    with tarfile.open(package,"r:gz") as t:
        members=t.getmembers()
        assert len({m.name for m in members}) == len(members)
        for m in members:
            p=pathlib.PurePosixPath(m.name)
            assert not p.is_absolute() and ".." not in p.parts and (m.isfile() or m.isdir()),m.name
        spec=json.load(t.extractfile("component.json"))
        for f in spec.get("files",[]):
            assert hashlib.sha256(t.extractfile("files/"+f["path"]).read()).hexdigest()==f["sha256"],f["path"]
        return spec
def stage(catalog, artifacts, source_specs):
    baseline=index(catalog); updated=copy.deepcopy(catalog); new=index(updated)
    for cid,version in VERSIONS.items():
        assert baseline[cid]["version"] == BASELINE[cid]
        path=artifacts / (cid+"@"+version+".tgz")
        spec=read_component(path)
        old=baseline[cid]
        assert (spec["id"],spec["kind"],spec["version"]) == (cid,"tool",version)
        source=source_specs[cid]
        assert (source["id"],source["kind"],source["version"])==(cid,"tool",version),cid
        # deploy/hu intentionally strips catalog-only requires from the packed manifest.
        assert source.get("requires",{})==old.get("requires",{}),cid
        if "requires" in spec:
            assert spec["requires"]==source.get("requires",{}),cid
        assert set(old.get("mguHmi",[])) <= set(spec.get("mguHmi",[])), cid  # retain the narrower ID7 catalog scope
        new[cid]["version"]=version
        if "highest" in new[cid]: new[cid]["highest"]=version
        new[cid]["artifact"]={"name":path.name,"size":path.stat().st_size,"sha256":digest(path),"url":path.name}
    for cid in new:
        closure(new,cid)
        if cid not in VERSIONS:
            assert new[cid]==baseline[cid], cid
    affected = sorted(cid for cid in new if cid not in VERSIONS and set(VERSIONS)&closure(new,cid))
    assert new["m_tube_v2"]==baseline["m_tube_v2"]
    return updated,affected
def main():
    out=pathlib.Path(sys.argv[1]);out.mkdir(exist_ok=True)
    baseline=json.loads((ROOT/"catalog.json").read_text())
    source=ROOT/"idrive-source"/"kit"/"renderd"
    source_specs={cid:json.loads((source/rel/"component.json").read_text()) for cid,rel in {"idrive7-renderd":"prebuilt","mgu-inputgate":"inputgate/tool"}.items()}
    staged,affected=stage(baseline,out,source_specs)
    old=index(baseline); new=index(staged)
    cache=out/"consumer-archives";cache.mkdir(exist_ok=True)
    evidence={}
    for cid in affected:
        path=fetch_exact(old[cid], cache)
        evidence[cid]={"version":old[cid]["version"],"sha256":digest(path),"closure":sorted(closure(new,cid)),"status":"exact published binary and minimum dependency contract verified; physical validation pending"}
        # Every consumer remains the exact original published binary. Do not execute it or rebuild M_Tube.
        path.unlink()
    cache.rmdir()
    (out/"candidate-catalog.json").write_text(json.dumps(staged,indent=2,ensure_ascii=False)+"\n")
    (out/"qualification.json").write_text(json.dumps({"upstreamCommit":UPSTREAM,"deployCommit":DEPLOY,"newTools":{cid:new[cid]["artifact"] for cid in VERSIONS},"consumerEvidence":evidence,"rendererHostRegression":"passed (workflow preceding gate)","physicalValidation":"pending","publishable":False,"ownerFrozenApp":"m_tube_v2 remains byte-for-byte unchanged; no automatic promotion of shared runtime"},indent=2)+"\n")
    print("Staged two tools; verified exact",len(affected),"consumer artifacts. No publication.")
if __name__=="__main__":
    main()
