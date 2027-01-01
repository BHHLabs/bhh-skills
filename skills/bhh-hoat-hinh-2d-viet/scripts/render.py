#!/usr/bin/env python3
"""Original BHH 2D renderer: deterministic vector-like Pillow scenes + FFmpeg."""
import argparse, json, math, os, shutil, subprocess, tempfile, struct, hashlib
from fractions import Fraction
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
SCENES={"cho-noi","hem-sai-gon","san-que","tiem-tap-hoa","nha-tro"}
ACTIONS={"idle","walk","wave","talk","surprise"}
EXPRESSIONS={"vui","buon","ngac-nhien","thuong"}
W,H=360,640
OUTPUT_FPS=(24,25,30,60,120)
class Project(dict):
    """JSON mapping with trusted local source directory and decoded images as attributes."""

def safe_asset(project,path):
    root=getattr(project,"asset_root",None)
    if root is None:raise ValueError("Cần đọc project từ JSON để xác định thư mục ảnh")
    p=(root/path).resolve()
    if not p.is_relative_to(root) or not p.is_file():raise ValueError("Ảnh ngoài thư mục dự án hoặc không tồn tại: "+path)
    return p

def validate_asset_path(path):
    if not isinstance(path,str) or not path or len(path)>240 or ":" in path or chr(92) in path:
        raise ValueError("Đường dẫn ảnh phải tương đối POSIX")
    p=Path(path)
    if p.is_absolute() or any(x in ("","..",".") for x in path.split("/")) or p.suffix.lower() not in (".png",".jpg",".jpeg",".webp"):
        raise ValueError("Đường dẫn ảnh không hợp lệ")

def open_assets(project):
    images={};total_pixels=0;total_bytes=0
    alpha_needed={a[k] for a in project.get("actors",{}).values() for k in ("sprite","talk_sprite") if k in a}
    alpha_needed.update(fid for a in project.get("actors",{}).values() for fid in a.get("mouth_poses",{}).values())
    alpha_needed.update(fid for a in project.get("actors",{}).values() for an in a.get("animations",{}).values() for fid in an["frames"])
    alpha_needed.update(l["asset"] for s in project["scenes"] for l in s.get("layers",[]) if l.get("role","behind")!="background")
    for key,path in project.get("assets",{}).items():
        p=safe_asset(project,path)
        n=p.stat().st_size;total_bytes+=n
        if n>20*1024*1024 or total_bytes>80*1024*1024:raise ValueError("Ảnh vượt dung lượng giới hạn: "+key)
        with Image.open(p) as im:
            n=im.width*im.height;total_pixels+=n
            if n>16_000_000 or total_pixels>40_000_000 or getattr(im,"n_frames",1)!=1:raise ValueError("Ảnh quá lớn hoặc nhiều khung: "+key)
            im.load();img=im.convert("RGBA")
        if key in alpha_needed and (img.getchannel("A").getextrema()[0]==255 or img.getchannel("A").getextrema()[1]==0):
            raise ValueError("Sprite/đạo cụ cần alpha thật: "+key)
        images[key]=img
    project.asset_images=images

def copy_project_assets(project,destination):
    for path in set(project.get("assets",{}).values()):
        src=safe_asset(project,path)
        dst=Path(destination)/path
        dst.parent.mkdir(parents=True,exist_ok=True)
        if dst.exists():raise ValueError("Ảnh trùng đường dẫn đầu ra: "+path)
        shutil.copyfile(src,dst)

