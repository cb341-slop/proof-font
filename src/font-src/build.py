"""Proof Mono v0.6: local proof-structure highlighting, no pair matching."""
from pathlib import Path
import argparse, copy, unicodedata
from fontTools.ttLib import TTFont
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

PALETTES = [
    ['#4652BD','#905C00','#487516','#82529D','#B33A58','#00758B','#6A6A6A'],
    ['#A7B0FF','#F1BD6A','#A3CC79','#D6A4EE','#FF99AD','#66D5E9','#B7B7B7'],
]
ROLES = [
    ('Givens / assumptions', ['if','assume','suppose','given','if and only if','iff']),
    ('Cases / logical alternatives', ['either','or','neither','nor','conversely','either case','in either case','in both cases','in each case','in the first case','in the second case','in the second','first case','second case','case 1','case 2','case 3','base case','induction step','by cases','otherwise','we proceed by induction','we proceed by cases']),
    ('Object introduction / construction', ['let','fix','be arbitrary','arbitrary','there exists','there exist','choose','take','such that','define']),
    ('Goals / backward reasoning', ['to show','to prove','it suffices','it is enough','we must show','we must prove','we need to show','we need to prove','our goal is','it remains to show','it remains to prove']),
    ('Assumption qualifier', ['for contradiction']),
    ('Deductions / conclusions', ['then','thus','hence','therefore','consequently','so','proving','this proves','proves','give equality','it follows that','we conclude','as required','by induction','this establishes','this shows','we have shown','applying','multiplying by']),
    ('Justifications / references', ['since','because','by hypothesis','by assumption','by the induction hypothesis','induction hypothesis','by definition','by linearity','by extensionality',"by Bézout's identity"]),
]
def build(source, target):
    f=TTFont(source); cmap=f.getBestCmap(); order=f.getGlyphOrder().copy(); glyf=f['glyf']; hmtx=f['hmtx']
    for tag in ('GSUB','GPOS','GDEF','DSIG','FFTM'):
        if tag in f: del f[tag]
    # Scale subscript outlines about the horizontal center, preserving the original cell width.
    gs=f.getGlyphSet()
    for n in dict.fromkeys(g for u,g in cmap.items() if 'SUBSCRIPT' in unicodedata.name(chr(u),'') and unicodedata.category(chr(u))[0] in 'LN'):
        advance,_=hmtx[n]; rec=DecomposingRecordingPen(gs); gs[n].draw(rec)
        pen=TTGlyphPen(None)
        rec.replay(TransformPen(pen,(1.18,0,0,1.18,-0.09*advance,-110)))
        glyph=pen.glyph(); glyf[n]=glyph; glyph.recalcBounds(glyf)
        hmtx[n]=(advance,glyph.xMin)
    colors={}; chars_by_role={}
    for i,(_,phrases) in enumerate(ROLES):
        chars={c for p in phrases for c in p+p.upper()}
        if i==6: chars.update('DR0123456789abc')
        chars_by_role[i]=sorted({cmap[ord(c)] for c in chars if ord(c) in cmap})
    for i,chars in chars_by_role.items():
        for n in chars:
            new=f'{n}.pm.c{i}'
            glyf[new]=copy.deepcopy(glyf[n]);hmtx[new]=hmtx[n];order.append(new);colors[new]=[(n,i)]
    f.setGlyphOrder(order)
    def cls(items):return '['+' '.join(dict.fromkeys(items))+']'
    word=[g for u,g in cmap.items() if chr(u).isalnum() or unicodedata.category(chr(u)).startswith('M') or chr(u)=='_']
    wordset=set(word)
    word+=[n for n,entries in colors.items() if entries[0][0] in wordset]
    fea=['languagesystem DFLT dflt;','languagesystem latn dflt;','@WORD = '+cls(word)+';']
    for i,chars in chars_by_role.items():
        fea += [f'@ROLE{i} = {cls(chars)};',f'@PAINT{i} = {cls([f"{c}.pm.c{i}" for c in chars])};',f'lookup Color{i} {{ sub @ROLE{i} by @PAINT{i}; }} Color{i};']
    fea+=['lookup Structure {']
    patterns=[(phrase,c) for c,(_,ps) in enumerate(ROLES) for phrase in ps]
    for phrase,c in sorted(patterns,key=lambda v:(-len(v[0]),v[0])):
        for spelling in dict.fromkeys([phrase,phrase[0].upper()+phrase[1:],phrase.upper()]):
            chars=[cmap[ord(x)] for x in spelling];marked=' '.join(g+"'" for g in chars)
            actions=' '.join(g+"' lookup Color"+str(c) for g in chars)
            fea+=['ignore sub @WORD '+marked+', '+marked+' @WORD;','sub '+actions+';']
    # Document-specific references such as R7a or D5, not arbitrary alphanumeric identifiers.
    for length in [2,1]:
        for suffix in [True,False]:
            atoms=['[D R]']+['[zero one two three four five six seven eight nine]']*length+(['[a b c]'] if suffix else [])
            marked=' '.join(g+"'" for g in atoms);actions=' '.join(g+"' lookup Color6" for g in atoms)
            fea+=['ignore sub @WORD '+marked+', '+marked+' @WORD;','sub '+actions+';']
    fea+=['} Structure;','feature calt { lookup Structure; } calt;']
    feature='\n'.join(fea);target.with_suffix('.fea').write_text(feature)
    addOpenTypeFeaturesFromString(f,feature)
    f['COLR']=buildCOLR(colors,version=0,glyphMap=f.getReverseGlyphMap())
    def rgba(s):return tuple(int(s[j:j+2],16)/255 for j in (1,3,5))+(1.,)
    f['CPAL']=buildCPAL([[rgba(s) for s in palette] for palette in PALETTES],paletteTypes=[1,2])
    for rec in f['name'].names:
        names={1:'Proof Mono',2:'Regular',3:'Proof Mono 0.6',4:'Proof Mono Regular',5:'Version 0.6',6:'ProofMono-Regular',16:'Proof Mono',17:'Regular',21:'Proof Mono',22:'Regular'}
        if rec.nameID in names:rec.string=names[rec.nameID].encode(rec.getEncoding())
    f['head'].fontRevision=0.6
    f.save(target)
    print(f'Built {len(order)} glyphs, {len(colors)} colored letter variants.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--base',type=Path,default=Path('DejaVuSansMono.ttf'));p.add_argument('--out',type=Path,default=Path('ProofMono-v06.ttf'));a=p.parse_args();build(a.base,a.out)
