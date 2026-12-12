import argparse, hashlib, json, re
from pathlib import Path

def count(text):
    # UTF-8 bytes are a conservative proxy, not a model tokenizer.
    return len(text.encode('utf-8'))

def optimize(records):
    seen=set(); kept=[]; omitted=[]
    for i,r in enumerate(records):
        role=r.get('role','unknown'); content=r['content']
        if not isinstance(content,str): raise ValueError('content must be text')
        key=(role,r.get('source'),content)
        # Only explicitly disposable tool output may be deduplicated.
        eligible=role=='tool' and r.get('disposable') is True and not r.get('pinned')
        if eligible and key in seen:
            omitted.append({'index':i,'sha256':hashlib.sha256(content.encode()).hexdigest()}); continue
        kept.append(r)
        if eligible: seen.add(key)
    return kept,omitted

def main():
    p=argparse.ArgumentParser(); p.add_argument('input',type=Path); a=p.parse_args()
    records=json.loads(a.input.read_text(encoding='utf-8'))
    kept, omitted=optimize(records)
    before=sum(count(r['content']) for r in records); after=sum(count(r['content']) for r in kept)
    print(json.dumps({'records':kept,'omitted':omitted,'input_utf8_bytes':before,'output_utf8_bytes':after,'metric':'UTF-8 content bytes, not billed tokens'},ensure_ascii=False))
if __name__=='__main__': main()
