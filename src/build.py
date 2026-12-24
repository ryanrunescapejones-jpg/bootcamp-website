"""Builds the public site into ../site from template.html, icons.json, scene.png and the fonts in this folder.
Run from any folder: python3 src/build.py (needs Pillow)."""
import json,base64,io,random,struct,os,shutil
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
ic=json.load(open('icons.json'));random.seed(14142)
def img(n,s,alt=''):
    w,h=struct.unpack('>II',base64.b64decode(ic[n][:64])[16:24]);return f'<img src="data:image/png;base64,{ic[n]}" width="{w*s}" height="{h*s}" alt="{alt}">'
def uri(im):
    b=io.BytesIO();im.save(b,'PNG');return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
hx=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5))
def noise(cols,wt,n=64):
    im=Image.new('RGB',(n,n));px=[hx(c) for c in cols]
    im.putdata(random.choices(px,wt,k=n*n));return im
def frame(rings,stud,fill=None):
    n=21;im=Image.new('RGBA',(n,n),(0,0,0,0))
    for y in range(n):
        for x in range(n):
            d=min(x,y,n-1-x,n-1-y)
            if d<7:
                r=rings[d];dark=(x>n-1-7 and n-1-x==d) or (y>n-1-7 and n-1-y==d)
                im.putpixel((x,y),hx(r[1] if dark else r[0])+(255,))
    for cx in(3,n-4):
        for cy in(3,n-4):
            for dx in(-1,0,1):
                for dy in(-1,0,1):im.putpixel((cx+dx,cy+dy),hx(stud[0] if dx+dy<0 else stud[1])+(255,))
    return im
