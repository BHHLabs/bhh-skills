#!/usr/bin/env python3
"""Original BHH 2D renderer: deterministic vector-like Pillow scenes + FFmpeg."""
import argparse, json, math, os, shutil, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
SCENES={"cho-noi","hem-sai-gon","san-que","tiem-tap-hoa","nha-tro"}
ACTIONS={"idle","walk","wave","talk","surprise"}
EXPRESSIONS={"vui","buon","ngac-nhien","thuong"}
W,H=360,640
def validate(project):
    if not isinstance(project,dict) or not isinstance(project.get("scenes"),list) or not project["scenes"]:
        raise ValueError("Cần danh sách scenes không rỗng")
    if len(project["scenes"])>60: raise ValueError("Tối đa 60 cảnh")
    if not isinstance(project.get("title",""),str): raise ValueError("title phải là chuỗi")
    if project.get("visual_mode","2d") not in ("2d","2.5d"):raise ValueError("visual_mode chỉ nhận 2d hoặc 2.5d")
    actors=project.get("actors",{})
    if not isinstance(actors,dict): raise ValueError("actors phải là đối tượng")
    for k,v in actors.items():
        if not isinstance(k,str) or not isinstance(v,dict): raise ValueError("Nhân vật không hợp lệ")
        for field in ("shirt","hair","skin"):
            if field in v:
                from PIL import ImageColor
                if not isinstance(v[field],str): raise ValueError("Màu phải là chuỗi")
                ImageColor.getrgb(v[field])
    for s in project["scenes"]:
        if not isinstance(s,dict): raise ValueError("Cảnh phải là đối tượng")
        duration=s.get("seconds")
        if isinstance(duration,bool) or not isinstance(duration,(int,float)) or not math.isfinite(duration) or not .5<=duration<=60:
            raise ValueError("seconds phải từ 0.5 đến 60")
        if s.get("setting") not in SCENES: raise ValueError("Bối cảnh không hỗ trợ")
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
            if a.get("action","idle") not in ACTIONS: raise ValueError("Hành động không hỗ trợ")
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
        for item in speech:
            if not isinstance(item,dict) or item.get("id") not in cast_ids:raise ValueError("Nhân vật nói phải có trong cảnh")
            start,end=item.get("start"),item.get("end")
            if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in (start,end)) or not last<=start<end<=duration:raise ValueError("Mốc nói không hợp lệ hoặc chồng lấn")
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
def draw_actor(im,a,style,t,dur,speaking=None,ground=440):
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
    if (speaking if speaking is not None else action=="talk") or expr=="ngac-nhien":
        opening=7+abs(math.sin(t*19))*5 if (speaking if speaking is not None else action=="talk") else 10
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

def frame(project,s,t,font_path):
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
            draw_actor(im,b,project["actors"][a["id"]],t,s["seconds"],speaking,ground=440+z*22)
        else:
            draw_actor(im,a,project.get("actors",{})[a["id"]],t,s["seconds"],speaking)
    if depth_mode and s.get("camera",{}).get("foreground",True):foreground(im,pan)
    d=ImageDraw.Draw(im)
    box(d,(21,24,339,60),"#284b45")
    title=project.get("title","BHH · Hoạt hình 2D")
    if d.textlength(title,font=f(15))>300: title=title[:33]+"…"
    label(d,(180,42),title,f(15),"#fff2d8")
    caption=s.get("caption","")
    if s.get("cues"):
        caption=next((c["text"] for c in s["cues"] if c["start"]<=t<c["end"]),"")
    if caption:
        cf=f(17);lines=wrap(d,caption,cf,286)
        if len(lines)>4:cf=f(14);lines=wrap(d,caption,cf,286)
        if len(lines)>4:raise ValueError("Phụ đề vượt vùng an toàn, chia cue ngắn hơn")
        top=500-len(lines)*21
        box(d,(24,top-10,336,top+len(lines)*21+10),"#263d3c")
        for i,l in enumerate(lines):label(d,(180,top+i*21+10),l,cf,"#fff4df")
    label(d,(180,565),"BHH LABS  •  HOẠT HÌNH 2D",f(10),"#536b65")
    return im
