"""Verify the actual color font on each proof with narrow lines (not HTML)."""
import json,textwrap,tempfile
from pathlib import Path
from collections import Counter
from PIL import Image,ImageDraw,ImageFont
from build import PALETTES
from fontTools.ttLib import TTFont
font=ImageFont.truetype('ProofMono-v06.ttf',23,layout_engine=ImageFont.Layout.RAQM)
tmp=tempfile.TemporaryDirectory(); dark_path=Path(tmp.name)/'dark.ttf'
f=TTFont('ProofMono-v06.ttf'); f['CPAL'].palettes[0]=f['CPAL'].palettes[1]; f.save(dark_path)
dark_font=ImageFont.truetype(str(dark_path),23,layout_engine=ImageFont.Layout.RAQM)
examples=json.loads(Path('examples.json').read_text())
for e in examples:
    lines=[]
    for line in e['text'].splitlines():
        lines.extend(textwrap.wrap(line,width=35,break_long_words=False,break_on_hyphens=False) or [''])
    for pi,face,bg,fg in [(0,font,'#fdfdfb','#22211e'),(1,dark_font,'#181817','#eceae4')]:
        img=Image.new('RGBA',(535,31*len(lines)+36),bg);draw=ImageDraw.Draw(img)
        for i,line in enumerate(lines):
            draw.text((15,15+i*31),line,font=face,fill=fg,embedded_color=True,features=['calt'])
        colors=Counter(img.getdata());used=[i for i,c in enumerate(PALETTES[pi]) if colors[tuple(bytes.fromhex(c[1:]))+(255,)]>5]
        assert len(used)>=3,(e['id'],pi,used)
        print('PASS narrow rendering:',e['id'],'palette',pi,'indices',used)
        if e['id'] in ('idempotent','euclid-lemma'):img.convert('RGB').save(e['id']+('-dark' if pi else '')+'-preview.png')
