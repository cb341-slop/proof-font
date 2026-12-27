"""Render both CPAL palettes directly using FreeType and HarfBuzz via Pillow."""
from pathlib import Path
import json,sys,tempfile
from collections import Counter
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'font-src'))
from build import PALETTES
ex=json.loads((HERE.parent/'font-src'/'examples.json').read_text())
path=HERE/'ProofSerif-v03.ttf'
with tempfile.TemporaryDirectory() as tmp:
    dark=Path(tmp)/'dark.ttf';f=TTFont(path);f['CPAL'].palettes[0]=f['CPAL'].palettes[1];f.save(dark)
    for pi,p,bg,fg in [(0,path,'#fdfdfb','#22211e'),(1,dark,'#181817','#eceae4')]:
        font=ImageFont.truetype(str(p),27,layout_engine=ImageFont.Layout.RAQM)
        for e in ex:
            lines=[]
            for paragraph in e['text'].splitlines():
                line=''
                for token in paragraph.split(' '):
                    candidate=line+' '+token if line else token
                    if font.getlength(candidate)>495 and line:
                        lines.append(line);line=token
                    else:line=candidate
                lines.append(line)
            img=Image.new('RGBA',(535,38*len(lines)+32),bg);d=ImageDraw.Draw(img)
            for i,line in enumerate(lines):
                assert font.getlength(line)<=500,(e['id'],line)
                d.text((18,12+i*38),line,font=font,fill=fg,embedded_color=True,features=['calt','kern'])
            hist=Counter(img.getdata());used=[i for i,c in enumerate(PALETTES[pi]) if hist[tuple(bytes.fromhex(c[1:]))+(255,)]>3]
            assert len(used)>=3,(e['id'],pi,used)
            print('PASS serif raster',e['id'],'palette',pi,'roles',used)
            if e['id'] in ('idempotent','eigenvectors'):
                img.convert('RGB').save(HERE/('serif-'+e['id']+('-dark' if pi else '')+'-preview.png'))