def validate(project):
    if not isinstance(project,dict) or not isinstance(project.get("scenes"),list) or not project["scenes"]:
        raise ValueError("Cần danh sách scenes không rỗng")
    if len(project["scenes"])>60: raise ValueError("Tối đa 60 cảnh")
    if type(project.get("require_audio",False))is not bool:raise ValueError("require_audio phải là boolean")
    if type(project.get("require_motion",False))is not bool:raise ValueError("require_motion phải là boolean")
    if not isinstance(project.get("title",""),str): raise ValueError("title phải là chuỗi")
    if project.get("subtitle_style","minimal") not in ("minimal","outline","soft"):raise ValueError("subtitle_style chỉ nhận minimal, outline hoặc soft")
    title_seconds=project.get("title_seconds",2.5)
    if isinstance(title_seconds,bool) or not isinstance(title_seconds,(int,float)) or not math.isfinite(title_seconds) or not (title_seconds==0 or 2<=title_seconds<=3):raise ValueError("title_seconds phải là 0 (ẩn) hoặc 2–3 giây")
    if project.get("visual_mode","2d") not in ("2d","2.5d"):raise ValueError("visual_mode chỉ nhận 2d hoặc 2.5d")
    assets=project.get("assets",{})
    if not isinstance(assets,dict) or len(assets)>48:raise ValueError("Tối đa 48 ảnh/dự án")
    for k,path in assets.items():
        if not isinstance(k,str) or not k or len(k)>80:raise ValueError("ID ảnh không hợp lệ")
        validate_asset_path(path)
    actors=project.get("actors",{})
    if not isinstance(actors,dict): raise ValueError("actors phải là đối tượng")
    for k,v in actors.items():
        if not isinstance(k,str) or not isinstance(v,dict): raise ValueError("Nhân vật không hợp lệ")
        for key in ("sprite","talk_sprite"):
            if key in v and (not isinstance(v[key],str) or v[key] not in assets):raise ValueError("Sprite chưa khai báo")
        if "talk_sprite" in v and "sprite" not in v:raise ValueError("talk_sprite cần sprite chính")
        if "mouth_poses" in v:
            mp=v["mouth_poses"]
            if "sprite" not in v or not isinstance(mp,dict) or set(mp)!={"closed","mid","open"} or any(not isinstance(x,str) or x not in assets for x in mp.values()):raise ValueError("mouth_poses cần ba sprite closed/mid/open đã khai báo")
        animations=v.get("animations",{})
        if not isinstance(animations,dict) or len(animations)>24:raise ValueError("Tối đa 24 animation/nhân vật")
        if animations and "sprite" not in v:raise ValueError("animations cần sprite nghỉ chính")
        for action,seq in animations.items():
            if not isinstance(action,str) or not action or len(action)>40 or not isinstance(seq,dict):raise ValueError("Animation không hợp lệ")
            frames=seq.get("frames")
            if not isinstance(frames,list) or not 1<=len(frames)<=48 or any(not isinstance(x,str) or x not in assets for x in frames):raise ValueError("Animation cần 1–48 frame ảnh đã khai báo")
            afps=seq.get("fps",8)
            if isinstance(afps,bool) or not isinstance(afps,(int,float)) or not math.isfinite(afps) or not 1<=afps<=24:raise ValueError("FPS animation không hợp lệ")
            if not isinstance(seq.get("loop",True),bool):raise ValueError("loop phải là boolean")
        sh=v.get("sprite_height",180)
        if isinstance(sh,bool) or not isinstance(sh,(int,float)) or not math.isfinite(sh) or not 60<=sh<=350:raise ValueError("sprite_height ngoài phạm vi")
        for field in ("shirt","hair","skin"):
            if field in v:
                from PIL import ImageColor
                if not isinstance(v[field],str): raise ValueError("Màu phải là chuỗi")
                ImageColor.getrgb(v[field])
    for scene_index,s in enumerate(project["scenes"]):
        if not isinstance(s,dict): raise ValueError("Cảnh phải là đối tượng")
        duration=s.get("seconds")
        if isinstance(duration,bool) or not isinstance(duration,(int,float)) or not math.isfinite(duration) or not .5<=duration<=60:
            raise ValueError("seconds phải từ 0.5 đến 60")
        hold=s.get("intentional_hold",False)
        if type(hold)is not bool or (hold and duration>1.5):raise ValueError("intentional_hold chỉ dành cho cảnh giữ hình tối đa 1.5 giây")
        tr=s.get("transition",{"type":"cut"})
        if not isinstance(tr,dict) or set(tr)-{"type","seconds"} or tr.get("type","cut") not in ("cut","dissolve"):raise ValueError("transition chỉ nhận cut/dissolve")
        if tr.get("type","cut")=="dissolve":
            interval=tr.get("seconds",.25)
            if scene_index==0 or isinstance(interval,bool) or not isinstance(interval,(int,float)) or not math.isfinite(interval) or not .1<=interval<=min(.5,duration/2):raise ValueError("Dissolve từ 0.1–0.5 giây, không đặt cảnh đầu, tối đa nửa cảnh")
        elif "seconds" in tr:raise ValueError("cut không cần seconds")
        if s.get("setting") not in SCENES and not (s.get("setting")=="custom" and "background_asset" in s): raise ValueError("Bối cảnh không hỗ trợ")
        if "background_asset" in s and (not isinstance(s["background_asset"],str) or s["background_asset"] not in assets):raise ValueError("Ảnh nền chưa khai báo")
        layers=s.get("layers",[])
        if not isinstance(layers,list) or len(layers)>20:raise ValueError("Tối đa 20 lớp ảnh/cảnh")
        for l in layers:
            if not isinstance(l,dict) or not isinstance(l.get("asset"),str) or l["asset"] not in assets or l.get("role","behind") not in ("behind","front","background"):raise ValueError("Lớp ảnh không hợp lệ")
            for k,lo,hi,default in (("x",-180,540,180),("y",-320,960,440),("target_x",-180,540,l.get("x",180)),("height",1,640,100),("depth",-1,1,0),("opacity",0,1,1)):
                v=l.get(k,default)
                if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not lo<=v<=hi:raise ValueError("Thông số lớp ảnh ngoài phạm vi: "+k)
            visible_start=l.get("visible_start",0);visible_end=l.get("visible_end",duration)
            if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in (visible_start,visible_end)) or not 0<=visible_start<visible_end<=duration:raise ValueError("Mốc hiển thị đạo cụ không hợp lệ")
            track=l.get("attachment_track",[])
            if not isinstance(track,list) or len(track)>24:raise ValueError("attachment_track không hợp lệ")
            last=0
            for event in track:
                if not isinstance(event,dict) or set(event)-{"start","end","actor","offset_x","offset_y"} or not isinstance(event.get("actor"),str):raise ValueError("Mốc gắn đạo cụ không hợp lệ")
                a,b=event.get("start"),event.get("end")
                if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in (a,b)) or not last<=a<b<=duration:raise ValueError("Mốc gắn đạo cụ chồng lấn hoặc ngoài cảnh")
                for k in ("offset_x","offset_y"):
                    v=event.get(k,0)
                    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not -360<=v<=360:raise ValueError("Offset đạo cụ không hợp lệ")
                last=b
        if s.get("visual_mode",project.get("visual_mode","2d")) not in ("2d","2.5d"):raise ValueError("visual_mode của cảnh không hợp lệ")
        camera=s.get("camera",{})
        if not isinstance(camera,dict) or set(camera)-{"pan_start","pan_end","zoom_start","zoom_end","foreground"}:raise ValueError("Camera 2.5D không hợp lệ")
        for k,lo,hi in (("pan_start",-35,35),("pan_end",-35,35),("zoom_start",1,1.25),("zoom_end",1,1.25)):
            v=camera.get(k,1 if k.startswith("zoom") else 0)
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not lo<=v<=hi:raise ValueError("Thông số camera ngoài phạm vi: "+k)
        if "foreground" in camera and not isinstance(camera["foreground"],bool):raise ValueError("foreground phải là boolean")
        if not isinstance(s.get("caption",""),str): raise ValueError("caption phải là chuỗi")
        if len(s.get("caption",""))>150: raise ValueError("Giới hạn 150 ký tự phụ đề mỗi cảnh")
        if not isinstance(s.get("cast",[]),list) or len(s.get("cast",[]))>3: raise ValueError("Tối đa 3 nhân vật/cảnh")
        for a in s.get("cast",[]):
            if not isinstance(a,dict) or a.get("id") not in actors: raise ValueError("Nhân vật chưa khai báo")
            style=actors[a["id"]];allowed=ACTIONS|set(style.get("animations",{}))
            if a.get("action","idle") not in allowed: raise ValueError("Hành động không hỗ trợ")
            track=a.get("action_track",[])
            if not isinstance(track,list) or len(track)>48:raise ValueError("action_track không hợp lệ")
            if track and not style.get("sprite"):raise ValueError("action_track yêu cầu sprite")
            last_action_end=0
            for event in track:
                if not isinstance(event,dict) or event.get("action") not in allowed:raise ValueError("Hành động theo timeline không hợp lệ")
                start,end=event.get("start"),event.get("end")
                if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in (start,end)) or not last_action_end<=start<end<=duration:raise ValueError("Mốc hành động chồng lấn hoặc ngoài cảnh")
                last_action_end=end
            keys=a.get("keyframes",[])
            if not isinstance(keys,list) or len(keys)>48:raise ValueError("keyframes không hợp lệ")
            if keys and not style.get("sprite"):raise ValueError("keyframes yêu cầu sprite")
            last_time=-1
            for key in keys:
                if not isinstance(key,dict) or set(key)-{"t","x","y","scale","opacity"} or not {"t","x","y"}<=set(key):raise ValueError("Keyframe cần t,x,y")
                for k,lo,hi,default in (("t",0,duration,0),("x",25,335,180),("y",100,620,440),("scale",.25,2,1),("opacity",0,1,1)):
                    v=key.get(k,default)
                    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not lo<=v<=hi:raise ValueError("Keyframe ngoài giới hạn: "+k)
                if key["t"]<=last_time:raise ValueError("Thời gian keyframe phải tăng")
                last_time=key["t"]
            if keys and keys[0]["t"]!=0:raise ValueError("Keyframe đầu tiên phải ở t=0")
            if a.get("expression","thuong") not in EXPRESSIONS: raise ValueError("Biểu cảm không hỗ trợ")
            for field,default,lo,hi in (("x",180,25,335),("target_x",180,25,335),("scale",1,.5,1.5),("depth",0,-1,1)):
                v=a.get(field,default)
                if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not lo<=v<=hi: raise ValueError("Tọa độ hoặc kích thước ngoài giới hạn: "+field)
        cues=s.get("cues",[])
        if not isinstance(cues,list): raise ValueError("cues phải là danh sách")
        last=0
        for c in cues:
            if not isinstance(c,dict) or not isinstance(c.get("text"),str) or len(c["text"])>150: raise ValueError("Cue không hợp lệ")
            start,end=c.get("start"),c.get("end")
            if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in (start,end)) or not last<=start<end<=duration: raise ValueError("Cue chồng lấn hoặc sai mốc")
            last=end
        speech=s.get("speech",[])
        if not isinstance(speech,list):raise ValueError("speech phải là danh sách")
        last=0;cast_ids={a["id"] for a in s.get("cast",[])}
        for l in layers:
            if any(event["actor"] not in cast_ids for event in l.get("attachment_track",[])):raise ValueError("Đạo cụ gắn vào nhân vật không có trong cảnh")
        for item in speech:
            if not isinstance(item,dict) or item.get("id") not in cast_ids:raise ValueError("Nhân vật nói phải có trong cảnh")
            start,end=item.get("start"),item.get("end")
            if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in (start,end)) or not last<=start<end<=duration:raise ValueError("Mốc nói không hợp lệ hoặc chồng lấn")
            last=end
        mt=s.get("mouth_track",[])
        if not isinstance(mt,list) or len(mt)>2000:raise ValueError("mouth_track quá dài hoặc không hợp lệ")
        last=0
        for item in mt:
            if not isinstance(item,dict) or item.get("id") not in cast_ids or item.get("state") not in ("closed","mid","open"):raise ValueError("Mốc khẩu hình không hợp lệ")
            start,end=item.get("start"),item.get("end")
            if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in (start,end)) or not last<=start<end<=duration:raise ValueError("Mốc khẩu hình chồng lấn hoặc ngoài cảnh")
            last=end
    if sum(s["seconds"] for s in project["scenes"])>300: raise ValueError("Tối đa 300 giây mỗi clip")
    return project
