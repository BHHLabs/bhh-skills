#!/usr/bin/env python3
"""Offline frame-by-frame animation assembler. Uses actual authored drawings."""
import argparse, hashlib, json, math, os, shutil, subprocess, tempfile, struct, re
from fractions import Fraction
from pathlib import Path
from PIL import Image

FPS_VALUES=(24,25,30,60)
DRAWING_RATES=(4,6,8,10,12,15,20,24,25,30,60)
SIZES={(720,1280),(1080,1920),(1280,720),(1920,1080),(360,640),(640,360)}
MAX_FRAMES=18000

def asset(root,name):
    if not isinstance(name,str) or not name or "\\" in name:
        raise ValueError("Use relative POSIX asset paths")
    p=(root/name).resolve()
    if Path(name).is_absolute() or not p.is_relative_to(root) or not p.is_file():
        raise ValueError("Missing or unsafe asset: "+name)
    return p

def round_fraction(x):
    return (2*x.numerator+x.denominator)//(2*x.denominator)

def load_project(path):
    path=Path(path).resolve();root=path.parent
    d=json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(d,dict):raise ValueError("Project must be object")
    fps=d.get("fps",30);raw_size=d.get("size",[]);shots=d.get("shots")
    if not isinstance(raw_size,list) or len(raw_size)!=2 or any(type(x) is not int for x in raw_size):raise ValueError("Size must be two integers")
    size=tuple(raw_size)
    if type(fps) is not int or fps not in FPS_VALUES or size not in SIZES:
        raise ValueError("Choose 24/25/30/60 fps and supported output size")
    if not isinstance(shots,list) or not 1<=len(shots)<=60:
        raise ValueError("Use 1–60 shots")
    if not isinstance(d.get("require_audio",True),bool):raise ValueError("require_audio must be boolean")
    audio=asset(root,d["audio"]) if d.get("audio") else None
    if d.get("require_audio",True) and audio is None:raise ValueError("Required audio missing; do not claim finished video")
    entries=[];unique=set();seen_shots=set();seconds=Fraction(0);per_shot=[]
    for shot in shots:
        if not isinstance(shot,dict):raise ValueError("Invalid shot")
        sid=shot.get("id");rate=shot.get("drawing_fps",12);frames=shot.get("frames")
        if not isinstance(sid,str) or not sid or sid in seen_shots:raise ValueError("Shot ID missing or duplicate")
        if type(rate) is not int or rate not in DRAWING_RATES or not isinstance(frames,list) or not 1<=len(frames)<=7200:
            raise ValueError("Unsupported drawing rate or invalid frame list")
        seen_shots.add(sid);before=len(entries);start=seconds
        shot_hashes=set()
        for f in frames:
            if not isinstance(f,dict) or set(f)-{"file","exposure"}:raise ValueError("Frame accepts file and exposure")
            hold=f.get("exposure",1)
            if type(hold) is not int or not 1<=hold<=120:raise ValueError("Exposure must be 1–120 ticks")
            p=asset(root,f.get("file"))
            if p.suffix.lower() not in (".png",".jpg",".jpeg",".webp"):raise ValueError("Frame must be image")
            if p.stat().st_size>25_000_000:raise ValueError("Frame file too large")
            with Image.open(p) as im:
                if im.width*im.height>10_000_000 or im.width*size[1]!=im.height*size[0]:raise ValueError("Frame aspect or size invalid")
                if getattr(im,"n_frames",1)!=1:raise ValueError("Frame must be still image, not animated GIF")
                im.load()
                if ("A" in im.getbands() or "transparency" in im.info) and im.convert("RGBA").getchannel("A").getextrema()[0]!=255:raise ValueError("Composite full frame before rendering")
                digest=hashlib.sha256(im.convert("RGB").tobytes()).hexdigest()
            unique.add(digest);shot_hashes.add(digest)
            seconds+=Fraction(hold,rate)
            end=round_fraction(seconds*fps)
            if end>MAX_FRAMES or seconds>300:raise ValueError("Video exceeds 300 seconds or frame limit")
            entries.extend([(p,digest)]*(end-len(entries)))
        if len(entries)==before:raise ValueError("Shot too short for chosen output FPS")
        per_shot.append({"id":sid,"seconds":float(seconds-start),"output_frames":len(entries)-before,"unique_drawings":len(shot_hashes),"drawing_fps":rate})
    if len(unique)<2:raise ValueError("Only one distinct drawing: not an animated sequence")
    # Count actual frame-to-frame drawing changes, not repeated held frames.
    changes=sum(entries[i][1]!=entries[i-1][1] for i in range(1,len(entries)))
    if changes==0:raise ValueError("No visual changes in output timeline")
    duration=len(entries)/fps
    sub=asset(root,d["subtitles"]) if d.get("subtitles") else None
    cue_count=validate_srt(sub,duration) if sub else 0
    return d,entries,audio,{"fps":fps,"width":size[0],"height":size[1],"duration":duration,
                            "output_frames":len(entries),"unique_drawings":len({x[1] for x in entries}),
                            "drawing_changes":changes,"audio_required":d.get("require_audio",True),
                            "audio_present":audio is not None,"subtitle_cues":cue_count,"shots":per_shot}

