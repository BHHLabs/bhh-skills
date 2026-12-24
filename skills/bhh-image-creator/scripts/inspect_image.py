"""Read-only metadata and full image decode; no original images are modified."""
import argparse,json,sys
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS=40_000_000
def inspect(path):
    p=Path(path)
    if not p.is_file() or p.is_symlink():raise ValueError('local image file required')
    with Image.open(p) as im:
        if im.width*im.height>40_000_000:raise ValueError('image exceeds pixel limit')
        im.load()
        alpha = im.convert('RGBA').getchannel('A')
        lo,hi=alpha.getextrema()
        return {'format':im.format,'width':im.width,'height':im.height,'mode':im.mode,'frames':getattr(im,'n_frames',1),'decoded_first_frame':True,'alpha_min':lo,'alpha_max':hi,'has_transparency':lo<255,'has_visible_pixels':hi>0,'note':'First frame decoded; visual quality is not certified.'}
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('file');args=a.parse_args()
    try:print(json.dumps(inspect(args.file)));return 0
    except (OSError,ValueError,Image.DecompressionBombError):print('Invalid or unsupported local image',file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
