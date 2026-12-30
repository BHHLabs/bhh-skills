"""Bounded, local Java pack inventory + explicit flat PNG Bedrock export (Geyser items v2).
Not a general semantic converter; never starts a game server or extracts archives.
"""
import argparse
from collections import Counter, defaultdict
from contextlib import contextmanager
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import uuid
import zipfile
import zlib

MAX_FILES=30000
MAX_TOTAL=512*1024*1024
MAX_MEMBER=16*1024*1024
MAX_ARCHIVE=512*1024*1024
MAX_SPEC=1024*1024
MAX_ITEMS=1000
ID=re.compile(r"[a-z0-9_.-]+:[a-z0-9_./-]+")
PNG_SIGNATURE=b"\x89PNG\r\n\x1a\n"


def fail(msg): raise ValueError(msg)


def unique_pairs(pairs):
    d={}
    for k,v in pairs:
        if k in d:fail(f"duplicate JSON key: {k}")
        d[k]=v
    return d


def loads(data):
    return json.loads(data.decode("utf-8-sig"),object_pairs_hook=unique_pairs,
                      parse_constant=lambda x:fail(f"invalid JSON constant {x}"))


def dump(obj): return (json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode("utf-8")


def safe_path(name):
    if not name or "\\" in name or ":" in name or "\x00" in name or name.startswith("/"):
        fail(f"unsafe path: {name!r}")
    p=PurePosixPath(name)
    if any(x in {".",".."} for x in name.split("/")) or p.as_posix()!=name:
        fail(f"unsafe or noncanonical path: {name!r}")
    if any(x.endswith((" ",".")) for x in p.parts):
        fail(f"nonportable path: {name!r}")
    return name


class Pack:
    def __init__(self,source):
        self.source=Path(source);self.z=None;self.entries={};self.fold=set();self.folders={};self.total=0
        try:
            if self.source.is_symlink():fail("source cannot be a symlink")
            if self.source.is_dir():
                for folder,dirs,files in os.walk(self.source,followlinks=False):
                    for d in dirs:
                        if (Path(folder)/d).is_symlink():fail("symlink directory rejected")
                        self.add_folder((Path(folder)/d).relative_to(self.source).as_posix())
                    for n in files:
                        p=Path(folder)/n
                        if p.is_symlink() or not p.is_file():fail("nonregular file rejected")
                        self.add(p.relative_to(self.source).as_posix(),p.stat().st_size,p)
            else:
                if not self.source.is_file() or self.source.stat().st_size>MAX_ARCHIVE:fail("ZIP source missing or too large")
                self.z=zipfile.ZipFile(self.source)
                if len(self.z.infolist())>MAX_FILES:fail("ZIP entry count limit exceeded")
                explicit_dirs=set()
                for info in self.z.infolist():
                    n=info.filename.rstrip("/") if info.is_dir() else info.filename
                    safe_path(n)
                    kind=stat.S_IFMT(info.external_attr>>16)
                    if stat.S_ISLNK(info.external_attr>>16) or kind not in (0,stat.S_IFREG,stat.S_IFDIR):
                        fail("nonregular ZIP member rejected")
                    if info.flag_bits&1:fail("encrypted ZIP member not supported")
                    if info.is_dir():
                        if n.casefold() in explicit_dirs:fail("duplicate directory entry")
                        explicit_dirs.add(n.casefold());self.add_folder(n)
                    else:self.add(n,info.file_size,info)
            for name in self.entries:
                p=PurePosixPath(name)
                if any(parent.as_posix() in self.entries for parent in p.parents if str(parent)!="."):
                    fail("file/folder path collision")
        except Exception:
            self.close();raise

    def add_folder(self,name):
        safe_path(name)
        for folder in [name,*[p.as_posix() for p in PurePosixPath(name).parents if str(p)!="."]]:
            key=folder.casefold()
            if key in self.fold or (key in self.folders and self.folders[key]!=folder):fail("file/folder or case-colliding directory path")
            self.folders[key]=folder
            if len(self.folders)>MAX_FILES:fail("directory count limit exceeded")

    def add(self,name,size,ref):
        safe_path(name)
        if name.casefold() in self.fold or name.casefold() in self.folders:fail(f"duplicate or case-colliding path: {name!r}")
        parent=PurePosixPath(name).parent
        if str(parent)!=".":self.add_folder(parent.as_posix())
        if size>MAX_MEMBER:fail(f"file exceeds {MAX_MEMBER} bytes: {name}")
        self.total+=size
        if len(self.entries)>=MAX_FILES or self.total>MAX_TOTAL:fail("pack exceeds bounded inspection limits")
        self.fold.add(name.casefold());self.entries[name]=ref

    def read(self,name,limit=MAX_MEMBER):
        safe_path(name)
        if name not in self.entries:fail(f"missing member {name!r}")
        ref=self.entries[name]
        if self.z:
            if ref.file_size>limit:fail(f"member exceeds limit: {name!r}")
            with self.z.open(ref) as f:data=f.read(limit+1)
        else:
            if ref.is_symlink():fail("source became a symlink")
            with ref.open("rb") as f:data=f.read(limit+1)
        if len(data)>limit:fail(f"member exceeds limit: {name!r}")
        return data

    def close(self):
        if self.z:self.z.close();self.z=None
    def __enter__(self): return self
    def __exit__(self,*_): self.close()


def audit(pack):
    names=set(pack.entries)
    count=Counter();namespaces=set();configs=[]
    if "pack.mcmeta" in names:kind="java"
    elif "manifest.json" in names:kind="bedrock"
    else:kind="unknown_or_plugin_folder"
    for n in sorted(names):
        p=n.split("/")
        suffix=PurePosixPath(n).suffix.lower()
        if len(p)>=4 and p[0]=="assets":
            namespaces.add(p[1]);group=p[2]
            count[group]+=1
            if group=="textures" and suffix==".png":count["png"]+=1
        if suffix in {".yaml",".yml"}:configs.append(n)
        if suffix in {".ogg",".wav",".mp3"}:count["audio_files"]+=1
        if suffix==".jar":count["jars_not_executed"]+=1
    metadata=None
    if kind=="java":metadata=loads(pack.read("pack.mcmeta",MAX_SPEC))
    elif kind=="bedrock":metadata=loads(pack.read("manifest.json",MAX_SPEC))
    hints=sorted({name for name in ("itemsadder","nexo","oraxen")
                  if any(name in n.casefold().split("/") for n in names)})
    textures=[n for n in sorted(names) if re.fullmatch(r"assets/[a-z0-9_.-]+/textures/.+\.png",n)]
    return {"kind":kind,"files":len(names),"uncompressed_bytes":pack.total,
            "namespaces":sorted(namespaces),"counts":dict(count),"plugin_path_hints":hints,
            "config_yaml_count":len(configs),"texture_candidates":textures[:200],
            "texture_candidates_total":len(textures),"metadata":metadata,
            "notes":["Path hints do not establish which plugin produced a pack.",
                     "Only a verified base item and item_model/CMD can produce mappings. No conversion was performed.",
                     "Candidates are inventory paths, not verified flat icons. No client rendering test."]}


def identifier(s,label):
    if not isinstance(s,str) or not ID.fullmatch(s) or any(x in ("","..",".") for x in s.split(":",1)[1].split("/")):
        fail(f"invalid {label}: {s!r}")
    return s


def triple(v,label):
    if not isinstance(v,list) or len(v)!=3 or any(type(x) is not int or not 0<=x<=2147483647 for x in v):
        fail(f"{label} must be a nonnegative integer triple")
    return v


def png_structure(data):
    if not data.startswith(PNG_SIGNATURE):fail("not PNG")
    p=8;chunks=0;w=h=None;idat=False
    while p<len(data):
        if p+12>len(data):fail("truncated PNG chunk")
        size=struct.unpack_from(">I",data,p)[0];tag=data[p+4:p+8];end=p+12+size
        if end>len(data):fail("truncated PNG payload")
        body=data[p+8:p+8+size]
        crc=struct.unpack_from(">I",data,p+8+size)[0]
        if zlib.crc32(tag+body)&0xffffffff!=crc:fail("PNG CRC mismatch")
        chunks+=1
        if chunks>10000:fail("too many PNG chunks")
        if chunks==1:
            if tag!=b"IHDR" or size!=13:fail("invalid PNG IHDR")
            w,h,depth,ctype,compression,filter_method,interlace=struct.unpack(">IIBBBBB",body)
            if not 0<w<=4096 or not 0<h<=4096 or w*h>4_194_304:fail("PNG exceeds dimensions/pixel limit")
            if ctype not in {0,2,3,4,6} or depth not in {1,2,4,8,16} or compression or filter_method or interlace not in (0,1):
                fail("invalid PNG header")
        elif tag==b"IHDR":fail("duplicate PNG IHDR")
        if tag in (b"acTL",b"fcTL",b"fdAT"):fail("animated PNG not supported")
        if tag==b"IDAT":idat=True
        if tag==b"IEND":
            if size or not idat or end!=len(data):fail("invalid PNG end")
            return w,h
        p=end
    fail("missing PNG IEND")


def plan(pack,spec):
    if "pack.mcmeta" not in pack.entries:fail("expected Java pack with top-level pack.mcmeta")
    loads(pack.read("pack.mcmeta",MAX_SPEC))
    if not isinstance(spec,dict):fail("spec must be object")
    name=spec.get("pack_name")
    if not isinstance(name,str) or not name.strip() or len(name)>100:fail("invalid pack_name")
    try: pack_uuid=uuid.UUID(spec["pack_uuid"])
    except (ValueError,KeyError,AttributeError,TypeError):fail("valid unique pack_uuid required")
    if pack_uuid.int==0:fail("nil pack UUID not allowed")
    version=triple(spec.get("version"),"version")
    min_engine=triple(spec.get("min_engine_version"),"min_engine_version")
    entries=spec.get("items")
    if not isinstance(entries,list) or not 1<=len(entries)<=MAX_ITEMS:fail("items must be nonempty (max 1000)")
    seen=set();combos=set();atlas={};mappings=defaultdict(list);pngs={};report=[];total=0
    for row in entries:
        if not isinstance(row,dict):fail("item must be object")
        allowed={"java_item","type","model","custom_model_data","bedrock_identifier","display_name","texture","confirmed_flat_icon","mapping_confirmed","source_evidence","display_handheld"}
        if set(row)-allowed:fail("unsupported item keys: "+str(sorted(set(row)-allowed)))
        if row.get("confirmed_flat_icon") is not True or row.get("mapping_confirmed") is not True:
            fail("explicit flat icon and exact mapping confirmation required")
        evidence=row.get("source_evidence")
        if not isinstance(evidence,str) or not evidence.strip() or len(evidence)>500:fail("source_evidence required (max 500 characters)")
        java=identifier(row.get("java_item"),"java_item")
        if not java.startswith("minecraft:"):fail("only vanilla base item identifiers supported")
        bed=identifier(row.get("bedrock_identifier"),"bedrock_identifier")
        if bed.startswith("minecraft:") or bed in seen:fail("reserved or duplicate bedrock identifier")
        seen.add(bed)
        typ=row.get("type");definition={"type":typ,"bedrock_identifier":bed}
        if typ=="definition":
            if "custom_model_data" in row:fail("definition cannot also specify CMD")
            selector=identifier(row.get("model"),"model");definition["model"]=selector
        elif typ=="legacy":
            if "model" in row:fail("legacy cannot also specify model")
            selector=row.get("custom_model_data")
            if type(selector) is not int or not 0<=selector<=2147483647:fail("legacy requires integer custom_model_data")
            definition["custom_model_data"]=selector
        else:fail("supported types: definition or legacy")
        combo=(java,typ,selector)
        if combo in combos:fail("duplicate Java base/selector, no predicates supported")
        combos.add(combo)
        path=row.get("texture")
        if not isinstance(path,str) or not re.fullmatch(r"assets/[a-z0-9_.-]+/textures/[a-z0-9_./-]+\.png",path):fail("texture must be a Java PNG asset path")
        safe_path(path)
        if path+".mcmeta" in pack.entries:fail("animated or metadata-driven texture not supported")
        data=pack.read(path);w,h=png_structure(data)
        total+=len(data)
        if total>MAX_TOTAL:fail("output texture byte limit exceeded")
        alias=bed.replace(":","_").replace("/","_")+"_"+hashlib.sha256(bed.encode()).hexdigest()[:12]
        out=f"textures/items/{alias}.png"
        if out in pngs:fail("output texture collision")
        pngs[out]=data
        atlas[bed]={"textures":[out.removesuffix(".png")]}
        opts={"icon":bed}
        if "display_handheld" in row:
            if type(row["display_handheld"]) is not bool:fail("display_handheld must be boolean")
            opts["display_handheld"]=row["display_handheld"]
        definition["bedrock_options"]=opts
        if "display_name" in row:
            if not isinstance(row["display_name"],str) or not 1<=len(row["display_name"])<=200:fail("invalid display_name")
            definition["display_name"]=row["display_name"]
        mappings[java].append(definition)
        report.append({"java_item":java,"type":typ,"selector":selector,"bedrock_identifier":bed,
                       "source_texture":path,"output_texture":out,"size":[w,h],"sha256":hashlib.sha256(data).hexdigest(),
                       "source_evidence":evidence,"status":"static_export_not_client_tested"})
    desc="BHH Pack Bridge: explicit 2D item textures"
    manifest={"format_version":2,"header":{"name":name,"description":desc,"uuid":str(pack_uuid),
              "version":version,"min_engine_version":min_engine},
              "modules":[{"description":desc,"type":"resources","uuid":str(uuid.uuid5(pack_uuid,"resources")),"version":version}]}
    texture={"resource_pack_name":"bhh_"+pack_uuid.hex,"texture_name":"atlas.items","texture_data":atlas}
    mapping={"format_version":2,"items":dict(mappings)}
    return manifest,texture,mapping,pngs,{"count":len(report),"items":report,"limits":"Explicit static 2D only; no 3D, behavior, automatic plugin mapping or client render tests."}


def build(pack,spec,out):
    out=Path(out)
    if out.exists() or out.is_symlink():fail("output directory already exists")
    manifest,atlas,mapping,pngs,report=plan(pack,spec)
    # Write only after the complete spec and all selected assets have passed checks.
    out.mkdir(exist_ok=False)
    sub=out/"custom_mappings";sub.mkdir()
    with zipfile.ZipFile(out/"pack.mcpack","x",zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json",dump(manifest))
        z.writestr("textures/item_texture.json",dump(atlas))
        for n,data in sorted(pngs.items()):z.writestr(n,data)
    (sub/"bhh_items.json").write_bytes(dump(mapping))
    report["pack_sha256"]=hashlib.sha256((out/"pack.mcpack").read_bytes()).hexdigest()
    (out/"report.json").write_bytes(dump(report))
    return report


def verify(pack,mapping):
    m=loads(pack.read("manifest.json",MAX_SPEC));atlas=loads(pack.read("textures/item_texture.json",MAX_SPEC))
    if not isinstance(m,dict) or m.get("format_version")!=2:fail("manifest v2 expected")
    h=m.get("header");mods=m.get("modules")
    if not isinstance(h,dict) or not isinstance(mods,list) or len(mods)!=1 or not isinstance(mods[0],dict) or mods[0].get("type")!="resources":fail("expected one resources module")
    try: a=uuid.UUID(h["uuid"]);b=uuid.UUID(mods[0]["uuid"])
    except (ValueError,KeyError,TypeError,AttributeError):fail("invalid manifest UUID")
    if a==b or a.int==0 or b.int==0:fail("manifest UUID collision/nil")
    if triple(h.get("version"),"version")!=triple(mods[0].get("version"),"module version"):fail("version mismatch")
    triple(h.get("min_engine_version"),"min_engine_version")
    if not isinstance(atlas,dict) or atlas.get("texture_name")!="atlas.items" or not isinstance(atlas.get("texture_data"),dict):fail("invalid atlas")
    textures=atlas["texture_data"]
    if not isinstance(mapping,dict) or mapping.get("format_version")!=2 or not isinstance(mapping.get("items"),dict):fail("Geyser v2 items mapping expected")
    seen=set();combos=set();used=set()
    for java,entries in mapping["items"].items():
        identifier(java,"java_item")
        if not java.startswith("minecraft:") or not isinstance(entries,list) or not entries:fail("invalid Java base or empty definitions")
        for d in entries:
            if not isinstance(d,dict) or d.get("type") not in ("definition","legacy"):fail("unsupported verification definition type")
            typ=d["type"];bed=identifier(d.get("bedrock_identifier"),"bedrock identifier")
            if bed.startswith("minecraft:") or bed in seen:fail("duplicate or reserved Bedrock identifier")
            seen.add(bed)
            selector=identifier(d.get("model"),"model") if typ=="definition" else d.get("custom_model_data")
            if typ=="legacy" and (type(selector) is not int or not 0<=selector<=2147483647):fail("invalid legacy CMD")
            combo=(java,typ,selector)
            if combo in combos:fail("duplicate Java selector")
            combos.add(combo)
            options=d.get("bedrock_options")
            if not isinstance(options,dict) or not isinstance(options.get("icon"),str):fail("explicit icon is required for this subset")
            icon=options["icon"];entry=textures.get(icon)
            if not isinstance(entry,dict) or not isinstance(entry.get("textures"),list) or len(entry["textures"])!=1:fail("missing or unsupported atlas entry")
            path=entry["textures"][0]
            if not isinstance(path,str) or not path.startswith("textures/items/") or path.endswith(".png"):fail("invalid texture path")
            png_structure(pack.read(path+".png"));used.add(icon)
    if not seen:fail("no item definitions")
    extra=sorted(set(textures)-used)
    return {"ok":True,"item_count":len(seen),"unused_atlas_keys":extra,"scope":"static manifest, PNG structure and v2 icon mapping subset; no game/client test"}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("audit");a.add_argument("source",type=Path)
    b=sub.add_parser("build-2d");b.add_argument("source",type=Path);b.add_argument("spec",type=Path);b.add_argument("--out",required=True,type=Path)
    v=sub.add_parser("verify");v.add_argument("source",type=Path);v.add_argument("mapping",type=Path)
    q=sub.add_parser("process");q.add_argument("source",nargs="?");q.add_argument("--url-stdin",action="store_true");q.add_argument("--authorized-download",action="store_true");q.add_argument("--spec",type=Path);q.add_argument("--out",required=True,type=Path)
    args=p.parse_args(argv)
    try:
        if args.cmd=="process":
            from pipeline import process
            # This module may be launched as __main__; provide the existing bridge API.
            res=process(args,sys.modules[__name__])
        else:
            with Pack(args.source) as pack:
                if args.cmd=="audit":res=audit(pack)
                elif args.cmd=="build-2d":
                    if args.spec.stat().st_size>MAX_SPEC:fail("spec too large")
                    res=build(pack,loads(args.spec.read_bytes()),args.out)
                else:
                    if args.mapping.stat().st_size>MAX_SPEC:fail("mapping too large")
                    res=verify(pack,loads(args.mapping.read_bytes()))
        print(json.dumps(res,ensure_ascii=False,indent=2));return 0
    except (ValueError,OSError,RuntimeError,zipfile.BadZipFile,UnicodeError) as exc:
        print("Error: "+str(exc),file=sys.stderr);return 2


if __name__=="__main__":raise SystemExit(main())
