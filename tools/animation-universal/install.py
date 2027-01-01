"""Install the two BHH Agent Skills into one explicit local project; no network."""
import argparse, datetime, json, os, shutil, tempfile
from pathlib import Path

NAMES=("bhh-hoat-hinh-2d-viet","bhh-image-creator")
TARGETS={"agents":(".agents","skills"),"claude":(".claude","skills"),"gemini":(".gemini","skills")}

def install(project,target,source,replace=False):
    project=Path(project).resolve();source=Path(source).resolve()
    if not project.is_dir():raise ValueError("Thư mục dự án không tồn tại")
    if target not in TARGETS:raise ValueError("Target không hợp lệ")
    dest=project.joinpath(*TARGETS[target])
    if not dest.resolve().is_relative_to(project):raise ValueError("Đường dẫn đích vượt thư mục dự án")
    for name in NAMES:
        p=source/name
        if not p.is_dir() or p.is_symlink() or not (p/"SKILL.md").is_file() or any(x.is_symlink() for x in p.rglob("*")):raise ValueError("Skill nguồn không đầy đủ: "+name)
        if f"name: {name}" not in (p/"SKILL.md").read_text(encoding="utf-8"):raise ValueError("Tên skill nguồn sai")
    existing=[dest/name for name in NAMES if (dest/name).exists() or (dest/name).is_symlink()]
    if any(p.is_symlink() or not p.is_dir() for p in existing):raise ValueError("Đích là symlink hoặc không phải thư mục")
    if existing and not replace:raise FileExistsError("Đã có skill; dùng --replace để lưu bản cũ rồi thay")
    dest.mkdir(parents=True,exist_ok=True)
    backup=None;installed=[];moved=[]
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        stage=Path(tmp)
        for name in NAMES:shutil.copytree(source/name,stage/name,ignore=shutil.ignore_patterns("__pycache__","*.pyc"))
        try:
            if existing:
                root=project/".bhh-skill-backups"
                if not root.resolve().is_relative_to(project):raise ValueError("Thư mục backup không an toàn")
                root.mkdir(exist_ok=True)
                backup=Path(tempfile.mkdtemp(prefix=target+"-",dir=root))
                for p in existing:os.rename(p,backup/p.name);moved.append(p)
            for name in NAMES:
                p=dest/name
                if p.exists():raise FileExistsError(p)
                os.rename(stage/name,p);installed.append(p)
        except BaseException:
            for p in reversed(installed):shutil.rmtree(p)
            for p in moved:os.rename(backup/p.name,p)
            raise
    return {"installed":[str(p) for p in installed],"backup":str(backup) if backup else None,"target":target,"network":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--project",required=True);p.add_argument("--target",choices=TARGETS,required=True)
    p.add_argument("--source",default=str(Path(__file__).resolve().parent/"skills"));p.add_argument("--replace",action="store_true")
    a=p.parse_args();print(json.dumps(install(a.project,a.target,a.source,a.replace),ensure_ascii=False,indent=2))
