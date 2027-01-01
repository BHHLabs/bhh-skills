#!/usr/bin/env python3
"""Generate local Vietnamese speech and a frame-aligned animation timeline."""
import argparse
import copy
import json
import math
import os
import shutil
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

from render import load, validate, render, copy_project_assets, output_size, validate_output_layout, OUTPUT_FPS

RATE = 48000
DEFAULT_VOICE = "Thiện Minh"
GAP = int(RATE * .20)
TAIL = int(RATE * .25)


def dialogue(scene, voices, default):
    if "dialogue" in scene:
        raw = scene["dialogue"]
        if not isinstance(raw, list) or len(raw) > 20:
            raise ValueError("dialogue phải là danh sách tối đa 20 câu")
    elif scene.get("cues"):
        raw = [{"text": c["text"]} for c in scene["cues"]]
    elif scene.get("caption"):
        raw = [{"text": scene["caption"]}]
    else:
        raw = []
    result = []
    for line in raw:
        if not isinstance(line, dict) or set(line) - {"text", "speaker", "voice"}:
            raise ValueError("Câu thoại chỉ nhận text, speaker, voice")
        text = line.get("text")
        if not isinstance(text, str) or not text.strip() or len(text) > 150:
            raise ValueError("Lời thoại cần 1–150 ký tự")
        speaker = line.get("speaker")
        if speaker is not None and (not isinstance(speaker, str) or speaker not in voices):
            raise ValueError("speaker chưa có trong voices")
        voice = line.get("voice", voices.get(speaker, default))
        if not isinstance(voice, str) or not voice.strip() or len(voice)>100:
            raise ValueError("Tên giọng không hợp lệ")
        result.append((text.strip(), voice, speaker))
    return result


def local_synth(precision="fp32", download_model=False, model="vieneu-turbo"):
    # Default to a strictly local cache. Only the explicit setup flag permits model download.
    if not download_model:
        os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"]="1"
    # Explicitly disable ONNX Runtime platform telemetry before creating sessions.
    try:
        import onnxruntime
        onnxruntime.disable_telemetry_events()
    except (ImportError,AttributeError) as exc:
        raise RuntimeError("Không có API tắt telemetry của ONNX Runtime; kiểm tra phụ thuộc trước khi chạy TTS") from exc
    if model=="korva":
        try:
            from korvatts import TTS
        except ImportError as exc:
            raise RuntimeError("Cài python -m pip install -r requirements-korva.txt trước") from exc
        os.environ["KORVATTS_HF_REPO"]="dogenthq/KorvaTTS"
        engine=TTS(device="cpu",num_threads=2)
        names=engine.list_voices()
        voices={n:n for n in names}
        def synth(text,voice,path):
            if voice not in voices:raise ValueError("Giọng Korva không có trong preset: "+voice)
            wav,_=engine.synthesize(text,voice=voice,lang="vi",total_steps=16)
            engine.save_audio(wav,str(path))
        return synth,voices
    try:
        from vieneu import Vieneu
    except ImportError as exc:
        raise RuntimeError("Cài python -m pip install -r requirements-tts.txt trước") from exc
    # Explicit local model: never select a remote backend or a clone voice.
    engine = Vieneu(mode="v3nano",threads=2) if model=="vieneu-nano" else Vieneu(mode="v3turbo", backend="onnx", device="cpu", precision=precision, threads=2)
    voices = dict(engine.list_preset_voices())
    if not voices:
        raise RuntimeError("VieNeu không trả danh sách giọng")
    def synth(text, voice, path):
        if voice not in voices and voice not in voices.values():
            raise ValueError("Giọng không có trong preset VieNeu: " + voice)
        engine.save(engine.infer(text, voice=voices.get(voice,voice)), str(path))
    return synth, voices


def pcm(path):
    # Decode the actual generated audio, not the length predicted from text.
    raw = subprocess.check_output(["ffmpeg", "-hide_banner", "-loglevel", "error",
        "-i", str(path), "-map", "0:a:0", "-t", "61", "-ac", "1", "-ar", str(RATE),
        "-f", "s16le", "pipe:1"], timeout=120)
    if len(raw) < RATE//5 or len(raw)%2 or len(raw)//2 > RATE*60:
        raise ValueError("Tệp giọng có thời lượng không hợp lệ")
    peak = max(abs(x[0]) for x in struct.iter_unpack("<h",raw))
    if peak < 100:
        raise ValueError("Tệp giọng gần như im lặng; không thể nghiệm thu")
    return raw


def mouth_cues(raw,start_samples,speaker):
    """Derive volume-based poses from actual 48kHz PCM, not phoneme alignment."""
    samples=len(raw)//2;step=RATE//12;levels=[]
    for i in range(0,samples,step):
        vals=list(struct.iter_unpack("<h",raw[2*i:2*min(samples,i+step)]))
        levels.append(math.sqrt(sum((x[0]/32768)**2 for x in vals)/len(vals)) if vals else 0.)
    peak=max(levels,default=0.);low=max(.008,peak*.16);high=max(.028,peak*.52)
    rows=[]
    for i,v in enumerate(levels):
        state="closed" if v<low else "open" if v>=high else "mid"
        a=(start_samples+i*step)/RATE;b=(start_samples+min(samples,(i+1)*step))/RATE
        if rows and rows[-1]["state"]==state:rows[-1]["end"]=b
        else:rows.append({"id":speaker,"start":a,"end":b,"state":state})
    return rows

