"""Probe and decode local video only. No remote media, no generated music."""
import argparse,json,subprocess,sys
from pathlib import Path
def inspect(path):
    p=Path(path)
    if not p.is_file() or p.is_symlink():raise ValueError('local regular video file required')
    p=p.resolve(strict=True)
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
    if not any(s['codec_type']=='video' for s in meta['streams']):raise ValueError('No video stream')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(p),'-map','0:v','-map','0:a?','-f','null','-'],check=True)
    return {'decoded':True,'metadata':meta}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('file');a=p.parse_args()
    try:print(json.dumps(inspect(a.file),indent=2));return 0
    except (OSError,ValueError,subprocess.CalledProcessError):print('Video inspection failed',file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