def validate_srt(path,duration):
    data=path.read_text(encoding="utf-8-sig")
    if len(data)>200_000:raise ValueError("Subtitle too large")
    previous=0.0;count=0
    pattern=r"(\d{2}):(\d{2}):(\d{2}),(\d{3})"
    def timestamp(match):
        h,m,s,ms=map(int,match.groups())
        if m>=60 or s>=60:raise ValueError("Invalid subtitle timestamp")
        return h*3600+m*60+s+ms/1000
    for block in re.split(r"\n\s*\n",data.strip()):
        lines=block.splitlines()
        if len(lines)<3 or not lines[0].strip().isdigit():raise ValueError("Invalid SRT cue")
        stamps=lines[1].split(" --> ")
        if len(stamps)!=2:raise ValueError("Invalid SRT timing")
        matches=[re.fullmatch(pattern,x) for x in stamps]
        if not all(matches):raise ValueError("Invalid SRT timing")
        start,end=map(timestamp,matches)
        if start<previous-1e-6 or not start<end<=duration+.001:raise ValueError("SRT outside timeline or overlapping")
        if not 1<=len(" ".join(lines[2:]).strip())<=150:raise ValueError("SRT cue must be 1–150 characters")
        previous=end;count+=1
    return count

def ffprobe(path):
    raw=subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)],timeout=30)
    return json.loads(raw)

def render(path,out):
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):raise RuntimeError("Install FFmpeg and FFprobe")
    project,entries,audio,report=load_project(path);out=Path(out).resolve()
    root=Path(path).resolve().parent
    subtitles=asset(root,project["subtitles"]) if project.get("subtitles") else None
    if out.suffix.lower()!=".mp4" or out.exists():raise FileExistsError("Use a new .mp4 output")
    if audio:
        info=ffprobe(audio)
        if not any(s.get("codec_type")=="audio" for s in info["streams"]):raise ValueError("Audio stream missing")
        dur=float(info["format"]["duration"])
        if not math.isfinite(dur) or abs(dur-report["duration"])>.25:raise ValueError("Audio duration mismatch >0.25s; align timeline first")
        raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(audio),"-map","0:a:0","-t","301","-ac","1","-ar","8000","-f","s16le","pipe:1"],timeout=60)
        if not raw or len(raw)%2 or max(abs(x[0]) for x in struct.iter_unpack("<h",raw))<100:raise ValueError("Audio is silent or invalid; do not claim voiceover")
    out.parent.mkdir(parents=True,exist_ok=True)
    w,h=report["width"],report["height"];fps=report["fps"]
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        tmp=Path(temp)/"clip.mp4"
        if subtitles:shutil.copyfile(subtitles,Path(temp)/"captions.srt")
        log=Path(temp)/"ffmpeg.log"
        cmd=["ffmpeg","-hide_banner","-loglevel","error","-f","rawvideo","-pixel_format","rgb24","-video_size",f"{w}x{h}","-framerate",str(fps),"-i","pipe:0"]
        if audio:cmd+=["-i",str(audio),"-map","0:v:0","-map","1:a:0","-af","apad","-c:a","aac","-b:a","128k"]
        else:cmd+=["-an"]
        if subtitles:cmd+=["-vf","subtitles=captions.srt:force_style='Fontname=Noto Sans,Fontsize=18,Outline=1.3,Shadow=0,Alignment=2,MarginV=40'"]
        cmd+=["-c:v","libx264","-preset","fast","-crf","19","-pix_fmt","yuv420p","-t",f'{report["duration"]:.9f}',"-movflags","+faststart","-n",str(tmp)]
        with log.open("wb") as stderr:
            proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=stderr,cwd=temp)
            try:
                previous=None;cached=None
                for source,digest in entries:
                    if previous!=digest:
                        with Image.open(source) as im:cached=im.convert("RGB").resize((w,h),Image.Resampling.LANCZOS).tobytes()
                        previous=digest
                    proc.stdin.write(cached)
                proc.stdin.close()
                if proc.wait(timeout=300)!=0:raise RuntimeError(log.read_text(errors="replace"))
            except BaseException:
                proc.kill();proc.wait();raise
        probe=ffprobe(tmp)
        v=next(s for s in probe["streams"] if s["codec_type"]=="video")
        ac=any(s["codec_type"]=="audio" for s in probe["streams"])
        if (int(v["width"]),int(v["height"]),int(v.get("nb_frames","0"))) != (w,h,report["output_frames"]):raise RuntimeError("Rendered frame count or size mismatch")
        if Fraction(v["avg_frame_rate"])!=fps or ac!=bool(audio):raise RuntimeError("Rendered FPS or audio mismatch")
        if abs(float(probe["format"]["duration"])-report["duration"])>.1:raise RuntimeError("Rendered duration mismatch")
        if out.exists():raise FileExistsError(out)
        os.rename(tmp,out)
    return {**report,"video":str(out),"codec":v["codec_name"],"audio_stream":ac,"scope":"actual frame assembly, not animation-quality or AI-generated-art validation"}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("project");p.add_argument("--validate",action="store_true");p.add_argument("--out")
    a=p.parse_args()
    if a.validate:report=load_project(a.project)[3]
    elif a.out:report=render(a.project,a.out)
    else:p.error("Choose --validate or --out")
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
