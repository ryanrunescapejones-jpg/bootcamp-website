"""Builds the public site into ../site: the pages in pages/ inside layout.html, with style.css, the scripts,
icons.json, scene.png and the fonts in this folder, and the clan figures that fetch.py saved in ../data/wom.json.
Run from any folder: python3 src/build.py (needs Pillow)."""
import json,base64,calendar,hashlib,io,random,re,struct,os,shutil,html
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import wom,event_text,switcher,construction,counter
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
def fill(s,**k):
    for a,v in k.items():s=s.replace(f'@@{a}@@',v)
    assert '@@' not in s,re.findall('@@[^@]*@@',s)
    return s
rd=lambda p:open(p,encoding='utf-8').read()
F=lambda n:base64.b64encode(open(n,'rb').read()).decode()
OUT='../site';shutil.rmtree(OUT,ignore_errors=True);os.makedirs(OUT+'/assets')
def write(p,s):
    p=f'{OUT}/{p}';os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(s if isinstance(s,bytes) else s.encode())
def asset(name,s):
    # The address changes with the content, so browsers never mix a new page with an old file.
    write('assets/'+name,s);return f'/assets/{name}?{hashlib.sha256(s.encode()).hexdigest()[:10]}'
CSS=asset('site.css',fill(rd('style.css')+switcher.CSS+construction.CSS,PLAIN=F('plain12.woff2'),BOLD=F('bold12.woff2'),QUILL=F('quill.woff2'),SCENE=uri(Image.open('scene.png')),
STONE=uri(noise(['#494034','#483e33','#463d32'],[45,42,13])),PARCH=uri(noise(['#cbba95','#c8b791','#cdbd9a'],[60,22,18])),
FRAME=uri(frame([(I,I),('#857658','#5d5241'),('#6b5f4b','#4d4436'),('#5d5241','#3f382c'),('#4d4436','#5d5241'),('#2b251c','#6b5f4b'),(I,I)],('#c9a44c','#7d6126'))),
PFRAME=uri(frame([(I,I),('#a08c62','#7a693f'),('#8d7b55','#6b5b36'),('#6b5b36','#8d7b55'),('#54462a','#a08c62'),('#b5a37a','#b5a37a'),('#c0ae88','#c0ae88')],('#6b5b36','#3d321c')))))
SITE=asset('site.js',rd('site.js')+switcher.JS)
MINE=asset('my-bootcamp.js','\n'.join([rd('finder/bosses.js'),rd('finder/pick.js'),rd('my-bootcamp.js')]))
row=lambda a,v,c='y',i='':f'<li>{i}<span class="nm rs">{esc(a)}</span><span class="rs {c}">{v}</span></li>'
PHOTOS=[('nightmare','The gang at Nightmare'),('gwd','Big GWD Sesh'),('inferno','WhyteLotus Inferno!'),('fashionscape','Fashionscape Competition'),('hueycoatl','Hueycoatl Mass'),('hardest-boss',"OSRS's Hardest Boss"),('woodcutting','99 Woodcutting Party!')]
def photo(n,c):
    w,h=Image.open(f'photos/{n}-small.webp').size
    return f'<figure style="--r:{w/h:.3f}"><a href="photos/{n}.webp"><img class="photo" src="photos/{n}-small.webp" width="{w}" height="{h}" alt="{esc(c)}" loading="lazy"></a><figcaption>{esc(c)}</figcaption></figure>'
counts=[(D.get('discordMembers'),'Discord members'),(D['members'],'Clan members')]
# What the pages' scripts need to draw the event and competition cards and the What's On strip, already escaped.
script=lambda x:json.dumps(x).replace('</','<\\/')
def discord_event(e):
    facts,opening,details=event_text.read(e.get('description',e.get('text','')))
    # Events held outside Discord's voice channels have a location field of their own.
    if e.get('location') and not any(x.startswith('Location:') for x in facts):
        facts.append('Location: '+e['location'])
    short=re.sub(r'\s*\(every [^)]*\)$','',e['title'],flags=re.I)
    return dict(anchor='event-'+e['id'],title=esc(e['title']),headline=esc(short),facts=[esc(x) for x in facts],opening=esc(opening),details=esc(details),
        repeats=e['repeats'],start=e['start'],end=e['end'],live=e['live'],url=f"https://discord.com/events/{e['guild']}/{e['id']}")
def headline(e):
    title,kind=wom.event(e);return f'{title} {kind}' if kind.endswith('of the Week') else title
