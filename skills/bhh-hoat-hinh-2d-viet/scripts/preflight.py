"""Read-only local capability check. Does not import engines, install or download."""
import argparse,importlib.util,json,shutil,sys
from pathlib import Path
def report(font=None):
    fonts=[Path(font)] if font else [Path("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"),
          Path("C:/Windows/Fonts/arialbd.ttf"),Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")]
    found=next((str(p) for p in fonts if p.is_file()),None)
    status={"python":sys.version.split()[0],"python_ok":sys.version_info>=(3,10),
            "pillow":importlib.util.find_spec("PIL") is not None,
            "ffmpeg":shutil.which("ffmpeg"),"ffprobe":shutil.which("ffprobe"),"font":found,
            "tts_packages":{"vieneu":importlib.util.find_spec("vieneu") is not None,"korvatts":importlib.util.find_spec("korvatts") is not None},
            "note":"Không kiểm tra model cache, không gọi TTS hay công cụ ảnh. Đây không phải nghiệm thu render."}
    status["can_render_preflight"]=all(status[k] for k in ("python_ok","pillow","ffmpeg","ffprobe","font"))
    return status
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--font");a=p.parse_args();r=report(a.font);print(json.dumps(r,ensure_ascii=False,indent=2));raise SystemExit(0 if r["can_render_preflight"] else 2)
