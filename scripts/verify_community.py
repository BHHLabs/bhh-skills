#!/usr/bin/env python3
"""Validate the catalogued Community skills and run bundled local tests."""
import importlib.util,json,os,re,subprocess,sys
from pathlib import Path
from validate_agent_pack import validate_skill
ROOT=Path(__file__).resolve().parents[1]
def run(args):
    try:
        result=subprocess.run([sys.executable,'-B',*args],cwd=ROOT,env={**os.environ,'PYTHONUTF8':'1'},capture_output=True,text=True,timeout=120)
    except subprocess.TimeoutExpired:
        return {'ok':False,'timeout':True,'tests':0,'skipped':0}
    output=result.stdout+'\n'+result.stderr
    match=re.search(r'Ran (\d+) tests? in',output)
    skipped=re.search(r'skipped=(\d+)',output)
    return {'ok':result.returncode==0,'tests':int(match.group(1)) if match else 0,'skipped':int(skipped.group(1)) if skipped else 0,'output':output}
def main():
    if not all(importlib.util.find_spec(x) for x in ('yaml','PIL')):
        print('Install development requirements (PyYAML and Pillow) in your trusted environment first.',file=sys.stderr);return 2
    cat=json.loads((ROOT/'skills-catalog.json').read_text(encoding='utf-8'))
    entries=cat['skills']
    if not entries or len(entries)!=len({x['id'] for x in entries}) or cat['count']!=len(entries):return 2
    checks={x['id']:validate_skill(ROOT/x['entrypoint'].removesuffix('/SKILL.md'),x['id']) for x in entries}
    suites={}
    for x in entries:
        base=ROOT/x['entrypoint'].removesuffix('/SKILL.md')
        for folder in ('scripts', 'tests'):
            p=base/folder
            if p.is_dir() and list(p.glob('test*.py')):
                key=x['id'] if folder=='scripts' else x['id']+'/tests'
                suites[key]=run(['-m','unittest','discover','-s',str(p),'-p','test*.py','-q'])
    suites['repository']=run(['-m','unittest','discover','-s','scripts','-p','test*.py','-q'])
    metadata=run(['scripts/check_plugin_metadata.py'])
    pack=run(['scripts/validate_agent_pack.py'])
    summary={'skills_valid':sum(not errors for errors in checks.values()),'total_skills':len(entries),
             'tests_run':sum(x['tests'] for x in suites.values()),'tests_skipped':sum(x['skipped'] for x in suites.values()),'metadata':metadata['ok'],'agent_pack':pack['ok'],'suites':suites,'structure_errors':{k:v for k,v in checks.items() if v},'scope':'local deterministic scripts and structure, not actual LLM behavior or platform installation'}
    summary['ok']=summary['skills_valid']==len(entries) and metadata['ok'] and pack['ok'] and all(x['ok'] for x in suites.values())
    print(json.dumps(summary,ensure_ascii=False,indent=2));return 0 if summary['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