def make_voice(project, out_dir, synth, fps=24, default=DEFAULT_VOICE):
    validate(project)
    if type(fps)is not int or fps not in OUTPUT_FPS:
        raise ValueError("FPS phải là 24, 25, 30, 60 hoặc 120")
    out_dir = Path(out_dir)
    if out_dir.exists():
        raise FileExistsError(out_dir)
    actors = project.get("actors", {})
    voices = project.get("voices", {})
    if not isinstance(voices, dict) or any(k not in actors or not isinstance(v,str) or not v.strip()
            for k,v in voices.items()):
        raise ValueError("voices phải ánh xạ ID nhân vật sang tên giọng preset")
    scripts = [dialogue(s, voices,default) for s in project["scenes"]]
    if not any(scripts):
        raise ValueError("Dự án không có lời thoại")
    if sum(len(s) for s in scripts)>300:
        raise ValueError("Tối đa 300 câu thoại mỗi clip")
    result = copy.deepcopy(dict(project))
    out_dir.parent.mkdir(parents=True,exist_ok=True)
    total_frames=0
    line_count=0
    with tempfile.TemporaryDirectory(dir=out_dir.parent) as tmp:
        temp=Path(tmp)
        stage=temp/"result"; stage.mkdir()
        copy_project_assets(project,stage)
        with wave.open(str(stage/"voice.wav"),"wb") as dest:
            dest.setnchannels(1); dest.setsampwidth(2); dest.setframerate(RATE)
            for scene, lines in zip(result["scenes"],scripts):
                cursor=0
                cues=[]
                speech=[];mouth=[]
                cast_ids={a["id"] for a in scene.get("cast",[])}
                for text,voice,speaker in lines:
                    line_count+=1
                    path=temp/f"line-{line_count}.wav"
                    synth(text,voice,path)
                    raw=pcm(path)
                    start=cursor/RATE
                    end=(cursor+len(raw)//2)/RATE
                    cues.append({"start":start,"end":end,"text":text})
                    if speaker in cast_ids:
                        speech.append({"start":start,"end":end,"id":speaker})
                        mouth.extend(mouth_cues(raw,cursor,speaker))
                    dest.writeframesraw(raw)
                    cursor+=len(raw)//2
                    dest.writeframesraw(bytes(GAP*2));cursor+=GAP
                need=cursor+TAIL if lines else 0
                frames=max(math.ceil(scene["seconds"]*fps-1e-9),math.ceil(need*fps/RATE))
                if frames>60*fps or total_frames+frames>300*fps:
                    raise ValueError("Giọng dài quá giới hạn cảnh/clip; hãy chia dự án")
                samples=frames*(RATE//fps)
                dest.writeframesraw(bytes((samples-cursor)*2))
                scene["seconds"]=frames/fps
                if lines:
                    scene.pop("caption",None)
                    scene["cues"]=cues
                scene["speech"]=speech;scene["mouth_track"]=mouth
                total_frames+=frames
        validate(result)
        (stage/"timeline.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        if out_dir.exists(): raise FileExistsError(out_dir)
        os.rename(stage,out_dir)
    return {"lines":line_count,"duration":total_frames/fps,"timeline":str(out_dir/"timeline.json"),"audio":str(out_dir/"voice.wav")}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("project",nargs="?");p.add_argument("--out-dir");p.add_argument("--list-voices",action="store_true")
    p.add_argument("--engine",choices=("vieneu-turbo","vieneu-nano","korva"),default="vieneu-turbo");p.add_argument("--default-voice");p.add_argument("--fps",type=int,default=24,choices=OUTPUT_FPS)
    p.add_argument("--download-model",action="store_true",help="Cho phép tải mô hình lần đầu; mặc định chỉ dùng cache")
    p.add_argument("--precision",choices=("fp32","int8"),default="fp32");p.add_argument("--render",action="store_true");p.add_argument("--width",type=int);p.add_argument("--aspect",choices=("9:16","16:9"),default="9:16")
    p.add_argument("--font",default="/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf")
    a=p.parse_args()
    if not a.list_voices and (not a.project or not a.out_dir):
        p.error("Cần project và --out-dir mới")
    if not a.list_voices and Path(a.out_dir).exists():
        p.error("Thư mục đầu ra đã tồn tại")
    project=load(a.project) if a.project else None
    if not shutil.which("ffmpeg"):p.error("Cần ffmpeg")
    if a.render and not Path(a.font).is_file():p.error("Cần --font Unicode")
    size=output_size(a.aspect,a.width)
    if a.render:validate_output_layout(project,*size)
    try:
        synth,voices=local_synth(a.precision,a.download_model,a.engine)
    except Exception as exc:
        if not a.download_model:
            raise RuntimeError("Không khởi động được TTS offline. Kiểm tra cache hoặc dùng --download-model nếu đồng ý tải lần đầu.") from exc
        raise
    if a.list_voices:
        print(json.dumps(voices,ensure_ascii=False,indent=2));return
    default=a.default_voice or {"vieneu-turbo":DEFAULT_VOICE,"vieneu-nano":"Minh Quân","korva":"gia_bao"}[a.engine]
    report=make_voice(project,a.out_dir,synth,a.fps,default)
    if a.render:
        out=Path(a.out_dir)/"clip.mp4"
        report["video"]=render(load(report["timeline"]),out,a.font,*size,a.fps,report["audio"])
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
