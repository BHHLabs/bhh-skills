import argparse,json,subprocess
p=argparse.ArgumentParser(); p.add_argument('file'); a=p.parse_args()
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',a.file]))
if not any(s['codec_type']=='video' for s in meta['streams']): raise SystemExit('No video stream')
subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',a.file,'-map','0:v','-map','0:a?','-f','null','-'],check=True)
print(json.dumps({'decoded':True,'metadata':meta},indent=2))
