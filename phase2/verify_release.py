"""Verify Phase II public snapshot without editing assets or approval history."""
import hashlib, json, pathlib, sys
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parent
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def safe_path(root, name):
    if not isinstance(name,str) or not name or pathlib.PurePosixPath(name).is_absolute() or ".." in pathlib.PurePosixPath(name).parts or "\\" in name:
        raise ValueError("Unsafe path")
    p=(root/name).resolve()
    if not p.is_relative_to(root.resolve()) or not p.is_file():
        raise ValueError("Invalid or missing file: "+name)
    return p
def verify(root=ROOT):
    root=pathlib.Path(root).resolve()
    reg=json.loads((root/"phase2/phase2-registry.json").read_text())
    phase1=json.loads((root/"SHA256SUMS.json").read_text())
    for path,expected in phase1.items():
        if digest(safe_path(root,path))!=expected:
            raise ValueError("Phase I changed: "+path)
    records={}
    for a in reg["assets"]:
        key=(a["id"],a["version"])
        if key in records: raise ValueError("Duplicate version: "+str(key))
        records[key]=a
        if a["status"]=="pending":
            if a["path"] is not None or a["sha256"] is not None: raise ValueError("Pending media exposed")
            continue
        if a["visibility"]!="public-demo" or a["status"] not in ("approved-for-demo","qa-verified-owner-review-pending") or a["lifecycle"]!="current" or not a["approval"]:
            raise ValueError("Not scoped for demo")
        p=safe_path(root,a["path"])
        if digest(p)!=a["sha256"] or p.stat().st_size!=a["bytes"]: raise ValueError("Changed asset: "+a["path"])
    for prod in reg["productions"]:
        for d in prod["dependencies"]:
            a=records.get((d["id"],d["version"]))
            if not a or a["status"]!="approved-for-demo" or any(a[k]!=d[k] for k in ("sha256","path")):
                raise ValueError("Unapproved/mismatched dependency")
            if prod["id"] not in a["usedBy"]:raise ValueError("Missing reverse relationship")
    for name, expected in reg["release_files"].items():
        if digest(safe_path(root,name))!=expected:raise ValueError("Release file changed: "+name)
    return {"phase1_files_verified":len(phase1),"phase2_files_verified":len(reg["release_files"]),"assets":len(records),"productions":len(reg["productions"])}
if __name__=="__main__":
    try:print(json.dumps(verify(),indent=2))
    except (ValueError,KeyError,OSError) as e:print(e,file=sys.stderr);sys.exit(1)
