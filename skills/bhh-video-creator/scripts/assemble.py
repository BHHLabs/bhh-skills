import argparse,json,subprocess,tempfile
from pathlib import Path
p=argparse.ArgumentParser(); p.add_argument('output'); p.add_argument('clips',nargs='+'); a=p.parse_args()
out=Path(a.output).resolve(); paths=[Path(x).resolve(strict=True) for x in a.clips]
if out.exists() or out.suffix.lower()!='.mp4': raise SystemExit('Choose a new MP4 output path')
if any(any(c in str(x) for c in "\n\r'") for x in paths): raise SystemExit('Unsupported path characters')
def signature(x):
    s=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(x)]))['streams']
    if not any(t['codec_type']=='video' for t in s): raise ValueError('Missing video')
    keys=('codec_type','codec_name','profile','width','height','pix_fmt','r_frame_rate','time_base','sample_rate','channels','channel_layout','sample_aspect_ratio')
    return [tuple(t.get(k) for k in keys) for t in s]
if any(signature(x)!=signature(paths[0]) for x in paths[1:]): raise SystemExit('Normalize clips first: stream mismatch')
with tempfile.TemporaryDirectory() as d:
    manifest=Path(d)/'clips.txt'; manifest.write_text(''.join("file '"+str(x)+"'\n" for x in paths),encoding='utf-8')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-n','-f','concat','-safe','0','-i',str(manifest),'-c','copy','-movflags','+faststart',str(out)],check=True)
print(out)