def contest(e):
    title,kind=wom.event(e)
    return dict(id=e['id'],anchor=f"competition-{e['id']}",title=esc(title),kind=esc(kind),headline=esc(headline(e)),
        start=e['start'],end=e['end'],icon=img(wom.icon(e['metric'],e['kind'],ic),2),url=f"https://wiseoldman.net/competitions/{e['id']}")
L=D['lastBoss'];none='<li><span class="nm rs">Nothing yet this month</span></li>'
LASTBOSS=f'''<div class="ev" style="margin-bottom:14px"><li style="list-style:none">{img(wom.icon(L['metric'],'boss',ic),2)}<div><h3>{esc(wom.name(L['metric']))}</h3><p>{wom.span(L['start'],L['end'])}. The clan logged {L['total']:,} kills.</p></div></li></div><ul class="rows">{''.join(row(p['name'],f"{p['gained']:,} kills") for p in L['top'])}</ul><a class="link rs" href="https://wiseoldman.net/competitions/{L['id']}">See the full results</a>''' if L else '<p>The first boss week results will show here.</p>'
upcoming='<div class="panel" id="competitions"><h2 class="title">Upcoming competitions</h2><div class="body"><ul class="ev" id="ev"></ul></div></div>'
lastweek=f'<div class="panel"><h2 class="title">Last boss week</h2><div class="body">{LASTBOSS}</div></div>'
# The race: the competition that is on, with its top 10. The page adds the visitor's own row when it knows their name.
race=D.get('race')
if race and not race['top']:race=None
if race:
    race=dict(race,title=headline(race),unit='KC' if race['kind']=='boss' else 'XP')
    COMPS=f'<section class="two" id="race"><div class="panel" id="competition-{race["id"]}"><h2 class="title">{esc(race["title"])}</h2><div class="body" id="racebody"></div></div><div class="stack2">{upcoming}{lastweek}</div></section>'
    RACELINK=f'<a class="rs" href="#race">Follow <span class="n">{esc(race["title"])}</span></a>'
