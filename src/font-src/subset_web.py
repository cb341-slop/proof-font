"""Build WOFF2 webfonts retaining English/European prose, Greek and common math ranges."""
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
import sys
# Preserve all characters used in proofs, mathematical operators and alphabets.
RANGES=[(0x20,0x24f),(0x300,0x36f),(0x370,0x3ff),(0x1d00,0x1dff),(0x1e00,0x1eff),(0x2000,0x23ff),(0x25a0,0x25ff),(0x2700,0x2bff),(0x1d400,0x1d7ff)]
def build(src,out):
    f=TTFont(src)
    points={u for u in f.getBestCmap() if any(a<=u<=b for a,b in RANGES)}
    opt=subset.Options();opt.layout_features=['*'];opt.name_IDs=['*'];opt.name_languages=['*']
    opt.retain_gids=False;opt.glyph_names=True
    sub=subset.Subsetter(options=opt);sub.populate(unicodes=points);sub.subset(f)
    f.flavor='woff2';f.save(out)
    print(Path(src).name,Path(src).stat().st_size,'bytes →',Path(out).name,Path(out).stat().st_size,'bytes;',len(f.getGlyphOrder()),'glyphs')
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
