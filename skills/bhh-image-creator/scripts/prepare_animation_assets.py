"""Validate and copy authorized local art into a portable animation asset pack."""
import argparse,json,re,shutil,tempfile,os
from pathlib import Path
from PIL import Image

ID=r"[A-Za-z0-9_-]{1,80}"
KINDS={"background","sprite","prop","foreground","midground"}

def prepare(manifest,out):
    manifest=Path(manifest).resolve();base=manifest.parent;out=Path(out)
    if out.exists():raise FileExistsError(out)
    data=json.loads(manifest.read_text(encoding="utf-8"))
    rows=data.get("assets")
    if not isinstance(rows,list) or not 1<=len(rows)<=48:raise ValueError("Cần 1–48 tài nguyên")
    prepared=[];seen=set();pixels=0;total_bytes=0
    for a in rows:
        if not isinstance(a,dict):raise ValueError("Tài nguyên không hợp lệ")
        key,path,kind,source=(a.get(k) for k in ("id","path","kind","provenance"))
        if not isinstance(key,str) or not re.fullmatch(ID,key) or key in seen:raise ValueError("ID không hợp lệ hoặc trùng")
        seen.add(key)
        if kind not in KINDS or not isinstance(source,str) or not source.strip():raise ValueError("Thiếu nhóm/nguồn tài nguyên")
        if not isinstance(path,str) or not path or ":" in path or chr(92) in path or any(k in ("",".","..") for k in path.split("/")):raise ValueError("Đường dẫn phải tương đối")
        src=(base/path).resolve()
        if not src.is_relative_to(base) or not src.is_file() or src.suffix.lower() not in {".png",".webp",".jpg",".jpeg"}:raise ValueError("Ảnh không hợp lệ")
        total_bytes+=src.stat().st_size
        if src.stat().st_size>20*1024**2 or total_bytes>80*1024**2:raise ValueError("Tài nguyên quá nặng")
        with Image.open(src) as im:
            pixels+=im.width*im.height
            if im.width*im.height>16_000_000 or pixels>40_000_000 or getattr(im,"n_frames",1)!=1:raise ValueError("Ảnh quá lớn/nhiều khung")
            im.load();lo,hi=im.convert("RGBA").getchannel("A").getextrema()
            if kind!="background" and (lo==255 or hi==0):raise ValueError("Thiếu alpha thật: "+key)
            prepared.append((key,src,{"kind":kind,"provenance":source,"width":im.width,"height":im.height,"has_alpha":lo<255 and hi>0}))
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        stage=Path(temp)/"pack";stage.mkdir();(stage/"art").mkdir();mapping={};metadata={}
        for key,src,info in prepared:
            dst=f"art/{key}{src.suffix.lower()}";shutil.copyfile(src,stage/dst);mapping[key]=dst;metadata[key]=info
        (stage/"assets.json").write_text(json.dumps({"assets":mapping,"metadata":metadata},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        if out.exists():raise FileExistsError(out)
        os.rename(stage,out)
    return {"count":len(mapping),"manifest":str(out/"assets.json")}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("manifest");p.add_argument("output");a=p.parse_args()
    print(json.dumps(prepare(a.manifest,a.output),ensure_ascii=False))