def box(d,b,fill,outline=None,width=1): d.rounded_rectangle(b,radius=4,fill=fill,outline=outline,width=width)
def font(path,size): return ImageFont.truetype(path,size)
def label(d,xy,txt,f,fill="#213a37",anchor="mm"): d.text(xy,txt,font=f,fill=fill,anchor=anchor)
def palm(d,x,y):
    d.line((x,y,x+5,y-100),fill="#866747",width=7)
    for dx,dy in [(-47,-113),(-31,-139),(7,-145),(45,-121),(38,-95),(-40,-95)]:
        d.line((x+5,y-100,x+dx,y+dy),fill="#327458",width=8)
        d.ellipse((x+dx-11,y+dy-8,x+dx+11,y+dy+8),fill="#5f9c62")
def house(d,x,y,w,h,wall,roof):
    d.rectangle((x,y,x+w,y+h),fill=wall)
    d.polygon([(x-10,y),(x+w/2,y-36),(x+w+10,y)],fill=roof)
    d.rectangle((x+w*.38,y+h*.46,x+w*.64,y+h),fill="#536b68")
    d.rectangle((x+8,y+15,x+29,y+38),fill="#cae3df",outline="#6b796e",width=2)
def background(scene,t,f):
    im=Image.new("RGB",(W,H),"#d4e8e5");d=ImageDraw.Draw(im)
    for i in range(210):
        k=i/210; d.line((0,i,W,i),fill=(int(218-24*k),int(238-8*k),int(229-5*k)))
    d.ellipse((260,33,310,83),fill="#f5c477")
    setting=scene["setting"]
    if setting=="cho-noi":
        d.rectangle((0,210,W,H),fill="#7bb8ac")
        for i in range(17):
            x=(i*73+int(t*22))%390-30;y=217+i*20
            d.arc((x,y,x+75,y+12),0,180,fill="#c6e2cf",width=2)
        for x,wall in [(15,"#dfc4a1"),(100,"#b8ceb8"),(235,"#e8c6a9")]:
            house(d,x,144,80,56,wall,"#8a6857")
        for x,y,c in [(30,276,"#9c5e43"),(250,308,"#bc8254")]:
            drift=math.sin(t*1.4+x)*3
            d.polygon([(x-45,y+drift),(x+73,y+drift),(x+47,y+22+drift),(x-23,y+22+drift)],fill=c,outline="#5e4d43")
            d.line((x+10,y-53,x+10,y),fill="#694e3d",width=3)
            for a in range(4): d.ellipse((x-25+a*18,y-9,x-9+a*18,y+4),fill=["#e79a47","#8fbd60","#f0bd57","#b5c969"][a])
        d.polygon([(0,424),(W,424),(W,H),(0,H)],fill="#c79867")
        for y in range(432,H,23):d.line((0,y,W,y),fill="#af8058",width=2)
    elif setting=="san-que":
        d.rectangle((0,210,W,H),fill="#b4bf7a")
        for x in (20,110,290): palm(d,x,230)
        house(d,87,183,180,160,"#f0dfa9","#b86b51")
        d.polygon([(0,418),(360,418),(360,640),(0,640)],fill="#d3ad7c")
        for x in range(-80,450,44):d.line((x,418,x+30,640),fill="#c89a6d")
    elif setting=="hem-sai-gon":
        for i,(x,c) in enumerate([(0,"#e0b69a"),(68,"#b4cdc3"),(132,"#e4d1a5"),(235,"#c8b4b1"),(292,"#e8cba5")]):
            d.rectangle((x,130-i%2*25,x+74,380),fill=c)
            for yy in (160,220,280):box(d,(x+16,yy,x+54,yy+38),"#6d8b86","#4d6763")
        d.polygon([(137,304),(211,304),(360,640),(0,640)],fill="#b7b9b0")
        d.line((145,315,19,640),fill="#e6d8b6",width=3);d.line((205,315,341,640),fill="#e6d8b6",width=3)
        for y in (118,132):d.arc((-25,y-25,386,y+28),0,180,fill="#586d66",width=2)
        box(d,(13,198,124,228),"#d6a55f");label(d,(68,213),"HẺM NHỎ",f(12))
    elif setting=="tiem-tap-hoa":
        d.rectangle((0,116,W,H),fill="#e3cdb0")
        for x in (17,122,227):
            d.rectangle((x,165,x+98,335),fill="#9c765b")
            for y in (179,230,281):
                d.rectangle((x+3,y,x+95,y+7),fill="#e8cfaa")
                for i in range(6):
                    d.rounded_rectangle((x+7+i*14,y-21,x+18+i*14,y-2),radius=2,fill=["#b2705e","#5b998b","#d4ae57"][i%3])
        box(d,(49,122,310,155),"#f6e3b5");label(d,(180,139),"TIỆM TẠP HÓA",f(17))
        d.rectangle((0,374,W,H),fill="#c5a78d")
    else:
        d.rectangle((0,125,W,H),fill="#dedace")
        for x in (15,132,249):
            d.rectangle((x,166,x+86,363),fill="#9fada1")
            d.rectangle((x+8,177,x+78,363),fill="#66837c")
            label(d,(x+43,153),str((x//116)+1).zfill(2),f(15))
        d.rectangle((0,388,W,H),fill="#beafa0");d.line((0,402,W,402),fill="#ece1c9",width=4)
    return im
def draw_actor(im,a,style,t,dur,speaking=None,ground=440,mouth_state=None):
    d=ImageDraw.Draw(im);action=a.get("action","idle");expr=a.get("expression","thuong")
    x=a.get("x",180);target=a.get("target_x",x)
    if action=="walk": x+=(target-x)*min(1,t/dur)
    scale=a.get("scale",1);bob=math.sin(t*10)*(2 if action=="walk" else 1)
    y=ground+bob
    def xy(px,py):return (x+px*scale,y+py*scale)
    def rect(b,fill):d.rounded_rectangle((*xy(b[0],b[1]),*xy(b[2],b[3])),radius=max(2,int(6*scale)),fill=fill)
    def oval(b,fill):d.ellipse((*xy(b[0],b[1]),*xy(b[2],b[3])),fill=fill)
    def line(points,color,w):d.line([xy(*p) for p in points],fill=color,width=max(1,int(w*scale)),joint="curve")
    skin=style.get("skin","#e5b68b");hair=style.get("hair","#443a35");shirt=style.get("shirt","#d27d60")
    oval((-30,-4,30,8),"#7b8073")
    step=math.sin(t*13)*8 if action=="walk" else 0
    line([(-12,-48),(-15+step,-3)],"#4c605b",11);line([(12,-48),(15-step,-3)],"#4c605b",11)
    oval((-25+step,-7,-7+step,1),"#53453d");oval((6-step,-7,25-step,1),"#53453d")
    rect((-29,-106,29,-42),shirt)
    line([(-25,-98),(-36,-69),(-31,-55)],shirt,13);oval((-38,-61,-24,-47),skin)
    ry=-136+math.sin(t*9)*10 if action=="wave" else -63
    line([(25,-98),(38,-88),(41,ry)],shirt,12);oval((34,ry-7,48,ry+7),skin)
    oval((-34,-162,34,-96),hair);oval((-30,-150,30,-98),skin);oval((-35,-132,-26,-119),skin);oval((26,-132,35,-119),skin)
    d.polygon([xy(-31,-145),xy(-15,-159),xy(29,-148),xy(23,-140),xy(-5,-148),xy(-26,-136)],fill=hair)
    for ex in (-12,12):
        if (int(t*10)%49)==0: line([(ex-3,-126),(ex+3,-126)],"#443a35",2)
        else: oval((ex-3,-130,ex+3,-122),"#3f3b36")
    oval((-3,-121,3,-116),"#bd8868")
    if mouth_state in ("mid","open") or (mouth_state is None and ((speaking if speaking is not None else action=="talk") or expr=="ngac-nhien")):
        opening=5 if mouth_state=="mid" else 12 if mouth_state=="open" else 7+abs(math.sin(t*19))*5 if (speaking if speaking is not None else action=="talk") else 10
        oval((-6,-112,6,-112+opening),"#8a4d47")
    elif expr=="vui":d.arc((*xy(-10,-120),*xy(10,-103)),0,180,fill="#8b5448",width=max(1,int(2*scale)))
    elif expr=="buon":d.arc((*xy(-9,-111),*xy(9,-96)),180,360,fill="#8b5448",width=max(1,int(2*scale)))
    else: line([(-5,-110),(5,-110)],"#8a4d47",2)
def wrap(d,txt,f,maxw):
    lines=[];row=""
    for word in txt.split():
        if d.textlength(word,font=f)>maxw: raise ValueError("Một từ phụ đề dài quá vùng an toàn")
        attempt=(row+" "+word).strip()
        if row and d.textlength(attempt,font=f)>maxw:lines.append(row);row=word
        else:row=attempt
    if row:lines.append(row)
    return lines
def camera_state(s,t):
    c=s.get("camera",{})
    q=max(0,min(1,t/s["seconds"]))
    q=q*q*(3-2*q)
    pan=c.get("pan_start",-10)+(c.get("pan_end",10)-c.get("pan_start",-10))*q
    zoom=c.get("zoom_start",1.04)+(c.get("zoom_end",1.12)-c.get("zoom_start",1.04))*q
    return pan,zoom

def depth_background(im,pan,zoom):
    # Camera sees a cropped oversized background; distant layer moves less.
    overscan=1.20*zoom
    bw,bh=round(W*overscan),round(H*overscan)
    large=im.resize((bw,bh),Image.Resampling.BICUBIC)
    x=max(0,min(bw-W,round((bw-W)/2+pan*.25)))
    y=(bh-H)//2
    return large.crop((x,y,x+W,y+H))

def foreground(im,pan):
    # Near silhouettes shift further than the distant landscape.
    overlay=Image.new("RGBA",(W,H),(0,0,0,0));d=ImageDraw.Draw(overlay)
    for side in (-1,1):
        x=(8 if side<0 else W-8)-pan*1.2
        for j in range(4):
            px=x+side*j*7
            d.ellipse((px-18,405+j*9,px+18,463+j*12),fill=(29,69,59,110))
    im.paste(overlay,(0,0),overlay)

def asset_scene(project,s):
    return bool(s.get("background_asset") or s.get("layers") or any(project["actors"][a["id"]].get("sprite") for a in s.get("cast",[])))

def action_at(actor,t):
    for event in actor.get("action_track",[]):
        if event["start"]<=t<event["end"]:return event["action"],t-event["start"]
    return actor.get("action","idle"),t

def sprite_at(style,action,local_t,speaking=False,mouth_state=None):
    # A walking pose cycle takes priority; talk frames can be authored as a separate action.
    if mouth_state is not None and action in ("idle","talk"):
        if style.get("mouth_poses"):return style["mouth_poses"][mouth_state]
        if mouth_state=="closed":return style["sprite"]
        if style.get("talk_sprite"):return style["talk_sprite"]
    if action=="talk" and not speaking:action="idle"
    seq=style.get("animations",{}).get(action)
    if not seq and speaking and action in ("idle","talk"):
        seq=style.get("animations",{}).get("talk")
    if seq:
        frames=seq["frames"];i=max(0,int(local_t*seq.get("fps",8)))
        idx=i%len(frames) if seq.get("loop",True) else min(i,len(frames)-1)
        return frames[idx]
    return style.get("talk_sprite",style["sprite"]) if speaking and action in ("idle","talk") and int(local_t*9)%2==0 else style["sprite"]

def mouth_at(scene,actor_id,t):
    if "mouth_track" not in scene:return None
    return next((m["state"] for m in scene["mouth_track"] if m["id"]==actor_id and m["start"]<=t<m["end"]),"closed")

def motion_at(actor,t,action,duration,ground):
    keys=actor.get("keyframes",[])
    if not keys:
        x=actor.get("x",180)
        if action in ("walk","run"):x+=(actor.get("target_x",x)-x)*max(0,min(1,t/duration))
        return x,ground,actor.get("scale",1),1
    if t>=keys[-1]["t"]:a=b=keys[-1];q=0
    else:
        a,b=next((a,b) for a,b in zip(keys,keys[1:]) if a["t"]<=t<=b["t"])
        q=(t-a["t"])/(b["t"]-a["t"])
    return tuple(a.get(k,d)+(b.get(k,d)-a.get(k,d))*q for k,d in (("x",180),("y",ground),("scale",1),("opacity",1)))

def layer_pose(scene,layer,t,depth_mode=False):
    q=max(0,min(1,t/scene["seconds"]));z=layer.get("depth",0)
    x=layer.get("x",180)+(layer.get("target_x",layer.get("x",180))-layer.get("x",180))*q
    y=layer.get("y",440);height=layer.get("height",100)
    for event in layer.get("attachment_track",[]):
        if event["start"]<=t<event["end"]:
            actor=next(a for a in scene.get("cast",[]) if a["id"]==event["actor"])
            z=actor.get("depth",0);action,_=action_at(actor,t)
            ax,ay,scale,_=motion_at(actor,t,action,scene["seconds"],440+(z*22 if depth_mode else 0))
            x=ax+event.get("offset_x",0)*scale;y=ay+event.get("offset_y",0)*scale;height*=scale
            break
    return x,y,height,z

def title_visible(project,s,t,elapsed=None):
    if elapsed is None:
        elapsed=t
        for candidate in project["scenes"]:
            if candidate is s:break
            elapsed+=candidate["seconds"]
        else:
            elapsed=t
    return bool(project.get("title","")) and 0<=elapsed<project.get("title_seconds",2.5)

def art_frame(project,s,t,font_path,size,elapsed=None,overlay=True):
    # Artwork renders at the requested native output size, not a 360px upscale.
    images=getattr(project,"asset_images",None)
    if images is None:raise ValueError("Chưa đọc ảnh: dùng load(project.json)")
    width,height=size; factor=height/H; xscale=width/W; depth=s.get("visual_mode",project.get("visual_mode","2d"))=="2.5d"
    pan,zoom=camera_state(s,t) if depth else (0,1)
    if s.get("background_asset"):
        src=images[s["background_asset"]]
        overscan=1.12*zoom if depth else 1
        bw,bh=round(width*overscan),round(height*overscan)
        big=ImageOps.fit(src,(bw,bh),Image.Resampling.LANCZOS)
        x=max(0,min(bw-width,round((bw-width)/2+pan*.25*xscale)))
        y=(bh-height)//2
        canvas=big.crop((x,y,x+width,y+height)).convert("RGBA")
    else:
        canvas=background(s,t,lambda n:font(font_path,n)).resize(size,Image.Resampling.LANCZOS).convert("RGBA")
    def paste_img(img,x,y,h,opacity=1):
        h=max(1,round(h*factor));w=max(1,round(img.width*h/img.height))
        part=img.resize((w,h),Image.Resampling.LANCZOS)
        if opacity<1:part.putalpha(part.getchannel("A").point(lambda v:round(v*opacity)))
        canvas.alpha_composite(part,(round(x*xscale-w/2),round(y*factor-h)))
    def layer(l):
        if not l.get("visible_start",0)<=t<l.get("visible_end",s["seconds"]):return
        x,y,h,z=layer_pose(s,l,t,depth)
        if depth:x=180+(x-180)*zoom-pan*(.65+.35*z)
        paste_img(images[l["asset"]],x,y,h*zoom*(1+.22*z if depth else 1),l.get("opacity",1))
    for l in sorted(s.get("layers",[]),key=lambda v:v.get("depth",0)):
        if l.get("role","behind")!="front":layer(l)
    order=sorted(s.get("cast",[]),key=lambda a:(a.get("depth",0),a.get("scale",1)))
    for a in order:
        style=project["actors"][a["id"]];z=a.get("depth",0);q=max(0,min(1,t/s["seconds"]))
        speaking=any(m["id"]==a["id"] and m["start"]<=t<m["end"] for m in s.get("speech",[])) if "speech" in s else a.get("action")=="talk"
        if style.get("sprite"):
            action,local_t=action_at(a,t)
            ground=440+(z*22 if depth else 0)
            x,y,scale,opacity=motion_at(a,t,action,s["seconds"],ground)
            if depth:x=180+(x-180)*zoom-pan*(.65+.35*z)
            h=style.get("sprite_height",180)*scale*zoom*(1+.22*z if depth else 1)
            img=images[sprite_at(style,action,local_t,speaking,mouth_at(s,a["id"],t))]
            h=min(h,355);margin=min(170,h*img.width/img.height/2);x=max(margin,min(W-margin,x))
            if not a.get("keyframes"):y+=math.sin(t*9)*(2 if action in ("walk","run") else .6)
            paste_img(img,x,y,h,opacity)
        else:
            layer_img=Image.new("RGBA",(W,H),(0,0,0,0));draw_actor(layer_img,a,style,t,s["seconds"],speaking,mouth_state=mouth_at(s,a["id"],t))
            canvas.alpha_composite(layer_img.resize(size,Image.Resampling.LANCZOS))
    for l in sorted(s.get("layers",[]),key=lambda v:v.get("depth",0)):
        if l.get("role","behind")=="front":layer(l)
    if not overlay:return canvas.convert("RGB")
    return art_overlay(project,s,t,font_path,canvas,elapsed)

def art_overlay(project,s,t,font_path,canvas,elapsed=None):
    size=canvas.size;width,height=size;factor=height/H;xscale=width/W
    canvas=canvas.convert("RGBA")
    ui=Image.new("RGBA",size,(0,0,0,0));d=ImageDraw.Draw(ui)
    f=lambda n:font(font_path,max(1,round(n*factor)))
    def rect(xy,fill):d.rounded_rectangle(tuple(round(v*(xscale if i%2==0 else factor)) for i,v in enumerate(xy)),radius=round(8*factor),fill=fill)
    def txt(x,y,text,n,fill):d.text((round(x*xscale),round(y*factor)),text,font=f(n),fill=fill,anchor="mm")
    if title_visible(project,s,t,elapsed):
        title=project["title"]
        while d.textlength(title,font=f(15))>width*.82 and len(title)>1:title=title[:-2]+"…"
        rect((22,25,338,58),(16,39,40,210));txt(180,41,title,15,"#fff5d7")
    cap=s.get("caption","")
    if s.get("cues"):cap=next((c["text"] for c in s["cues"] if c["start"]<=t<c["end"]),"")
    if cap:
        sizefont=17;lines=wrap(d,cap,f(sizefont),width*.79)
        if len(lines)>4:sizefont=14;lines=wrap(d,cap,f(sizefont),width*.79)
        if len(lines)>4:raise ValueError("Phụ đề vượt vùng an toàn")
        top=560-len(lines)*22
        subtitle_style=project.get("subtitle_style","minimal")
        if subtitle_style=="soft":
            rect((24,top-8,336,top+len(lines)*22+8),(16,39,40,180))
        for i,l in enumerate(lines):
            d.text((round(width/2),round((top+i*22+11)*factor)),l,font=f(sizefont),fill="#fff5d7",anchor="mm",stroke_width=max(1,round(factor*(1.25 if subtitle_style=="outline" else .8))),stroke_fill="#253634")
    canvas.alpha_composite(ui)
    return canvas.convert("RGB")

def frame(project,s,t,font_path,size=None,elapsed=None,overlay=True):
    if asset_scene(project,s):return art_frame(project,s,t,font_path,size or (W,H),elapsed,overlay)
    f=lambda n:font(font_path,n)
    im=background(s,t,f)
    depth_mode=s.get("visual_mode",project.get("visual_mode","2d"))=="2.5d"
    if depth_mode:
        pan,zoom=camera_state(s,t);im=depth_background(im,pan,zoom)
    order=sorted(s.get("cast",[]),key=lambda x: (x.get("depth",0),x.get("scale",1)) if depth_mode else (x.get("scale",1),))
    for a in order:
        speaking=None if "speech" not in s else any(m["id"]==a["id"] and m["start"]<=t<m["end"] for m in s["speech"])
        if depth_mode:
            z=a.get("depth",0);shift=pan*(.65+.35*z);b=dict(a)
            b["scale"]=max(.45,min(1.65,a.get("scale",1)*zoom*(1+.22*z)))
            margin=48*b["scale"]
            for k in ("x","target_x"):
                x=180+(a.get(k,a.get("x",180))-180)*zoom-shift
                b[k]=max(margin,min(W-margin,x))
            draw_actor(im,b,project["actors"][a["id"]],t,s["seconds"],speaking,ground=440+z*22,mouth_state=mouth_at(s,a["id"],t))
        else:
            draw_actor(im,a,project.get("actors",{})[a["id"]],t,s["seconds"],speaking,mouth_state=mouth_at(s,a["id"],t))
    if depth_mode and s.get("camera",{}).get("foreground",True):foreground(im,pan)
    if not overlay:return im
    return vector_overlay(project,s,t,font_path,im,elapsed)

def vector_overlay(project,s,t,font_path,im,elapsed=None):
    f=lambda n:font(font_path,n)
    d=ImageDraw.Draw(im)
    if title_visible(project,s,t,elapsed):
        box(d,(21,24,339,60),"#284b45")
        title=project["title"]
        while d.textlength(title,font=f(15))>300 and len(title)>1:title=title[:-2]+"…"
        label(d,(180,42),title,f(15),"#fff2d8")
    caption=s.get("caption","")
    if s.get("cues"):
        caption=next((c["text"] for c in s["cues"] if c["start"]<=t<c["end"]),"")
    if caption:
        cf=f(17);lines=wrap(d,caption,cf,286)
        if len(lines)>4:cf=f(14);lines=wrap(d,caption,cf,286)
        if len(lines)>4:raise ValueError("Phụ đề vượt vùng an toàn, chia cue ngắn hơn")
        top=560-len(lines)*21
        subtitle_style=project.get("subtitle_style","minimal")
        if subtitle_style=="soft":box(d,(24,top-10,336,top+len(lines)*21+10),"#263d3c")
        for i,l in enumerate(lines):d.text((180,top+i*21+10),l,font=cf,fill="#fff4df",anchor="mm",stroke_width=2 if subtitle_style=="outline" else 1,stroke_fill="#263d3c")
    return im
def load(p):
    path=Path(p).resolve();data=json.loads(path.read_text(encoding="utf-8"))
    validate(data)
    project=Project(data);project.asset_root=path.parent
    if project.get("assets"):open_assets(project)
    return project
def output_size(aspect,width=None):
    if aspect=="9:16":
        w=720 if width is None else width
        if type(w)is not int or not 360<=w<=1080 or w%18:raise ValueError("Dọc 9:16: width 360–1080, chia hết cho 18")
        return w,w*16//9
    if aspect=="16:9":
        w=1280 if width is None else width
        if type(w)is not int or w not in (640,1280,1920):raise ValueError("Ngang 16:9: width 640/1280/1920")
        return w,w*9//16
    raise ValueError("Tỷ lệ không hợp lệ")

def validate_output_layout(project,width,height):
    if type(width)is not int or type(height)is not int:raise ValueError("Kích thước phải là số nguyên")
    portrait=(type(width)is int and type(height)is int and width*16==height*9 and 360<=width<=1080 and width%2==0 and height%2==0)
    landscape=(width,height) in ((640,360),(1280,720),(1920,1080))
    if not portrait and not landscape:raise ValueError("Chọn khung dọc 9:16 hoặc ngang 16:9 hợp lệ")
    if landscape:
        images=getattr(project,"asset_images",{})
        for scene in project["scenes"]:
            bg=images.get(scene.get("background_asset"))
            if bg is None or bg.width<=bg.height or not all(project["actors"][a["id"]].get("sprite") for a in scene.get("cast",[])):
                raise ValueError("Ngang cần asset nền ngang riêng và sprite nhân vật; không kéo giãn cảnh vector dọc")
    return portrait

def transition_seconds(scene):
    tr=scene.get("transition",{})
    return float(tr.get("seconds",.25)) if tr.get("type")=="dissolve" else 0.

def timeline_frame(project,scene_index,t,font_path,size,elapsed,previous=None):
    scene=project["scenes"][scene_index];interval=transition_seconds(scene)
    if scene_index==0 or interval==0 or t>=interval:
        im=frame(project,scene,t,font_path,size,elapsed)
        return im.resize(size,Image.Resampling.LANCZOS) if im.size!=size else im
    art=asset_scene(project,scene);native=size if art else (W,H)
    plate=frame(project,scene,t,font_path,native,elapsed,overlay=False)
    if previous is None:
        prior=project["scenes"][scene_index-1]
        previous=frame(project,prior,max(0.,prior["seconds"]-1/60),font_path,size,overlay=False)
    old=previous.resize(native,Image.Resampling.LANCZOS) if previous.size!=native else previous
    if plate.size!=native:plate=plate.resize(native,Image.Resampling.LANCZOS)
    q=max(0.,min(1.,t/interval));q=q*q*(3-2*q)
    mixed=Image.blend(old.convert("RGB"),plate.convert("RGB"),q)
    im=art_overlay(project,scene,t,font_path,mixed,elapsed) if art else vector_overlay(project,scene,t,font_path,mixed,elapsed)
    return im.resize(size,Image.Resampling.LANCZOS) if im.size!=size else im

def motion_report(project):
    """Report authored motion apart from camera pan/zoom, captions and transition."""
    images=getattr(project,"asset_images",{})
    hashes={}
    def distinct(ids):
        for key in ids:
            if key in images and key not in hashes:
                im=images[key];hashes[key]=hashlib.sha256(str(im.size).encode()+im.tobytes()).digest()
        return len({hashes[k] for k in ids if k in hashes})
    output=[]
    for i,scene in enumerate(project["scenes"]):
        evidence=set();dur=scene["seconds"];depth=scene.get("visual_mode",project.get("visual_mode","2d"))=="2.5d"
        for a in scene.get("cast",[]):
            style=project.get("actors",{})[a["id"]]
            track=a.get("action_track",[]);actions=[(a.get("action","idle"),dur-sum(e["end"]-e["start"] for e in track))]+[(e["action"],e["end"]-e["start"]) for e in track]
            if not style.get("sprite") and any(action in ("walk","wave") and seconds>=.15 for action,seconds in actions):
                evidence.add("vector_body")
            for action,seconds in actions:
                seq=style.get("animations",{}).get(action)
                if seq and seconds>1/seq.get("fps",8) and distinct(seq["frames"])>=2 and action!="talk":evidence.add("body_poses")
            active=[m for m in scene.get("mouth_track",[]) if m["id"]==a["id"] and m["state"]!="closed" and (not style.get("sprite") or action_at(a,(m["start"]+m["end"])/2)[0] in ("idle","talk"))]
            speech=any(m["id"]==a["id"] and m["end"]-m["start"]>.12 and (not style.get("sprite") or action_at(a,(m["start"]+m["end"])/2)[0] in ("idle","talk")) for m in scene.get("speech",[]))
            if active or speech:
                poses=style.get("mouth_poses")
                pair=list(poses.values()) if poses else [x for x in (style.get("sprite"),style.get("talk_sprite")) if x]
                if not style.get("sprite") or distinct(pair)>=2:evidence.add("mouth_poses")
        for l in scene.get("layers",[]):
            if l.get("opacity",1)==0:continue
            start=l.get("visible_start",0);end=l.get("visible_end",dur)
            ts=[start+(end-start)*j/8 for j in range(8)]
            ts.extend(x["start"] for x in l.get("attachment_track",[]) if start<=x["start"]<end)
            positions={tuple(round(v,2) for v in layer_pose(scene,l,t,depth)[:3]) for t in ts}
            if len(positions)>1:evidence.add("prop_motion")
        intentional=scene.get("intentional_hold",False)
        output.append({"scene":i+1,"evidence":sorted(evidence),"intentional_hold":intentional,"ok":bool(evidence) or intentional})
    substantial=any(set(row["evidence"])&{"body_poses","vector_body","prop_motion"} for row in output)
    return {"scenes":output,"ok":all(x["ok"] for x in output) and substantial,
            "scope":"Authored poses or prop movement; not a human quality review"}

def ffprobe(p):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(p)],text=True))
def render(project,out,font_path,width=720,height=1280,fps=24,audio=None):
    validate(project);validate_output_layout(project,width,height)
    motion=motion_report(project)
    if project.get("require_motion",False) and not motion["ok"]:raise ValueError("Phim yêu cầu chuyển động thật nhưng còn cảnh chỉ có ảnh tĩnh/camera; bổ sung pose hoặc đạo cụ chuyển động")
    if type(fps)is not int or fps not in OUTPUT_FPS:raise ValueError("FPS phải là 24, 25, 30, 60 hoặc 120")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):raise RuntimeError("Cần ffmpeg và ffprobe")
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists():raise FileExistsError("Không ghi đè đầu ra: "+str(out))
    if project.get("require_audio",False) and not audio:raise ValueError("Yêu cầu có tiếng nhưng chưa có WAV/audio; không báo đã hoàn tất")
    count=sum(round(s["seconds"]*fps) for s in project["scenes"]);duration=count/fps
    if audio:
        info=ffprobe(audio);streams=info.get("streams",[])
        if not any(s.get("codec_type")=="audio" for s in streams):raise ValueError("Tệp giọng không chứa audio")
        length=float(info["format"]["duration"])
        if not math.isfinite(length) or abs(length-duration)>.25:raise ValueError("Thời lượng giọng lệch video >0.25 giây; chỉnh timeline trước")
        pcm=subprocess.check_output(["ffmpeg","-v","error","-i",str(audio),"-map","0:a:0","-t","301","-ac","1","-ar","8000","-f","s16le","pipe:1"],timeout=60)
        if not pcm or len(pcm)%2 or max(abs(v[0]) for v in struct.iter_unpack("<h",pcm))<100:raise ValueError("Audio gần như im lặng; không được báo đã có lời đọc")
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        temp=Path(tmp)/"video.mp4"
        cmd=["ffmpeg","-hide_banner","-loglevel","error","-f","rawvideo","-pixel_format","rgb24","-video_size",f"{width}x{height}","-framerate",str(fps),"-i","pipe:0"]
        if audio:cmd+=["-i",str(audio),"-map","0:v:0","-map","1:a:0","-af","apad","-t",str(duration),"-c:a","aac","-b:a","128k"]
        else:cmd+=["-an"]
        cmd+=["-c:v","libx264","-threads","2","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",str(temp)]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            frame_index=0
            for scene_index,s in enumerate(project["scenes"]):
                previous=None
                if scene_index and transition_seconds(s):
                    prior=project["scenes"][scene_index-1]
                    previous=frame(project,prior,(round(prior["seconds"]*fps)-1)/fps,font_path,(width,height),overlay=False)
                for n in range(round(s["seconds"]*fps)):
                    im=timeline_frame(project,scene_index,n/fps,font_path,(width,height),elapsed=frame_index/fps,previous=previous)
                    p.stdin.write(im.tobytes());frame_index+=1
            p.stdin.close();err=p.stderr.read();code=p.wait()
            if code:raise RuntimeError(err.decode(errors="replace"))
        except BaseException:
            if p.poll() is None:p.kill()
            p.wait();raise
        finally:
            if p.stdin and not p.stdin.closed:p.stdin.close()
            if p.stderr and not p.stderr.closed:p.stderr.close()
        meta=ffprobe(temp);video=next(x for x in meta["streams"] if x["codec_type"]=="video")
        if (video["width"],video["height"])!=(width,height) or abs(float(meta["format"]["duration"])-duration)>.25 or Fraction(video["avg_frame_rate"])!=fps or int(video.get("nb_frames","0"))!=count:raise RuntimeError("Nghiệm thu FFprobe kích thước/FPS/số khung không đạt")
        if audio and not any(s["codec_type"]=="audio" for s in meta["streams"]):raise RuntimeError("Thiếu audio")
        if out.exists():raise FileExistsError(out)
        os.replace(temp,out)
    return {"path":str(out),"frames":count,"duration":duration,"width":width,"height":height,"fps":fps,"audio":bool(audio),"motion":motion}
