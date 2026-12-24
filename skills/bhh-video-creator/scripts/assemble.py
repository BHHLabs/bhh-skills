"""Concatenate normalized local clips and publish only after successful decode."""
import argparse,json,shutil,subprocess,sys,tempfile
from pathlib import Path
def signature(x):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_data_hash','sha256','-of','json',str(x)]))['streams']
    if sum(t['codec_type']=='video' for t in data)!=1 or sum(t['codec_type']=='audio' for t in data)>1 or any(t['codec_type'] not in ('video','audio') for t in data):raise ValueError('Expected one video and optional one audio stream')
    keys=('codec_type','codec_name','profile','codec_tag_string','width','height','pix_fmt','r_frame_rate','time_base','sample_rate','channels','channel_layout','sample_aspect_ratio','extradata_hash')
    return [tuple(t.get(k) for k in keys) for t in data]
def assemble(output,clips):
    out=Path(output)
    if out.exists() or out.is_symlink() or out.suffix.lower()!='.mp4':raise ValueError('Choose a new MP4 output path')
    out=out.resolve()
    paths=[]
    for x in clips:
        p=Path(x)
        if not p.is_file() or p.is_symlink():raise ValueError('Local clip required')
        paths.append(p.resolve(strict=True))
    if not paths or any(any(c in str(x) for c in "\n\r'") for x in paths):raise ValueError('Unsupported path characters')
    sig=signature(paths[0])
    if any(signature(x)!=sig for x in paths[1:]):raise ValueError('Normalize clips first: stream mismatch')
    with tempfile.TemporaryDirectory(dir=out.parent) as d:
        manifest=Path(d)/'clips.txt';tmp=Path(d)/'assembled.mp4'
        manifest.write_text(''.join("file '"+str(x)+"'\n" for x in paths),encoding='utf-8')
        subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-n','-f','concat','-safe','0','-i',str(manifest),'-c','copy','-movflags','+faststart',str(tmp)],check=True)
        subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(tmp),'-map','0:v','-map','0:a?','-f','null','-'],check=True)
        created=False
        try:
            with out.open('xb') as dest:
                created=True
                with tmp.open('rb') as src:shutil.copyfileobj(src,dest)
        except Exception:
            if created:out.unlink(missing_ok=True)
            raise
    return out
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output');p.add_argument('clips',nargs='+');a=p.parse_args()
    try:print(assemble(a.output,a.clips));return 0
    except (OSError,ValueError,subprocess.CalledProcessError):print('Assembly failed; verify local paths, streams and normalization.',file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