else:COMPS,RACELINK=f'<section class="two">{upcoming}{lastweek}</section>','<a class="rs" href="#competitions">View <span class="n">Competitions</span></a>'
# The clan goal. fetch.py counts from the 1st of the month, so it starts again by itself.
GOAL=2500
def goal(r):
    y,m=map(int,r['month'].split('-'));month=calendar.month_name;done=r['done']
    return f'''<div class="panel" id="goal"><h2 class="title">Clan goal</h2><div class="body"><div class="goal">{img('olmlet',2)}<div><h3><span class="num">{GOAL:,}</span> raids in {month[m]}</h3><p>Every CoX, ToB and ToA counts. A new count starts on 1 {month[m%12+1]}.</p></div></div>
<div class="meter big" role="img" aria-label="{done:,} of {GOAL:,}"><i style="width:{min(100,done/GOAL*100):.1f}%"></i></div><p class="split"><span class="rs y">{done:,}</span><span class="rs w">{GOAL:,}</span></p></div></div>'''
counts=[(D.get('discordMembers'),'Discord members'),(D['members'],'Clan members')]
join=fill(rd('pages/join.html'),I1=img('bookOfKnowledge',2),I2=img('fireCape',2),I3=img('coins10000',2),I4=img('cheerEmoteIcon',2),PHOTOS=''.join(photo(*x) for x in PHOTOS),
COUNTS=''.join(f'<div><dt class="rs">{l}</dt><dd class="rs">{n:,}</dd></div>' for n,l in counts if n),
STATS=''.join(f'<div class="cell"><div>{img(i,2)}<span><dt class="rs">{l}</dt><dd class="rs {c}">{v}</dd></span></div></div>' for i,l,v,c in[(i,l,*wom.stack(D[k])) for i,l,k in[('buildersBoots','Members','members'),('skillsIcon','Total XP','exp'),('antiqueLamp','Efficient hours played','ehp'),('combatIcon','Efficient hours bossed','ehb')]]))
hub=fill(rd('pages/clan-hub.html'),RACELINK=RACELINK,COMPETITIONS=COMPS,GOAL=goal(D['raids']),
RECORDS=''.join(row(p['name'],f"{p['value']:,.1f} hours") for p in D['ehbRecords']),DATE=wom.day(wom.local(D['fetched'])),
EHB=''.join(row(p['name'],f"{p['gained']:,.1f} hours") for p in D['ehbGains']) or none,
XP=''.join(row(p['name'],f"{p['gained']/1e6:,.1f}M",'g' if p['gained']>=1e7 else 'w') for p in D['xpGains']) or none,
ACH=''.join(f'<li class="rs"><span><b>{esc(a["name"])}</b> {esc(wom.achievement(a["title"]))}</span><time datetime="{wom.local(a["date"]):%Y-%m-%d}">{wom.day(wom.local(a["date"]),False)}</time></li>' for a in D['achievements']),
RANKS=''.join(f'<div><h3>{h}</h3><ul class="rows">'+''.join(row(wom.name(x['role']),f"{x['count']:,}",'y',img(wom.rank_icon(x['role'],ic),2)) for x in D['roles'] if r(x['role']))+'</ul></div>' for h,r in[
('Clan staff',lambda n:n in wom.STAFF),
('Member ranks',lambda n:n not in wom.STAFF+wom.SPECIAL)]))
# Icons My Bootcamp picks by Wise Old Man's own names.
png=lambda n:base64.b64decode(ic[n])
names={}
for m in D['bosses']:write(f'assets/icons/{m}.png',png(wom.icon(m,'boss',ic)));names[m]=wom.name(m)
for m in D['skills']:write(f'assets/icons/{m}.png',png('skillsIcon' if m=='overall' else wom.icon(m,'skill',ic)));names[m]=wom.name(m)
ranks=[x['role'] for x in D['roles']]
for r in ranks:write(f'assets/ranks/{r}.png',png(wom.rank_icon(r,ic)))
shutil.copytree('finder/sprites',OUT+'/assets/bosses')
base=dict(events=E and [discord_event(e) for e in E],contests=[contest(e) for e in D['events'][:4]],race=race)
PAGES=[('','Join',join,'Bootcamp - Old School RuneScape PvM clan','Bootcamp is a friendly Old School RuneScape PvM clan. Free 1-on-1 help, beginner raids and bosses, and weekly events for every experience level.',{},''),
('clan-hub/','Clan Hub',hub,'Clan Hub - Bootcamp','Upcoming events, competitions, recent achievements and ranks for the Bootcamp clan in Old School RuneScape.',{},''),
('my-bootcamp/','My Bootcamp',rd('pages/my-bootcamp.html'),'My Bootcamp','Enter your Old School RuneScape username to see your gains, your next milestones and what to fight next.',dict(names=names,ranks=ranks),f'<script src="{MINE}"></script>')]
SITE_URL='https://bootcamp.10boot.com/'
# GitHub shows 404.html for any address that doesn't exist. It isn't in the menu or the sitemap.
MISSING=('404.html','',rd('pages/404.html'),'Page not found - Bootcamp','That page does not exist.',{},'')
for path,label,body,title,desc,extra,more in PAGES+[MISSING]:
    nav=''.join(f'<li><a class="rs" href="/{p[0]}"{" aria-current=page" if p[0]==path else ""}>{p[1]}</a></li>' for p in PAGES)
    write(path if path.endswith('.html') else path+'index.html',fill(rd('layout.html'),TAPE=construction.HTML,BRAND=switcher.html('Bootcamp',img('buildersBoots',1)+'<b class="rs">Bootcamp</b>'),TITLE=title,DESC=desc,URL=SITE_URL+path,INDEX=f'<link rel="canonical" href="{SITE_URL}{path}">' if label else '<meta name="robots" content="noindex">',COUNTER=counter.HTML,PRIVACY=counter.FOOTER,CSS=CSS,NAV=nav,PAGE=body,
        SCRIPTS=f'<script>const DATA={script(dict(base,**extra))}</script>\n<script src="{SITE}"></script>{more}'))
write('robots.txt',f'User-agent: *\nDisallow:\nSitemap: {SITE_URL}sitemap.xml\n')
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{SITE_URL}{p[0]}</loc></url>' for p in PAGES)+'</urlset>\n')
b=Image.open(io.BytesIO(base64.b64decode(ic['buildersBoots']))).convert('RGBA');f=Image.new('RGBA',(32,32));f.paste(b,((32-b.width)//2,(32-b.height)//2));f.resize((96,96),0).save('../site/favicon.png')
shutil.copy('social.png','../site/social.png');shutil.copytree('photos','../site/photos',dirs_exist_ok=True)
print('Built',len(PAGES),'pages')
