"""Audit + draft or verified export for one local or explicitly authorized HTTPS pack."""
from contextlib import contextmanager
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

from safe_download import download, MAX_DOWNLOAD


def draft_mappings(pack, bridge):
    """Only recognize modern direct single-layer generated models; base item is unknown.
    A Java item_model asset does NOT establish which in-game base item carries it.
    Never turn this draft into production mappings without explicit verified data.
    """
    candidates=[];skipped=[]
    if "pack.mcmeta" not in pack.entries:
        return {"candidates":[],"skipped":[],"note":"Expected Java pack; no mappings inferred."}
    def rid(value):
        if not isinstance(value,str):raise ValueError
        return bridge.identifier(value if ":" in value else "minecraft:"+value,"resource ID")
    for path in sorted(pack.entries):
        m=re.fullmatch(r"assets/([a-z0-9_.-]+)/items/([a-z0-9_./-]+)\.json",path)
        if not m:continue
        if len(candidates)+len(skipped)>=bridge.MAX_ITEMS:
            return {"candidates":candidates,"skipped":skipped,"truncated":True,
                    "note":"Draft only. Additional definitions omitted at bound; exact base item and mapping must be verified."}
        try:
            logical=rid(m[1]+":"+m[2])
            definition=bridge.loads(pack.read(path,bridge.MAX_SPEC))
            if not isinstance(definition,dict) or set(definition)!={"model"}:raise ValueError
            obj=definition["model"]
            if not isinstance(obj,dict) or set(obj)!={"type","model"} or obj.get("type")!="minecraft:model":raise ValueError
            model=rid(obj["model"]);ns,loc=model.split(":",1)
            model_path=f"assets/{ns}/models/{loc}.json"
            data=bridge.loads(pack.read(model_path,bridge.MAX_SPEC))
            if not isinstance(data,dict) or set(data)!={"parent","textures"} or data["parent"] not in ("minecraft:item/generated","item/generated"):raise ValueError
            texture_obj=data["textures"]
            if not isinstance(texture_obj,dict) or set(texture_obj)!={"layer0"}:raise ValueError
            texture=rid(texture_obj["layer0"])
            ns2,loc2=texture.split(":",1)
            tex_path=f"assets/{ns2}/textures/{loc2}.png"
            if tex_path+".mcmeta" in pack.entries:raise ValueError
            dims=bridge.png_structure(pack.read(tex_path))
            candidates.append({"java_item":None,"type":"definition","model":logical,
                               "bedrock_identifier":None,"texture":tex_path,
                               "confirmed_flat_icon":False,"mapping_confirmed":False,
                               "source_evidence":[path,model_path,tex_path],"size":list(dims),
                               "status":"draft_missing_actual_java_base_and_identifier"})
        except (ValueError,KeyError,UnicodeError,OSError,RuntimeError):
            skipped.append({"definition_path":path,"reason":"unresolved_or_nontrivial_model; inspect manually/Rainbow"})
    return {"candidates":candidates,"skipped":skipped,"truncated":False,
            "note":"File evidence proves definition/model/PNG paths, not the server item_model assignment or base item. Confirm actual item data and choose unique Bedrock identifiers in a separate spec. No mapping invented."}


def source_file(args):
    if args.source is not None and args.url_stdin:
        raise ValueError("use only one source: local path, URL, or --url-stdin")
    if args.url_stdin:
        if not args.authorized_download:
            raise ValueError("explicit download authorization required before reading a URL")
        if sys.stdin.isatty():
            url=getpass.getpass("Authorized direct HTTPS ZIP URL (hidden): ")
        else:
            url=sys.stdin.readline(8194).rstrip("\r\n")
        if not url or len(url)>8192 or not url.startswith("https://"):
            raise ValueError("expected authorized direct HTTPS ZIP URL")
        return url
    if args.source is None:
        raise ValueError("provide a local ZIP/directory, or --url-stdin with --authorized-download")
    return args.source


def publish(stage,out):
    """Exclusive directory and file creation; no overwrite, including existing symlink."""
    out=Path(out)
    out.mkdir(exist_ok=False)
    for p in sorted(Path(stage).rglob("*")):
        dst=out/p.relative_to(stage)
        if p.is_dir(): dst.mkdir(exist_ok=False)
        else:
            with p.open("rb") as src,dst.open("xb") as sink:
                shutil.copyfileobj(src,sink)


def process(args,bridge,*,downloader=download):
    source=source_file(args)
    out=Path(args.out)
    if out.exists() or out.is_symlink():raise ValueError("output directory already exists")
    # Explicit spec is separate and caller-authorized; never trust embedded spec/plugin text.
    spec=None
    if args.spec:
        p=Path(args.spec)
        if p.is_symlink() or p.stat().st_size>bridge.MAX_SPEC:raise ValueError("spec symlink or too large")
        spec=bridge.loads(p.read_bytes())
    with tempfile.TemporaryDirectory(prefix="bhh-pack-bridge-") as td:
        temp=Path(td)
        if source.startswith("https://"):
            if not args.authorized_download:raise ValueError("explicit download authorization required")
            src=temp/"source.zip"
            meta=downloader(source,src,True)
            provenance={"kind":"authorized_https_zip",**meta}
        elif "://" in source:
            # Do not echo a malformed/private-scheme URL.
            raise ValueError("only authorized direct HTTPS ZIP links supported; use local ZIP otherwise")
        else:
            src=Path(source)
            provenance={"kind":"local_directory" if src.is_dir() else "local_zip"}
        with bridge.Pack(src) as pack:
            summary=bridge.audit(pack)
            draft=draft_mappings(pack,bridge)
            stage=temp/"result"
            if spec is not None:
                built=bridge.build(pack,spec,stage)
                mapping=bridge.loads((stage/"custom_mappings/bhh_items.json").read_bytes())
                with bridge.Pack(stage/"pack.mcpack") as bedrock:
                    check=bridge.verify(bedrock,mapping)
                result={"status":"exported_static_2d","count":built["count"],"verify":check,
                        "pack_sha256":built["pack_sha256"]}
            else:
                stage.mkdir()
                result={"status":"audit_and_mapping_draft_only","count":0,
                        "next":"Supply documented exact Java base item + item_model/CMD, unique Bedrock identifier and flat PNG confirmation in separate spec.json. For complex content use Rainbow; nothing converted."}
            report={"source":provenance,"audit":summary,"draft":draft,"result":result,
                    "scope":"Static PNG 2D only; audio, 3D, furniture, UI, behavior not exported; no Minecraft client test."}
            (stage/"audit.json").write_bytes(bridge.dump(summary))
            (stage/"mapping-draft.json").write_bytes(bridge.dump(draft))
            (stage/"pipeline-report.json").write_bytes(bridge.dump(report))
            publish(stage,out)
        return report

