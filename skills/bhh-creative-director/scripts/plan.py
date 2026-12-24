"""Offline budget and scene-manifest preflight; never submits provider jobs."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path
MAX_BYTES=2_000_000
HEX=re.compile(r"[0-9a-f]{64}\Z")
def load(path):
    with path.open('rb') as f: data=f.read(MAX_BYTES+1)
    if len(data)>MAX_BYTES: raise ValueError('manifest too large')
    return json.loads(data.decode('utf-8-sig'))
def money(x): return type(x) is int and x>=0
def safe_artifact(root,relative):
    if not isinstance(relative,str) or not relative or '\\' in relative or ':' in relative:
        raise ValueError('invalid relative artifact')
    p=Path(relative)
    if p.is_absolute() or any(x in ('.','..','') for x in relative.split('/')):raise ValueError('invalid relative artifact')
    cur=root
    for part in p.parts:
        cur=cur/part
        if cur.is_symlink():raise ValueError('symlink artifact')
    resolved=cur.resolve(strict=True)
    if not resolved.is_relative_to(root) or not resolved.is_file():raise ValueError('invalid artifact')
    return resolved
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def preflight(doc,root):
    if not isinstance(doc,dict) or doc.get('schema_version')!='1.0':raise ValueError('invalid manifest version')
    budget=doc.get('budget');currency=doc.get('currency');duration=doc.get('duration_ms');scenes=doc.get('scenes')
    if not money(budget) or not isinstance(currency,str) or not re.fullmatch(r'[A-Z]{3}',currency):raise ValueError('invalid budget/currency')
    if type(duration) is not int or duration<=0 or not isinstance(scenes,list) or not scenes or len(scenes)>1000:raise ValueError('invalid timeline')
    root=Path(root).resolve(strict=True)
    if not root.is_dir():raise ValueError('root is not a directory')
    ids=set();jobs=set();actual=reserved=planned=cursor=0;verified=0;unknown=[]
    for scene in scenes:
        if not isinstance(scene,dict):raise ValueError('invalid scene')
        sid,ms=scene.get('id'),scene.get('duration_ms')
        if not isinstance(sid,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',sid) or sid in ids:raise ValueError('invalid/duplicate scene ID')
        ids.add(sid)
        if type(ms) is not int or ms<=0:raise ValueError('invalid scene duration')
        cursor+=ms
        state,est,spent=scene.get('state'),scene.get('estimate'),scene.get('actual_cost')
        version=scene.get('input_version')
        if not isinstance(version,str) or not version.strip() or len(version)>128:raise ValueError('input_version required')
        if state not in ('planned','submitted','unknown','failed','rendered','verified') or not money(est):raise ValueError('invalid state/estimate')
        job=scene.get('job_id')
        if job is not None:
            if not isinstance(job,str) or not job.strip() or job in jobs:raise ValueError('invalid/duplicate job ID')
            jobs.add(job)
        if state=='planned':
            if spent is not None or job is not None:raise ValueError('planned scene cannot have actual cost/job')
            planned+=est
        elif state in ('submitted','unknown'):
            if not job:raise ValueError('pending scene requires job ID')
            if spent is not None and not money(spent):raise ValueError('invalid actual cost')
            reserved+=max(est,spent or 0)
            unknown.append(sid)
        else:
            if not money(spent):raise ValueError('settled scene requires actual cost')
            actual+=spent
        if state=='verified':
            artifact=scene.get('artifact'); sha=scene.get('sha256')
            if not isinstance(sha,str) or not HEX.fullmatch(sha):raise ValueError('invalid hash')
            if scene.get('artifact_input_version')!=version:raise ValueError('stale input version')
            if digest(safe_artifact(root,artifact))!=sha:raise ValueError('artifact hash mismatch')
            if scene.get('qa_reviewed') is not True:raise ValueError('verified scene needs explicit QA review flag')
            verified+=1
    if cursor!=duration:raise ValueError('timeline duration mismatch')
    committed=actual+reserved+planned
    return {'ok':committed<=budget and not unknown,'currency':currency,'budget':budget,'actual':actual,'reserved':reserved,'planned':planned,'total':committed,'remaining':budget-committed,'pending_reconcile':unknown,'scene_count':len(scenes),'hash_verified_count':verified,'note':'Local metadata and hash preflight only; no provider billing or visual QA verified.'}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('--root',type=Path);a=p.parse_args()
    try:
        r=preflight(load(a.manifest),a.root or a.manifest.parent)
    except (ValueError,OSError,UnicodeError,RecursionError) as e:
        r={'ok':False,'error':str(e)}
    print(json.dumps(r,ensure_ascii=False))
    return 0 if r['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
