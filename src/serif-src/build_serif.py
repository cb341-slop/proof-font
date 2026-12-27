"""Build Proof Serif from STIX Two Text and STIX Two Math. Shared v0.6 vocabulary."""
from pathlib import Path
import sys, copy, json, unicodedata
from collections import defaultdict
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.ttLib.tables import otTables
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'font-src'))
from build import PALETTES,ROLES

def build():
    f=instantiateVariableFont(TTFont(HERE/'STIXTwoText-Variable.ttf'),{'wght':400},inplace=False)
    math=TTFont(HERE/'STIXTwoMath-Regular.ttf')
    assert f['head'].unitsPerEm==math['head'].unitsPerEm
    order=f.getGlyphOrder().copy(); cmap=f.getBestCmap().copy(); mg=math.getBestCmap()
    glyf=f['glyf']; hmtx=f['hmtx']; mgs=math.getGlyphSet(); gs=f.getGlyphSet()
    imported=[]
    def outline(source,glyph,transform=(1,0,0,1,0,0)):
        rec=DecomposingRecordingPen(source); source[glyph].draw(rec)
        p=TTGlyphPen(None); rec.replay(TransformPen(p,transform))
        return p.glyph()
    def add(u,glyph,advance):
        name=f'proof.math.{u:05X}';glyf[name]=glyph;glyph.recalcBounds(glyf)
        hmtx[name]=(round(advance),getattr(glyph,'xMin',0));order.append(name);cmap[u]=name;imported.append(u)
        for st in f['cmap'].tables:
            if st.isUnicode() and (u<=0xffff or st.format in (12,13)):st.cmap[u]=name
    for u,gn in sorted(mg.items()):
        # Extend the text face with mathematical operators, arrows, symbols and alphabet glyphs.
        if u in cmap: continue
        if (0x2100<=u<=0x22ff or 0x2300<=u<=0x23ff or 0x25a0<=u<=0x25ff or 0x27c0<=u<=0x2bff or 0x1d400<=u<=0x1d7ff):
            add(u,outline(mgs,gn),math['hmtx'][gn][0])
    # STIX Two has no Unicode letter subscripts i/n; derive matching outlines from Roman letters.
    for u,c in [(0x1d62,'i'),(0x2099,'n')]:
        if u not in cmap:
            g=cmap[ord(c)];add(u,outline(gs,g,(.72,0,0,.72,0,-125)),hmtx[g][0]*.72)
    # Numeric subscript outlines use existing STIX shapes; enlarge 12% without changing advances.
    for u,g in list(cmap.items()):
        if 0x2080<=u<=0x2089:
            advance=hmtx[g][0]; glyph=outline(gs,g,(1.12,0,0,1.12,-.06*advance,-15))
            glyf[g]=glyph; glyph.recalcBounds(glyf);hmtx[g]=(advance,glyph.xMin)
    f.setGlyphOrder(order); order=order.copy()
    # Build color glyph copies, maintaining each proportional width.
    colors={}; chars_by_role={}; aliases=defaultdict(list)
    for i,(_,phrases) in enumerate(ROLES):
        chars={c for p in phrases for c in p+p.upper()}
        if i==6:chars.update('DR0123456789abc')
        chars_by_role[i]=sorted({cmap[ord(c)] for c in chars if ord(c) in cmap})
    for i,chars in chars_by_role.items():
        for n in chars:
            new=f'{n}.proof.c{i}';glyf[new]=copy.deepcopy(glyf[n]);hmtx[new]=hmtx[n]
            order.append(new);colors[new]=[(n,i)];aliases[n].append(new)
    # Restore standard f ligatures after contextual annotation.
    ligatures=[]
    for sequence in ('ffi','ffl','ffb','ffh','ffj','ffk','ff','fi','fl','fb','fh','fj','fk'):
        bases=[cmap[ord(c)] for c in sequence]; lig='_'.join(bases)
        if lig not in order: continue
        ligatures.append((bases,lig))
        for i,chars in chars_by_role.items():
            if all(c in chars for c in bases):
                new=f'{lig}.proof.c{i}'
                glyf[new]=copy.deepcopy(glyf[lig]);hmtx[new]=hmtx[lig]
                order.append(new);colors[new]=[(lig,i)];aliases[lig].append(new)
                ligatures.append(([f'{c}.proof.c{i}' for c in bases],new))
    f.setGlyphOrder(order); gid={g:i for i,g in enumerate(order)}
    def variants(g):return [g]+aliases[g]
    # Preserve STIX GPOS pair positioning for colored glyphs as well as ordinary ones.
    for lookup in f['GPOS'].table.LookupList.Lookup:
        for st in lookup.SubTable:
            if lookup.LookupType==2:
                if st.Format==1:
                    sets={}
                    for g,ps in zip(st.Coverage.glyphs,st.PairSet):
                        rows={}
                        for row in ps.PairValueRecord:
                            for gg in variants(row.SecondGlyph):
                                r=copy.deepcopy(row);r.SecondGlyph=gg;rows[gg]=r
                        p=copy.deepcopy(ps);p.PairValueRecord=[rows[k] for k in sorted(rows,key=gid.get)];p.PairValueCount=len(rows)
                        for gg in variants(g):sets[gg]=p
                    st.Coverage.glyphs=sorted(sets,key=gid.get);st.PairSet=[sets[g] for g in st.Coverage.glyphs];st.PairSetCount=len(st.PairSet)
                elif st.Format==2:
                    st.Coverage.glyphs=sorted({gg for g in st.Coverage.glyphs for gg in variants(g)},key=gid.get)
                    for cls in [st.ClassDef1,st.ClassDef2]:
                        for g,v in list(cls.classDefs.items()):
                            for gg in aliases[g]:cls.classDefs[gg]=v
            elif lookup.LookupType==4:
                bases={gg:row for g,row in zip(st.BaseCoverage.glyphs,st.BaseArray.BaseRecord) for gg in variants(g)}
                st.BaseCoverage.glyphs=sorted(bases,key=gid.get)
                st.BaseArray.BaseRecord=[bases[g] for g in st.BaseCoverage.glyphs];st.BaseArray.BaseCount=len(bases)
    for key in ('GlyphClassDef','MarkAttachClassDef'):
        cls=getattr(f['GDEF'].table,key,None)
        if cls:
            for g,v in list(cls.classDefs.items()):
                for gg in aliases[g]:cls.classDefs[gg]=v
    # Keep GPOS/GDEF; replace original substitution system with deterministic calt and f ligatures.
    for tag in ('GSUB','DSIG','STAT'):
        if tag in f:del f[tag]
    def cls(items):return '['+' '.join(dict.fromkeys(items))+']'
    word=[g for u,g in cmap.items() if chr(u).isalnum() or unicodedata.category(chr(u)).startswith('M') or chr(u)=='_']
    wordset=set(word);word+=[n for n,entries in colors.items() if entries[0][0] in wordset]
    fea=['languagesystem DFLT dflt;','languagesystem latn dflt;','@WORD = '+cls(word)+';']
    for i,chars in chars_by_role.items():
        fea += [f'@ROLE{i} = {cls(chars)};',f'@PAINT{i} = {cls([f"{c}.proof.c{i}" for c in chars])};',f'lookup Color{i} {{ sub @ROLE{i} by @PAINT{i}; }} Color{i};']
    fea+=['lookup Structure {']
    patterns=[(phrase,c) for c,(_,ps) in enumerate(ROLES) for phrase in ps]
    for phrase,c in sorted(patterns,key=lambda v:(-len(v[0]),v[0])):
        for spelling in dict.fromkeys([phrase,phrase[0].upper()+phrase[1:],phrase.upper()]):
            chars=[cmap[ord(x)] for x in spelling];marked=' '.join(g+"'" for g in chars)
            actions=' '.join(g+"' lookup Color"+str(c) for g in chars)
            fea+=['ignore sub @WORD '+marked+', '+marked+' @WORD;','sub '+actions+';']
    refchars=cls([cmap[ord(x)] for x in 'DR']);digits=cls([cmap[ord(x)] for x in '0123456789']);suffixes=cls([cmap[ord(x)] for x in 'abc'])
    for length in [2,1]:
        for suffix in [True,False]:
            atoms=[refchars]+[digits]*length+([suffixes] if suffix else [])
            marked=' '.join(g+"'" for g in atoms);actions=' '.join(g+"' lookup Color6" for g in atoms)
            fea+=['ignore sub @WORD '+marked+', '+marked+' @WORD;','sub '+actions+';']
    fea+=['} Structure;','feature calt { lookup Structure; } calt;']
    fea+=['lookup CommonLigatures {']
    for bases,lig in sorted(ligatures,key=lambda seq:-len(seq[0])):
        fea.append('sub '+' '.join(bases)+' by '+lig+';')
    fea+=['} CommonLigatures;','feature liga { lookup CommonLigatures; } liga;']
    feature='\n'.join(fea);(HERE/'ProofSerif.fea').write_text(feature)
    addOpenTypeFeaturesFromString(f,feature,tables=['GSUB'])
    f['COLR']=buildCOLR(colors,version=0,glyphMap=f.getReverseGlyphMap())
    def rgba(s):return tuple(int(s[j:j+2],16)/255 for j in (1,3,5))+(1.,)
    f['CPAL']=buildCPAL([[rgba(s) for s in palette] for palette in PALETTES],paletteTypes=[1,2])
    # New family name; retain original attribution/license name records.
    names={1:'Proof Serif',2:'Regular',3:'Proof Serif 0.3',4:'Proof Serif Regular',5:'Version 0.3',6:'ProofSerif-Regular',16:'Proof Serif',17:'Regular',21:'Proof Serif',22:'Regular'}
    for rec in f['name'].names:
        if rec.nameID in names:rec.string=names[rec.nameID].encode(rec.getEncoding())
    f['head'].fontRevision=.3;f['post'].isFixedPitch=0
    target=HERE/'ProofSerif-v03.ttf';f.save(target)
    print(f'Built {len(order)} glyphs ({len(imported)} imported or derived symbols), {len(colors)} color variants.')
    return target
if __name__=='__main__':build()
