#!/usr/bin/env python3
"""Composite authored 2D body layers and WAV-driven or supplied mouth poses."""
import argparse, bisect, json, math, os, shutil, struct, tempfile, wave
from fractions import Fraction
from pathlib import Path
from PIL import Image
from anime_frames import asset, SIZES, FPS_VALUES, DRAWING_RATES

def num(x, lo, hi, label):
    if type(x) not in (int,float) or not math.isfinite(x) or not lo<=x<=hi:
        raise ValueError("Invalid "+label)
    return float(x)

def pair(x,label):
    if not isinstance(x,list) or len(x)!=2:raise ValueError("Invalid "+label)
    return tuple(num(v,-10000,10000,label) for v in x)

def load_image(root,name,opaque=False):
    p=asset(root,name)
    if p.stat().st_size>25_000_000 or p.suffix.lower() not in (".png",".webp",".jpg",".jpeg"):raise ValueError("Invalid image")
    with Image.open(p) as im:
        if im.width*im.height>10_000_000 or getattr(im,"n_frames",1)!=1:raise ValueError("Invalid image dimensions")
        image=im.convert("RGBA")
        if opaque and image.getchannel("A").getextrema()[0]!=255:raise ValueError("Background must be opaque")
        if image.getchannel("A").getextrema()[1]==0:raise ValueError("Image fully transparent")
    return image

def interpolate(keys,t):
    if not keys:return {"x":0.,"y":0.,"angle":0.,"scale":1.}
    index=bisect.bisect_right([k["t"] for k in keys],t)
    if index==0:return keys[0]
    if index>=len(keys):return keys[-1]
    a,b=keys[index-1],keys[index]
    q=(t-a["t"])/(b["t"]-a["t"])
    if b.get("ease","linear")=="smooth":q=q*q*(3-2*q)
    return {k:a[k]+(b[k]-a[k])*q for k in ("x","y","angle","scale")}

def keyframes(rows,duration):
    if not isinstance(rows,list) or len(rows)>1000:raise ValueError("Invalid keyframes")
    current={"x":0.,"y":0.,"angle":0.,"scale":1.};result=[];last=-1.
    for row in rows:
        if not isinstance(row,dict) or set(row)-{"t","x","y","angle","scale","ease"}:raise ValueError("Invalid keyframe fields")
        t=num(row.get("t"),0,duration,"keyframe time")
        if t<=last:raise ValueError("Keyframes must increase")
        if not result and t>0:result.append({"t":0.,**current,"ease":"linear"})
        for field,lo,hi in [("x",-10000,10000),("y",-10000,10000),("angle",-720,720),("scale",.05,5.)]:
            if field in row:current[field]=num(row[field],lo,hi,field)
        ease=row.get("ease","linear")
        if ease not in ("linear","smooth"):raise ValueError("Invalid easing")
        result.append({"t":t,**current,"ease":ease});last=t
    return result

def matrix(local,parent=None):
    a=local["angle"]*math.pi/180
    s=local["scale"];c=math.cos(a)*s;b=math.sin(a)*s
    M=(c,-b,b,c,local["tx"],local["ty"])
    if parent is None:return M
    A,B,C,D,X,Y=parent;E,F,G,H,U,V=M
    return (A*E+B*G,A*F+B*H,C*E+D*G,C*F+D*H,A*U+B*V+X,C*U+D*V+Y)

def inverse_affine(M,pivot):
    A,B,C,D,X,Y=M;det=A*D-B*C
    if abs(det)<1e-10:raise ValueError("Singular transform")
    e,f,g,h=D/det,-B/det,-C/det,A/det
    px,py=pivot
    return (e,f,px-e*X-f*Y,g,h,py-g*X-h*Y)

def times(rows,duration,states=None):
    if not isinstance(rows,list) or len(rows)>1000:raise ValueError("Invalid timing list")
    result=[];prev=0.
    for row in rows:
        if not isinstance(row,dict):raise ValueError("Invalid cue")
        start=num(row.get("start"),0,duration,"cue start");end=num(row.get("end"),0,duration,"cue end")
        if start<prev or end<=start:raise ValueError("Overlapping or empty cue")
        if states is not None:
            if row.get("state") not in states:raise ValueError("Unknown mouth state")
            result.append((start,end,row["state"]))
        else:result.append((start,end))
        prev=end
    return result