def main():
    p=argparse.ArgumentParser();p.add_argument("project");p.add_argument("--validate",action="store_true");p.add_argument("--preview",type=float);p.add_argument("--out");p.add_argument("--font",default="/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf");p.add_argument("--width",type=int);p.add_argument("--aspect",choices=("9:16","16:9"),default="9:16");p.add_argument("--fps",type=int,default=24,choices=OUTPUT_FPS);p.add_argument("--audio")
    a=p.parse_args();project=load(a.project)
    size=output_size(a.aspect,a.width);validate_output_layout(project,*size)
    if a.validate:print(json.dumps({"valid":True,"scenes":len(project["scenes"]),"width":size[0],"height":size[1],"motion":motion_report(project)},ensure_ascii=False));return
    if not a.out:p.error("Cần --out")
    if not Path(a.font).is_file():p.error("Cần --font trỏ tới font Unicode tiếng Việt")
    if a.preview is not None:
        if not math.isfinite(a.preview) or a.preview<0:p.error("Mốc preview không hợp lệ")
        t=a.preview
        for scene_index,s in enumerate(project["scenes"]):
            if t<s["seconds"]:
                path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True)
                if path.exists():raise FileExistsError(path)
                timeline_frame(project,scene_index,t,a.font,size,elapsed=a.preview).save(path);print(path);return
            t-=s["seconds"]
        p.error("Mốc vượt thời lượng")
    print(json.dumps(render(project,a.out,a.font,*size,a.fps,a.audio),ensure_ascii=False))
if __name__=="__main__":main()
