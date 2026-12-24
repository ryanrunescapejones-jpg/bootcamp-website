"""Builds woff2 web fonts from the RuneStar/fonts pixel data (CC0 1.0, https://github.com/RuneStar/fonts).
Usage: make_fonts.py <path to data/RuneScape> <output dir>"""
import json,sys,collections
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
S=64
def outlines(px,w,ox,oy):
    on={(i%w,-(i//w)) for i,p in enumerate(px) if p==1}
    nxt=collections.defaultdict(list)
    for x,y in on:                       # clockwise edges, filled area on the right
        if (x,y+1) not in on:nxt[x,y+1].append((x+1,y+1))
        if (x+1,y) not in on:nxt[x+1,y+1].append((x+1,y))
        if (x,y-1) not in on:nxt[x+1,y].append((x,y))
        if (x-1,y) not in on:nxt[x,y].append((x,y+1))
    while nxt:
        a=next(iter(nxt));p=[a];d=None;c=a
        while True:
            o=nxt[c]
            if len(o)>1 and d:            # corners that only touch: turn right to keep shapes apart
                o.sort(key=lambda n:(n[0]-c[0],n[1]-c[1])!=(d[1],-d[0]))
            n=o.pop(0)
            if not o:del nxt[c]
            d=(n[0]-c[0],n[1]-c[1]);c=n
            if c==a:break
            p.append(c)
        q=[b for z,b,e in zip(p[-1:]+p[:-1],p,p[1:]+p[:1]) if (b[0]-z[0])*(e[1]-b[1])!=(b[1]-z[1])*(e[0]-b[0])]
        yield [((x+ox)*S,(y+oy)*S) for x,y in q]
def build(src,out,name,upem):
    d=json.load(open(src));gl={};cm={};mt={}
    for g in d['glyphs']:
        cp=g['codePoint'];n='space' if cp==32 else f'u{cp:04X}'
        if n in gl:continue
        pen=TTGlyphPen(None)
        for c in outlines(g['pixels'],g['width'] or 1,g['leftBearing'],d['ascent']-g['topBearing']-1):
            pen.moveTo(c[0]);[pen.lineTo(p) for p in c[1:]];pen.closePath()
        gl[n]=pen.glyph();cm[cp]=n;mt[n]=(g['advance']*S,g['leftBearing']*S)
    gl={'.notdef':TTGlyphPen(None).glyph(),**gl};mt['.notdef']=(mt['space'][0],0);cm.setdefault(160,'space')
    f=FontBuilder(upem*S,isTTF=True);f.setupGlyphOrder(list(gl));f.setupCharacterMap(cm);f.setupGlyf(gl);f.setupHorizontalMetrics(mt)
    a,b=d['maxAscent']*S,-d['maxDescent']*S
    f.setupHorizontalHeader(ascent=a,descent=b);f.setupOS2(sTypoAscender=a,sTypoDescender=b,usWinAscent=a,usWinDescent=-b);f.setupPost()
    f.setupNameTable({'familyName':name,'styleName':'Regular'});f.font.flavor='woff2';f.save(out)
    print(name,upem,d['ascent'],d['maxAscent'],d['maxDescent'],len(gl))
i,o=sys.argv[1:]
build(i+'/RuneScape-Plain-12.json',o+'/plain12.woff2','RS Plain 12',16)
build(i+'/RuneScape-Bold-12.json',o+'/bold12.woff2','RS Bold 12',16)
build(i+'/RuneScape-Quill.json',o+'/quill.woff2','RS Quill',32)
