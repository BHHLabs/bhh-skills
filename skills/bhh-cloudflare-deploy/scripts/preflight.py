"""Read-only static publish-directory preflight; no file content or network access."""
import argparse
import json
import os
from pathlib import Path
import stat
import re
import sys

LIMITS={"pages-dashboard":1000,"pages-cli-free":20000,"workers-free":20000}
MAX_ASSET=25*1024*1024
SENSITIVE_DIRS={".git",".svn","node_modules",".wrangler",".ssh"}
SENSITIVE_SUFFIXES={".pem",".key",".p12",".pfx",".sqlite",".sqlite3",".db",".sql"}
SENSITIVE_NAMES={"id_rsa","id_ed25519","credentials.json","secrets.json","wrangler.toml","wrangler.json","wrangler.jsonc","cloudflare.config.ts"}

def sensitive(name):
    n=name.casefold()
    return n.startswith((".env",".dev.vars")) or n in SENSITIVE_NAMES or Path(n).suffix in SENSITIVE_SUFFIXES or n in SENSITIVE_DIRS

def audit(root,method):
    if method not in LIMITS or root.is_symlink() or not root.is_dir():
        raise ValueError("Expected existing ordinary build directory and defined method")
    errors=[]; seen=set(); files=0; scanned=0; total=0
    index=False
    def issue(code,rel):
        # Paths are not output, since file names can themselves contain confidential data.
        errors.append({"code":code,"entry":scanned})
    stack=[(root,"")]
    while stack:
        current,prefix=stack.pop()
        with os.scandir(current) as entries:
            for entry in entries:
                scanned+=1
                if scanned>LIMITS[method]*3+1024:
                    raise ValueError("Directory traversal limit exceeded; narrow the build output")
                rel=f"{prefix}/{entry.name}" if prefix else entry.name
                folded=rel.casefold()
                if folded in seen:
                    issue("case-collision",rel)
                seen.add(folded)
                if sensitive(entry.name):
                    issue("potential-sensitive-or-development-file",rel)
                    continue
                if entry.is_symlink():
                    issue("symlink",rel);continue
                m=entry.stat(follow_symlinks=False)
                if stat.S_ISDIR(m.st_mode):
                    stack.append((Path(entry.path),rel))
                elif stat.S_ISREG(m.st_mode):
                    files+=1;total+=m.st_size
                    if rel=="index.html": index=True
                    if m.st_size>MAX_ASSET:issue("asset-too-large",rel)
                else:
                    issue("unsupported-file-type",rel)
    if not index:errors.append({"code":"missing-root-index"})
    if files>LIMITS[method]:errors.append({"code":"file-limit-exceeded"})
    return {"ok":not errors,"method":method,"files":files,"total_bytes":total,"issues":errors,"scope":"static file names and metadata only; inspect contents separately; no upload"}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    parser.add_argument("--method",choices=LIMITS,required=True)
    a=parser.parse_args()
    try:
        result=audit(a.directory,a.method)
    except (ValueError,OSError):
        print("Cannot inspect build folder; check directory and traversal limit.",file=sys.stderr);return 2
    print(json.dumps(result,indent=2))
    return 0 if result["ok"] else 1
if __name__=="__main__":raise SystemExit(main())