def wave_rms(path,count,rate,duration):
    with wave.open(str(path),"rb") as w:
        sr=w.getframerate();ch=w.getnchannels();n=w.getnframes()
        if w.getsampwidth()!=2 or ch not in (1,2) or not 8000<=sr<=48000 or abs(n/sr-duration)>.25:
            raise ValueError("Use aligned mono/stereo PCM16 WAV 8–48kHz")
        vals=[]
        for i in range(count):
            end=min(n, (i+1)*sr//rate);start=min(n,i*sr//rate)
            w.setpos(start);raw=w.readframes(end-start)
            ss=[x[0]/32768 for x in struct.iter_unpack("<h",raw)]
            vals.append(math.sqrt(sum(x*x for x in ss)/len(ss)) if ss else 0.)
    return vals

def mouth_states(rms,rate,windows):
    peak=max((x for i,x in enumerate(rms) if not windows or any(a<=i/rate<b for a,b in windows)),default=0.)
    silence=max(.008,peak*.16);open_threshold=max(.028,peak*.52)
    result=[]
    for i,r in enumerate(rms):
        active=not windows or any(a<=i/rate<b for a,b in windows)
        result.append("closed" if not active or r<silence else "open" if r>=open_threshold else "mid")
    return result

def prepare(path):
    path=Path(path).resolve();root=path.parent
    d=json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(d,dict):raise ValueError("Invalid rig root")
    size=d.get("size");fps=d.get("fps",30);rate=d.get("drawing_fps",12)
    if not isinstance(size,list) or len(size)!=2 or any(type(x)is not int for x in size) or tuple(size) not in SIZES or type(fps)is not int or fps not in FPS_VALUES or type(rate)is not int or rate not in DRAWING_RATES:raise ValueError("Invalid output format")
    duration=num(d.get("seconds"),.25,60,"seconds")
    ticks=Fraction(str(d["seconds"]))*rate
    if ticks.denominator!=1:raise ValueError("Duration must align with drawing FPS")
    count=int(ticks);size=tuple(size)
    bg=load_image(root,d.get("background"),True)
    if bg.width*size[1]!=bg.height*size[0]:raise ValueError("Background aspect mismatch")
    bg=bg.resize(size,Image.Resampling.LANCZOS)
    audio=asset(root,d["audio"]) if d.get("audio") else None
    subs=asset(root,d["subtitles"]) if d.get("subtitles") else None
    require=d.get("require_audio",True)
    if type(require)is not bool or require and not audio:raise ValueError("Required audio missing")
    if audio and audio.suffix.lower()!=".wav":raise ValueError("Rig expects WAV")
    parts=d.get("parts")
    if not isinstance(parts,list) or not 1<=len(parts)<=40:raise ValueError("Use 1–40 parts")
    objects={};rms=None
    for row in parts:
        if not isinstance(row,dict):raise ValueError("Invalid part")
        id=row.get("id");parent=row.get("parent")
        if not isinstance(id,str) or not id or len(id)>80 or id in objects or (parent is not None and not isinstance(parent,str)):raise ValueError("Invalid part/parent ID")
        anchor=pair(row.get("anchor"),"anchor");pivot=pair(row.get("pivot"),"pivot")
        z=row.get("z",0)
        if type(z)is not int or not -1000<=z<=1000:raise ValueError("Invalid z-order")
        obj={"parent":parent,"anchor":anchor,"pivot":pivot,"z":z,"keys":keyframes(row.get("keyframes",[]),duration)}
        if "mouth" in row:
            mouth=row["mouth"]
            if not isinstance(mouth,dict) or not isinstance(mouth.get("states"),dict):raise ValueError("Invalid mouth mapping")
            states=mouth["states"]
            if "closed" not in states or not 2<=len(states)<=16:raise ValueError("Mouth needs closed plus other pose")
            imgs={k:load_image(root,v) for k,v in states.items()}
            if len({im.size for im in imgs.values()})!=1:raise ValueError("Mouth canvases must match")
            mode=mouth.get("mode","audio")
            if mode=="audio":
                if not audio or not {"closed","mid","open"}<=set(imgs):raise ValueError("WAV and closed/mid/open mouth poses required")
                windows=times(mouth.get("speaker_windows",[]),duration)
                if rms is None:rms=wave_rms(audio,count,rate,duration)
                selected=mouth_states(rms,rate,windows)
                obj["audio_mouth"]=True;obj["windows"]=windows
            elif mode=="cues":
                cues=times(mouth.get("cues",[]),duration,imgs)
                selected=[next((state for a,b,state in cues if a<=i/rate<b),"closed") for i in range(count)]
            else:raise ValueError("Unknown mouth mode")
            obj["images"]=imgs;obj["states"]=selected
            image=next(iter(imgs.values()))
        else:
            image=load_image(root,row.get("image"));obj["image"]=image
        if not 0<=pivot[0]<=image.width or not 0<=pivot[1]<=image.height:raise ValueError("Pivot outside sprite")
        objects[id]=obj
    mouths=[o for o in objects.values() if o.get("audio_mouth")]
    if len(mouths)>1 and any(not o["windows"] for o in mouths):raise ValueError("Multiple mouths need explicit speaker_windows per actor")
    # Detect missing parents and cyclic hierarchies before creating any files.
    order=[];visiting=set()
    def visit(id):
        if id in visiting:raise ValueError("Cyclic rig")
        if id in order:return
        if id not in objects:raise ValueError("Unknown parent")
        visiting.add(id)
        p=objects[id]["parent"]
        if p is not None:visit(p)
        visiting.remove(id);order.append(id)
    for id in objects:visit(id)
    return {"doc":d,"root":root,"background":bg,"size":size,"fps":fps,"rate":rate,"count":count,"duration":duration,"audio":audio,"subtitles":subs,"require_audio":require,"objects":objects,"order":order}

def frame(rig,i):
    t=i/rig["rate"];world={}
    for id in rig["order"]:
        o=rig["objects"][id];local=interpolate(o["keys"],t)
        world[id]=matrix({**local,"tx":o["anchor"][0]+local["x"],"ty":o["anchor"][1]+local["y"]},world.get(o["parent"]))
    canvas=rig["background"].copy()
    for id,o in sorted(rig["objects"].items(),key=lambda x:x[1]["z"]):
        im=o["images"][o["states"][i]] if "states" in o else o["image"]
        overlay=im.transform(rig["size"],Image.Transform.AFFINE,inverse_affine(world[id],o["pivot"]),resample=Image.Resampling.BICUBIC)
        canvas.alpha_composite(overlay)
    return canvas.convert("RGB")

def describe(rig):
    return {"drawing_frames":rig["count"],"drawing_fps":rig["rate"],"output_fps":rig["fps"],"seconds":rig["duration"],
            "parts":len(rig["objects"]),"mouth_changes":{id:sum(a!=b for a,b in zip(o["states"],o["states"][1:])) for id,o in rig["objects"].items() if "states" in o},
            "scope":"Rigid 2D sprite rig, supplied poses or WAV amplitude; not automatic phoneme lip-sync or 3D."}

def build(path,out):
    rig=prepare(path);out=Path(out).resolve()
    if out.exists():raise FileExistsError(out)
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        stage=Path(td)/"project";stage.mkdir();frames=stage/"frames";frames.mkdir()
        entries=[]
        for i in range(rig["count"]):
            f=f"{i:05d}.png";frame(rig,i).save(frames/f);entries.append({"file":"frames/"+f,"exposure":1})
        project={"fps":rig["fps"],"size":list(rig["size"]),"require_audio":rig["require_audio"],"shots":[{"id":"rig","drawing_fps":rig["rate"],"frames":entries}]}
        if rig["audio"]:
            shutil.copyfile(rig["audio"],stage/"voice.wav");project["audio"]="voice.wav"
        if rig["subtitles"]:
            shutil.copyfile(rig["subtitles"],stage/"subtitles.srt");project["subtitles"]="subtitles.srt"
        (stage/"project.json").write_text(json.dumps(project,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        if out.exists():raise FileExistsError(out)
        os.rename(stage,out)
    return {**describe(rig),"project":str(out/"project.json")}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("rig");p.add_argument("--validate",action="store_true");p.add_argument("--out")
    a=p.parse_args()
    if a.validate:r=describe(prepare(a.rig))
    elif a.out:r=build(a.rig,a.out)
    else:p.error("Choose --validate or --out")
    print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
