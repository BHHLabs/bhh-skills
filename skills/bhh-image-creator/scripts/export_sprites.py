"""Crop individually named sprites from authorized transparent PNGs; no generation."""
import argparse,io,json,re,sys,zipfile
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS=40_000_000
NAME=re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z')
def export(sheet,manifest,output,pixel_art=False):
    sheet,manifest,output=map(Path,(sheet,manifest,output))
    if output.suffix.lower()!='.zip' or output.exists() or output.is_symlink():raise ValueError('choose a new ZIP output')
    if not sheet.is_file() or sheet.is_symlink() or not manifest.is_file() or manifest.is_symlink():raise ValueError('local files required')
    if manifest.stat().st_size>1_000_000:raise ValueError('manifest too large')
    d=json.loads(manifest.read_text(encoding='utf-8-sig'));rows=d if isinstance(d,list) else d.get('sprites') if isinstance(d,dict) else None
    if not isinstance(rows,list) or not 1<=len(rows)<=512:raise ValueError('1-512 sprites required')
    images=[];names=set();boxes=[]
    with Image.open(sheet) as im:
        if im.width*im.height>40_000_000:raise ValueError('image exceeds pixel limit')
        if im.format!='PNG' or getattr(im,'n_frames',1)!=1:raise ValueError('single transparent PNG required')
        im.load();src=im.convert('RGBA');alpha=src.getchannel('A')
        if alpha.getextrema()[0]==255:raise ValueError('true transparency required')
        for row in rows:
            if not isinstance(row,dict):raise ValueError('invalid sprite')
            name,box=row.get('name'),row.get('box')
            if not isinstance(name,str) or not NAME.fullmatch(name) or name.casefold() in names:raise ValueError('invalid or duplicate name')
            names.add(name.casefold())
            if not isinstance(box,list) or len(box)!=4 or any(type(x) is not int for x in box):raise ValueError('invalid box')
            l,t,r,b=box
            if not(0<=l<r<=src.width and 0<=t<b<=src.height):raise ValueError('box out of bounds')
            if any(l<x2 and x1<r and t<y2 and y1<b for x1,y1,x2,y2 in boxes):raise ValueError('overlapping crop boxes')
            boxes.append(tuple(box));part=src.crop(tuple(box));a=part.getchannel('A');bb=a.getbbox()
            if bb is None or bb[0]==0 or bb[1]==0 or bb[2]==part.width or bb[3]==part.height:raise ValueError('empty sprite or alpha touches crop edge')
            w=(part.width+3)//4*4;h=(part.height+3)//4*4
            padded=Image.new('RGBA',(w,h));padded.paste(part,((w-part.width)//2,(h-part.height)//2))
            images.append((name,padded,box))
    manifest_out=[];created=False
    try:
        with output.open('xb') as out:
            created=True
            with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
                for name,im,box in images:
                    sizes={}
                    for scale in (4,3,2,1):
                        size=(im.width*scale//4,im.height*scale//4)
                        frame=im if scale==4 else im.resize(size,Image.Resampling.NEAREST if pixel_art else Image.Resampling.LANCZOS)
                        if frame.getchannel('A').getbbox() is None:raise ValueError('sprite disappears at reduced scale')
                        buf=io.BytesIO();frame.save(buf,format='PNG');path=f'x{scale}/{name}.png';z.writestr(path,buf.getvalue());sizes[f'x{scale}']=list(size)
                    manifest_out.append({'name':name,'box':box,'sizes':sizes})
                z.writestr('manifest.json',json.dumps({'sprites':manifest_out},ensure_ascii=False,indent=2))
        return {'sprites':len(images),'png_files':len(images)*4,'output':str(output)}
    except Exception:
        if created:output.unlink(missing_ok=True)
        raise
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sheet');p.add_argument('manifest');p.add_argument('output');p.add_argument('--pixel-art',action='store_true');a=p.parse_args()
    try:print(json.dumps(export(a.sheet,a.manifest,a.output,a.pixel_art)));return 0
    except (ValueError,OSError,Image.DecompressionBombError):print('Invalid PNG, crop manifest or output; check transparency, borders, overlap and path.',file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