def load(p):return validate(json.loads(Path(p).read_text(encoding="utf-8")))
def ffprobe(p):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(p)],text=True))
def render(project,out,font_path,width=720,height=1280,fps=24,audio=None):
    if width*16!=height*9 or width%2 or height%2 or not 360<=width<=1080:raise ValueError("Khung 9:16, chiều rộng 360–1080 và số chẵn")
    if fps not in (24,25,30):raise ValueError("FPS phải là 24, 25 hoặc 30")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):raise RuntimeError("Cần ffmpeg và ffprobe")
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists():raise FileExistsError("Không ghi đè đầu ra: "+str(out))
    count=sum(round(s["seconds"]*fps) for s in project["scenes"]);duration=count/fps
    if audio:
        info=ffprobe(audio);streams=info.get("streams",[])
        if not any(s.get("codec_type")=="audio" for s in streams):raise ValueError("Tệp giọng không chứa audio")
        length=float(info["format"]["duration"])
        if abs(length-duration)>.25:raise ValueError("Thời lượng giọng lệch video >0.25 giây; chỉnh timeline trước")
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        temp=Path(tmp)/"video.mp4"
        cmd=["ffmpeg","-hide_banner","-loglevel","error","-f","rawvideo","-pixel_format","rgb24","-video_size",f"{width}x{height}","-framerate",str(fps),"-i","pipe:0"]
        if audio:cmd+=["-i",str(audio),"-map","0:v:0","-map","1:a:0","-af","apad","-t",str(duration),"-c:a","aac","-b:a","128k"]
        else:cmd+=["-an"]
        cmd+=["-c:v","libx264","-threads","2","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",str(temp)]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            for s in project["scenes"]:
                for n in range(round(s["seconds"]*fps)):
                    im=frame(project,s,n/fps,font_path).resize((width,height),Image.Resampling.LANCZOS)
                    p.stdin.write(im.tobytes())
            p.stdin.close();err=p.stderr.read();code=p.wait()
            if code:raise RuntimeError(err.decode(errors="replace"))
        except BaseException:
            if p.poll() is None:p.kill()
            p.wait();raise
        meta=ffprobe(temp);video=next(x for x in meta["streams"] if x["codec_type"]=="video")
        if (video["width"],video["height"])!=(width,height) or abs(float(meta["format"]["duration"])-duration)>.25:raise RuntimeError("Nghiệm thu FFprobe không đạt")
        if audio and not any(s["codec_type"]=="audio" for s in meta["streams"]):raise RuntimeError("Thiếu audio")
        if out.exists():raise FileExistsError(out)
        os.replace(temp,out)
    return {"path":str(out),"frames":count,"duration":duration,"width":width,"height":height,"fps":fps,"audio":bool(audio)}
def main():
    p=argparse.ArgumentParser();p.add_argument("project");p.add_argument("--validate",action="store_true");p.add_argument("--preview",type=float);p.add_argument("--out");p.add_argument("--font",default="/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf");p.add_argument("--width",type=int,default=720);p.add_argument("--fps",type=int,default=24);p.add_argument("--audio")
    a=p.parse_args();project=load(a.project)
    if a.validate:print(json.dumps({"valid":True,"scenes":len(project["scenes"])},ensure_ascii=False));return
    if not a.out:p.error("Cần --out")
    if not Path(a.font).is_file():p.error("Cần --font trỏ tới font Unicode tiếng Việt")
    if a.preview is not None:
        if not math.isfinite(a.preview) or a.preview<0:p.error("Mốc preview không hợp lệ")
        t=a.preview
        for s in project["scenes"]:
            if t<s["seconds"]:
                path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True)
                if path.exists():raise FileExistsError(path)
                frame(project,s,t,a.font).resize((720,1280),Image.Resampling.LANCZOS).save(path);print(path);return
            t-=s["seconds"]
        p.error("Mốc vượt thời lượng")
    print(json.dumps(render(project,a.out,a.font,a.width,a.width*16//9,a.fps,a.audio),ensure_ascii=False))
if __name__=="__main__":main()
