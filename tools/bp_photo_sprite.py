"""Combine a listing's photos into one tall JPEG (width 640) for the KS Property 房源總表 page.
Usage: python3 bp_photo_sprite.py <listing_id> <out_dir> img1 [img2 ...]
Prints the JSON list of per-photo heights to add to photos.json["p"][<listing_id>]."""
import sys,json
from PIL import Image, ImageOps
lid,out=sys.argv[1],sys.argv[2]; W=640
ims=[ImageOps.exif_transpose(Image.open(f)).convert('RGB') for f in sys.argv[3:13]]
ims=[i.resize((W,round(i.height*W/i.width))) for i in ims]
S=Image.new('RGB',(W,sum(i.height for i in ims))); y=0
for i in ims: S.paste(i,(0,y)); y+=i.height
S.save(f'{out}/{lid}.jpg','JPEG',quality=68,optimize=True,progressive=True)
print(json.dumps([i.height for i in ims]))
