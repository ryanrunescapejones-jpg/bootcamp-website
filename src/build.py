"""Builds the public site into ../site from template.html, icons.json, scene.png and the fonts in this folder,
with the clan figures that fetch.py saved in ../data/wom.json.
Run from any folder: python3 src/build.py (needs Pillow)."""
import json,base64,io,random,re,struct,os,shutil,html
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import wom,event_text
E=json.load(open('../data/events.json')) if os.path.exists('../data/events.json') else None
D=json.load(open('../data/wom.json'));esc=html.escape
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
STATS=''.join(f'<div class="cell"><div>{img(i,2)}<span><dt class="rs">{l}</dt><dd class="rs {c}">{v}</dd></span></div></div>' for i,l,v,c in[(i,l,*wom.stack(D[k])) for i,l,k in[('buildersBoots','Members','members'),('skillsIcon','Total XP','exp'),('antiqueLamp','Efficient hours played','ehp'),('combatIcon','Efficient hours bossed','ehb')]]),
DATE=wom.day(wom.local(D['fetched'])))
row=lambda a,v,c='y',i='':f'<li>{i}<span class="nm rs">{esc(a)}</span><span class="rs {c}">{v}</span></li>'
PHOTOS=[('nightmare','The gang at Nightmare'),('gwd','Big GWD Sesh'),('inferno','WhyteLotus Inferno!'),('fashionscape','Fashionscape Competition'),('hueycoatl','Hueycoatl Mass'),('hardest-boss',"OSRS's Hardest Boss"),('woodcutting','99 Woodcutting Party!')]
def photo(n,c):
    w,h=Image.open(f'photos/{n}-small.webp').size
    return f'<figure style="--r:{w/h:.3f}"><a href="photos/{n}.webp"><img class="photo" src="photos/{n}-small.webp" width="{w}" height="{h}" alt="{esc(c)}" loading="lazy"></a><figcaption>{esc(c)}</figcaption></figure>'
counts=[(D.get('discordMembers'),'Discord members'),(D['members'],'Clan members')]
R(COUNTS=''.join(f'<div><dt class="rs">{l}</dt><dd class="rs">{n:,}</dd></div>' for n,l in counts if n))
R(PHOTOS=''.join(photo(*x) for x in PHOTOS))
# What the page's script needs to draw the event and competition cards and the What's On strip, already escaped.
script=lambda x:json.dumps(x).replace('</','<\\/')
def discord_event(e):
    facts,opening,details=event_text.read(e.get('description',e.get('text','')))
    # Events held outside Discord's voice channels have a location field of their own.
    if e.get('location') and not any(x.startswith('Location:') for x in facts):
        facts.append('Location: '+e['location'])
    short=re.sub(r'\s*\(every [^)]*\)$','',e['title'],flags=re.I)
    return dict(anchor='event-'+e['id'],title=esc(e['title']),headline=esc(short),facts=[esc(x) for x in facts],opening=esc(opening),details=esc(details),
        repeats=e['repeats'],start=e['start'],end=e['end'],live=e['live'],url=f"https://discord.com/events/{e['guild']}/{e['id']}")
def contest(e):
    title,kind=wom.event(e)
    return dict(anchor=f"competition-{e['id']}",title=esc(title),kind=esc(kind),headline=esc(f'{title} {kind}' if kind.endswith('of the Week') else title),
        start=e['start'],end=e['end'],icon=img(wom.icon(e['metric'],e['kind'],ic),2),url=f"https://wiseoldman.net/competitions/{e['id']}")
L=D['lastBoss'];none='<li><span class="nm rs">Nothing yet this month</span></li>'
R(LASTBOSS=f'''<div class="ev" style="margin-bottom:14px"><li style="list-style:none">{img(wom.icon(L['metric'],'boss',ic),2)}<div><h3>{esc(wom.name(L['metric']))}</h3><p>{wom.span(L['start'],L['end'])}. The clan logged {L['total']:,} kills.</p></div></li></div><ul class="rows">{''.join(row(p['name'],f"{p['gained']:,} kills") for p in L['top'])}</ul><a class="link rs" href="https://wiseoldman.net/competitions/{L['id']}">See the full results</a>''' if L else '<p>The first boss week results will show here.</p>',
GATHER=script(E and [discord_event(e) for e in E]),
EVENTS=script([contest(e) for e in D['events'][:4]]),
EHB=''.join(row(p['name'],f"{p['gained']:,.1f} hours") for p in D['ehbGains']) or none,
XP=''.join(row(p['name'],f"{p['gained']/1e6:,.1f}M",'g' if p['gained']>=1e7 else 'w') for p in D['xpGains']) or none,
ACH=''.join(f'<li class="rs"><span><b>{esc(a["name"])}</b> {esc(wom.achievement(a["title"]))}</span><time datetime="{wom.local(a["date"]):%Y-%m-%d}">{wom.day(wom.local(a["date"]),False)}</time></li>' for a in D['achievements']),
RANKS=''.join(f'<div><h3>{h}</h3><p>{p}</p><span class="guess">To confirm: what these ranks mean</span><ul class="rows">'+''.join(row(wom.name(x['role']),f"{x['count']:,}",'y',img(wom.rank_icon(x['role'],ic),2)) for x in D['roles'] if r(x['role']))+'</ul></div>' for h,p,r in[
('Clan staff','Run the clan, its events and its Discord.',lambda n:n in wom.STAFF),
('Member ranks','Climb from Squire as you progress.',lambda n:n not in wom.STAFF+wom.SPECIAL)]))
assert '@@' not in t
# Public copy for hosting: no "To confirm" notes or unconfirmed rank descriptions.
p=re.sub(r'<p>[^<]*</p><span class="guess">[^<]*</span>','',t)
p=re.sub(r'<meta name="claude:search".*?>\n','',p)
desc="Bootcamp is a friendly Old School RuneScape PvM clan. Free 1-on-1 help, beginner raids and bosses, and weekly events for every experience level."
url='https://bootcamp.10boot.com/'
# Visit counts at https://10boot.goatcounter.com. 10boot.com shares the account, so the paths here start with the host name.
p=p.replace('</body>',"""<script>window.goatcounter={path:p=>location.host+p}</script>
<script data-goatcounter="https://10boot.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script></body>""")
p=p.replace('<title>Bootcamp clan homepage</title>',f"""<title>Bootcamp - Old School RuneScape PvM clan</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}"><link rel="icon" href="/favicon.png" type="image/png">
<meta property="og:type" content="website"><meta property="og:title" content="Bootcamp - Old School RuneScape PvM clan"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{url}social.png"><meta name="twitter:card" content="summary_large_image">""")
assert 'class="guess"' not in p and 'claude:' not in p
os.makedirs('../site',exist_ok=True);open('../site/index.html','w').write(p)
b=Image.open(io.BytesIO(base64.b64decode(ic['buildersBoots']))).convert('RGBA');f=Image.new('RGBA',(32,32));f.paste(b,((32-b.width)//2,(32-b.height)//2));f.resize((96,96),0).save('../site/favicon.png')
shutil.copy('social.png','../site/social.png');shutil.copytree('photos','../site/photos',dirs_exist_ok=True)
print('Built site/index.html,',len(p),'bytes')