I='#000001'
t=open('template.html').read()
R=lambda **k:[globals().__setitem__('t',t.replace(f'@@{a}@@',b)) for a,b in k.items()]
F=lambda n:base64.b64encode(open(n,'rb').read()).decode()
R(PLAIN=F('plain12.woff2'),BOLD=F('bold12.woff2'),QUILL=F('quill.woff2'),LOGO=img('buildersBoots',1),I1=img('bookOfKnowledge',2),I2=img('fireCape',2),I3=img('coins10000',2),I4=img('cheerEmoteIcon',2),SCENE=uri(Image.open('scene.png')),
STONE=uri(noise(['#494034','#483e33','#463d32'],[45,42,13])),PARCH=uri(noise(['#cbba95','#c8b791','#cdbd9a'],[60,22,18])),
FRAME=uri(frame([(I,I),('#857658','#5d5241'),('#6b5f4b','#4d4436'),('#5d5241','#3f382c'),('#4d4436','#5d5241'),('#2b251c','#6b5f4b'),(I,I)],('#c9a44c','#7d6126'))),
PFRAME=uri(frame([(I,I),('#a08c62','#7a693f'),('#8d7b55','#6b5b36'),('#6b5b36','#8d7b55'),('#54462a','#a08c62'),('#b5a37a','#b5a37a'),('#c0ae88','#c0ae88')],('#6b5b36','#3d321c'))),
TIERS=''.join(f'<li class="rs">{img(n.lower()+"Scimitar",3)}{n}</li>' for n in 'Bronze Iron Steel Black White Mithril Adamant Rune Dragon'.split()),
STATS=''.join(f'<div class="cell"><div>{img(i,2)}<span><dt class="rs">{l}</dt><dd class="rs {c}">{v}</dd></span></div></div>' for i,l,v,c in[('buildersBoots','Members','489','y'),('skillsIcon','Total XP','67,900M','g'),('antiqueLamp','Efficient hours played','181K','w'),('combatIcon','Efficient hours bossed','61,192','y')]),
KRIL=img('petKrilTsutsaroth',2),SLAY=img('slayerIcon',2),CG=img('corruptedYoungllef',2),
INV=''.join(f'<li class="cell rs"><b class="rs">{v}</b><i>{img(i,3)}</i>{n}</li>' for n,v,i in[('Kraken',335,'petKraken'),('Vorkath',248,'vorki'),('Zulrah',218,'petSnakeling'),('Brutus',209,'beef'),('Vardorvis',143,'butch'),('Duke Sucellus',139,'baron')]))
row=lambda a,v,c='y',i='':f'<li>{i}<span class="nm rs">{a}</span><span class="rs {c}">{v}</span></li>'
R(KC=''.join(row(a,f'{b} kills') for a,b in[('NomoBoxx',538),('Strong Kid',426),('proclutch210',195),('Wh1t3nite67',116),('toi t',115)]),
EHB=''.join(row(a,b+' hours') for a,b in[('Sir Inerror','90.5'),('dironedcrab','70.8'),('Omni Kaiser','62.9'),('RazeIsDumb','58.9')]),
XP=''.join(row(a,b,'g') for a,b in[('Sir Inerror','31.5M'),('Quirke','30.8M'),('RazeIsDumb','25.0M'),('Omni Kaiser','23.6M')]),
ACH=''.join(f'<li class="rs"><span><b>{a}</b> {b}</span><time datetime="2026-12-{d}">{d} Dec</time></li>' for a,b,d in[('Rement','reached 200m total XP.',23),('Zxguy5000','reached base 90 stats.',22),('Remi Rose','reached 99 Construction.',22),('Dota4life','logged 500 collections.',21),('Slowd','reached 100m total XP.',21),('RazeIsDumb','reached 1,000 Alchemical Hydra kills.',21),('Pooleu','reached 500 Araxxor kills.',20),('abyssx','reached 500 Kraken kills.',20),('Sir Inerror','reached 100m total XP.',20),('Pellenelle','completed 1,000 clue scrolls.',20)]),
RANKS=''.join(f'<div><h3>{h}</h3><p>{p}</p><span class="guess">To confirm: what these ranks mean</span><ul class="rows">'+''.join(row(n,c,'y',img('clanIcon'+n.replace(' ',''),2)) for n,c in r)+'</ul></div>' for h,p,r in[
('Clan staff','Run the clan, its events and its Discord.',[('Owner',1),('Deputy Owner',3),('General',2),('Officer',7),('Coordinator',2)]),
('Special ranks','Given for a particular role or event.',[('Magician',1),('Kitten',1),('Gnome Child',2),('Iron',12),('Beast',1),('Competitor',1)]),
('Member ranks','Climb from Squire as you progress.',[('Knight',1),('Expert',1),('Inquisitor',6),('Ninja',15),('Striker',47),('Duellist',208),('Squire',178)])]))
assert '@@' not in t
# Public copy for hosting: no "To confirm" notes or unconfirmed rank descriptions.
import re,os
p=re.sub(r'<p>[^<]*</p><span class="guess">[^<]*</span>','',t)
p=re.sub(r'<meta name="claude:search".*?>\n','',p)
desc="Bootcamp is a friendly Old School RuneScape PvM clan. Free 1-on-1 help, beginner raids and bosses, and weekly events for every experience level."
url='https://bootcamp.10boot.com/'
p=p.replace('<title>Bootcamp clan homepage</title>',f"""<title>Bootcamp - Old School RuneScape PvM clan</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}"><link rel="icon" href="/favicon.png" type="image/png">
<meta property="og:type" content="website"><meta property="og:title" content="Bootcamp - Old School RuneScape PvM clan"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{url}social.png"><meta name="twitter:card" content="summary_large_image">""")
assert 'To confirm' not in p and 'claude' not in p.lower()
os.makedirs('../site',exist_ok=True);open('../site/index.html','w').write(p)
b=Image.open(io.BytesIO(base64.b64decode(ic['buildersBoots']))).convert('RGBA');f=Image.new('RGBA',(32,32));f.paste(b,((32-b.width)//2,(32-b.height)//2));f.resize((96,96),0).save('../site/favicon.png')
shutil.copy('social.png','../site/social.png')
print('Built site/index.html,',len(p),'bytes')
