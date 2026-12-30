"""Export verified, already aligned PNG x4 assets without altering source files."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path, PurePosixPath
from PIL import Image


def safe_file(root, name):
    if not isinstance(name, str) or not name or "\\" in name or ":" in name:
        raise ValueError("Use a relative portable PNG path")
    rel = PurePosixPath(name)
    if rel.is_absolute() or ".." in rel.parts or rel.suffix.lower() != ".png":
        raise ValueError("Use a PNG path inside the spec directory")
    p = root
    for part in rel.parts:
        p = p / part
        if p.is_symlink():
            raise ValueError("Symlinks are not supported")
    if not p.is_file() or p.stat().st_size > 16 * 1024 * 1024:
        raise ValueError("Source must be a regular PNG file <=16 MiB")
    return p


def compile_spec(raw, root):
    if not isinstance(raw, dict) or set(raw) != {"assets"} or not isinstance(raw["assets"], list) or not 1 <= len(raw["assets"]) <= 128:
        raise ValueError("Expected 1–128 assets")
    seen = set()
    prepared = []
    total_pixels = 0
    for a in raw["assets"]:
        if not isinstance(a, dict) or set(a) != {"group", "id", "file", "pivot", "mode"}:
            raise ValueError("Invalid asset fields")
        g, i, pv, mode = a["group"], a["id"], a["pivot"], a["mode"]
        if not isinstance(g, str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,31}", g) or type(i) is not int or not 1 <= i <= 999999 or (g, i) in seen:
            raise ValueError("Invalid group or ID, or duplicate ID")
        # Avoid Windows reserved folder names.
        if g in {"con", "prn", "aux", "nul", *(f"com{n}" for n in range(1,10)), *(f"lpt{n}" for n in range(1,10))}:
            raise ValueError("Reserved group folder name")
        seen.add((g,i))
        if mode not in ("pixel","hd") or not isinstance(pv,list) or len(pv)!=2 or any(type(v) is not int for v in pv):
            raise ValueError("Invalid mode or pivot")
        path = safe_file(root, a["file"])
        with Image.open(path) as im:
            w,h = im.size
            if im.format != "PNG" or getattr(im,"n_frames",1) != 1 or min(w,h)<4 or max(w,h)>4096 or w%4 or h%4:
                raise ValueError("Static PNG x4 dimensions must be 4–4096 and multiples of four")
            if not (0<=pv[0]<=w and 0<=pv[1]<=h):
                raise ValueError("Pivot outside canvas")
            total_pixels += w*h
            if total_pixels > 32_000_000:
                raise ValueError("Batch pixel budget exceeded")
            im.load()
            rgba=im.convert("RGBA")
            if rgba.getchannel("A").getbbox() is None:
                raise ValueError("Completely transparent source")
        prepared.append((g,i,pv,mode,rgba))
    return prepared


def export(raw, root, out):
    if out.exists() or out.is_symlink():
        raise FileExistsError("Output already exists")
    items = compile_spec(raw,root)
    out.mkdir(parents=False,exist_ok=False)
    manifest = []
    for g,i,pv,mode,im in items:
        w,h=im.size
        files=[]
        for scale in (1,2,3,4):
            folder=out/g/f"x{scale}"
            folder.mkdir(parents=True,exist_ok=True)
            path=folder/f"{i}.png"
            size=(w*scale//4,h*scale//4)
            resampling = Image.Resampling.NEAREST if mode=="pixel" else Image.Resampling.LANCZOS
            frame=im if scale==4 else im.resize(size,resampling)
            with path.open("xb") as f:
                frame.save(f,format="PNG")
            files.append({"path":path.relative_to(out).as_posix(),"size":list(size),"sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
        manifest.append({"group":g,"id":i,"pivot_x4":pv,"pivot_normalized":[pv[0]/w,pv[1]/h],"mode":mode,"files":files})
    result = {"assets":manifest,"count":len(manifest),"scope":"PNG scaling and metadata only; no engine import or animation verification"}
    with (out/"manifest.json").open("x",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
    return result


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("spec",type=Path)
    ap.add_argument("--out",type=Path,required=True)
    a=ap.parse_args()
    try:
        if a.spec.stat().st_size>131072:
            raise ValueError("Spec too large")
        result=export(json.loads(a.spec.read_text(encoding="utf-8")),a.spec.parent.resolve(),a.out)
    except (OSError,ValueError,Image.DecompressionBombError) as e:
        print(f"Export failed: {e}",file=sys.stderr)
        return 2
    print(json.dumps({"count":result["count"],"png":result["count"]*4},indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
