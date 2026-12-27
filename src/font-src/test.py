from ctypes import *
from pathlib import Path
from fontTools.ttLib import TTFont
import sys
path=Path(sys.argv[1] if len(sys.argv)>1 else 'ProofMono-v06.ttf').resolve()
hb=CDLL('libharfbuzz.so.0')
def bind(name,restype,*args):
 f=getattr(hb,name); f.restype=restype; f.argtypes=args; return f
blob_create=bind('hb_blob_create_from_file_or_fail',c_void_p,c_char_p)
face_create=bind('hb_face_create',c_void_p,c_void_p,c_uint)
font_create=bind('hb_font_create',c_void_p,c_void_p)
font_funcs=bind('hb_ot_font_set_funcs',None,c_void_p)
buffer_create=bind('hb_buffer_create',c_void_p)
add=bind('hb_buffer_add_utf8',None,c_void_p,c_char_p,c_int,c_uint,c_int)
guess=bind('hb_buffer_guess_segment_properties',None,c_void_p)
shape=bind('hb_shape',None,c_void_p,c_void_p,c_void_p,c_uint)
class Info(Structure): _fields_=[('codepoint',c_uint),('mask',c_uint),('cluster',c_uint),('var1',c_uint),('var2',c_uint)]
class Pos(Structure): _fields_=[('x_advance',c_int),('y_advance',c_int),('x_offset',c_int),('y_offset',c_int),('var',c_uint)]
infos=bind('hb_buffer_get_glyph_infos',POINTER(Info),c_void_p,POINTER(c_uint)); positions=bind('hb_buffer_get_glyph_positions',POINTER(Pos),c_void_p,POINTER(c_uint)); destroy=bind('hb_buffer_destroy',None,c_void_p)
blob=blob_create(str(path).encode()); face=face_create(blob,0); font=font_create(face);font_funcs(font)
f=TTFont(path); order=f.getGlyphOrder(); cmap=f.getBestCmap()
class Feature(Structure): _fields_=[('tag',c_uint),('value',c_uint),('start',c_uint),('end',c_uint)]
feature_from_string=bind('hb_feature_from_string',c_int,c_char_p,c_int,POINTER(Feature))
def inspect(s,features=()):
 b=buffer_create(); ss=s.encode();add(b,ss,len(ss),0,len(ss));guess(b);fs=(Feature*len(features))();
 for i,spec in enumerate(features):assert feature_from_string(spec.encode(),-1,byref(fs[i]))
 shape(font,b,fs if features else None,len(features));count=c_uint();a=infos(b,byref(count));p=positions(b,byref(count)); out=[(order[a[i].codepoint],a[i].cluster,p[i].x_advance) for i in range(count.value)];destroy(b);return out
from collections import Counter
def colors(s,features=()):
    out=inspect(s,features);return Counter(int(n.rsplit('.c',1)[1]) for n,_,_ in out if '.pm.c' in n)
cases=[
 ('If P, then Q.',{0,5}),('if P',{0}),('then Q',{5}),
 ('Thus P; hence Q.',{5}),('Conversely, either case gives P and Q.',{1}),
 ('This proves P (D5, D6, R6, R7a, R7b, R13). □',{5,6}),
 ('Let x be arbitrary. There exists y such that P.',{2}),
 ('gift candy theory elsewhere',set()),('Suppose for contradiction P, a contradiction.',{0,4}),
 ('D5x R7ab AR7a',set()),('To prove P, it suffices to show Q.',{3}),
 ('By definition, we obtain P.',{6}),('Base case. Induction step.',{1}),
 ('By the induction hypothesis, P.',{6}),('If and only if',{0}),
 ('Set A is a subset of B.',set()),('Choose a witness.',{2}),
 ('Since P, Q because R.',{6}),('Suppose P.',{0}),('By linearity, P.',{6}),
 ('and both on the other hand for every for each for all we obtain we have',set()),
 ('In both cases, P.',{1}),('If and only if',{0}),('We have P. We obtain Q.',set()),
 ('Let p be prime and let a, b.',{2}),('Either P or Q.',{1}),
 ('p ∣ a',set()),('v₁ λₙ aᵢ',set()),
 ('Since T(0) = 0, we have 0 ∈ ker T.',{6}),
]
for s,expected in cases:
    got=colors(s);assert set(got)==expected,(s,got,expected)
    adv=sum(x[2] for x in inspect(s));orig=sum(f['hmtx'][cmap.get(ord(ch),'.notdef')][0] for ch in s);assert adv==orig,(s,adv,orig)
    print('PASS',repr(s),sorted(got))
assert colors('If P, then Q.',['calt=0'])=={}
print('PASS feature disabled')
for cue,role in [('Since',6),('because',6),('Suppose',0),('Thus',5),('and',None),('both',None),('on the other hand',None),('for every',None),('for each',None),('for all',None),('we obtain',None),('we have',None),('to prove',3),('to show',3),('it suffices',3),('for contradiction',4),('contradiction',None),('□',None),('■',None),('∎',None)]:
    # Isolated markers must match every nonspace character or none.
    shaped=inspect(cue); actual=[int(n.rsplit('.c',1)[1]) if '.pm.c' in n else None for n,_,_ in shaped]
    assert all(r==role for r in actual),(cue,actual,role)
print('PASS exact cue colors and uncolored false positives')
sample='Suppose for contradiction that P. □ ■ ∎'
for glyph,cluster,advance in inspect(sample):
    if '.c' in glyph:
        role=int(glyph.rsplit('.c',1)[1])
        assert (role==0 and cluster<7) or (role==4 and 8<=cluster<25),(glyph,cluster)
print('PASS split assumption and qualifier; end marks uncolored')
base=TTFont(path.parent.parent/'font-src'/'DejaVuSansMono.ttf') if (path.parent.parent/'font-src'/'DejaVuSansMono.ttf').exists() else TTFont(Path(__file__).parent/'DejaVuSansMono.ttf')
for c in '₀₁₂ₙᵢ':
    old=base['glyf'][base.getBestCmap()[ord(c)]]; new=f['glyf'][cmap[ord(c)]]
    assert new.yMax-new.yMin > (old.yMax-old.yMin)*1.15
    assert f['hmtx'][cmap[ord(c)]][0]==base['hmtx'][base.getBestCmap()[ord(c)]][0]
print('PASS larger subscript outlines, fixed advance')
assert [x.FeatureTag for x in f['GSUB'].table.FeatureList.FeatureRecord]==['calt']
print('PASS structure-only font; no pair matching feature.')
