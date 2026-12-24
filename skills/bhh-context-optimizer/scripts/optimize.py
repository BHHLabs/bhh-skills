import argparse, hashlib, json, sys
from pathlib import Path

def count(text):
    # UTF-8 bytes are a conservative proxy, not a model tokenizer.
    return len(text.encode('utf-8'))

def optimize(records):
    if not isinstance(records,list): raise ValueError('records must be an array')
    seen=set(); kept=[]; omitted=[]
    for i,r in enumerate(records):
        if not isinstance(r,dict): raise ValueError('record must be an object')
        role=r.get('role','unknown'); content=r.get('content')
        if not isinstance(content,str): raise ValueError('content must be text')
        # Compare entire records, not just content; revision, IDs, scope and metadata matter.
        eligible=role=='tool' and r.get('disposable') is True and r.get('pinned',False) is False
        key=json.dumps(r,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':')) if eligible else None
        if eligible and key in seen:
            omitted.append({'index':i,'sha256':hashlib.sha256(content.encode()).hexdigest()}); continue
        kept.append(r)
        if eligible: seen.add(key)
    return kept,omitted

def main():
    p=argparse.ArgumentParser(); p.add_argument('input',type=Path); a=p.parse_args()
    try:
        records=json.loads(a.input.read_text(encoding='utf-8-sig'))
        kept, omitted=optimize(records)
    except (OSError,ValueError,TypeError,UnicodeError,RecursionError):
        print('Invalid exported JSON records',file=sys.stderr);return 2
    before=sum(count(r['content']) for r in records); after=sum(count(r['content']) for r in kept)
    print(json.dumps({'records':kept,'omitted':omitted,'input_utf8_bytes':before,'output_utf8_bytes':after,'metric':'UTF-8 content bytes, not billed tokens'},ensure_ascii=False))
if __name__=='__main__': raise SystemExit(main())
