"""Saves the clan's Wise Old Man figures to ../data/wom.json, which build.py reads.
Run from any folder: python3 src/fetch.py. The file is only replaced when every request worked and the
figures look right, so a failed run leaves the last good copy in place."""
import json,os,time,urllib.parse,urllib.request
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
GROUP=14142
API='https://api.wiseoldman.net/v2'
INVITE='https://discord.com/api/v10/invites/3hx3jBcs7Z?with_counts=true'
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data','wom.json')

def get(path,tries=4):
    req=urllib.request.Request(API+path,headers={'User-Agent':'bootcamp-website','Accept':'application/json'})
    for n in range(tries):
        try:
            with urllib.request.urlopen(req,timeout=60) as r:return json.load(r)
        except (OSError,ValueError) as e:
            if n==tries-1:raise SystemExit(f'Wise Old Man request failed, keeping the last good data: {path}: {e}')
            time.sleep(15*2**n)

def discord_members(old):
    """Discord's own approximate count, read from the public invite. The clan figures don't depend on it,
    so if Discord fails the last good count stays."""
    try:
        with urllib.request.urlopen(urllib.request.Request(INVITE,headers={'User-Agent':'bootcamp-website'}),timeout=30) as r:
            count=json.load(r)['approximate_member_count']
        if isinstance(count,int) and count>0:return count
        print('Discord sent no member count, keeping the last one')
    except (OSError,ValueError,KeyError,TypeError) as e:print('Discord request failed, keeping the last member count:',e)
    return (old or {}).get('discordMembers')

def when(s):return datetime.fromisoformat(s.replace('Z','+00:00'))

def gains(metric):
    rows=[(m['player']['displayName'],m['data']['gained']) for m in get(f'/groups/{GROUP}/gained?metric={metric}&period=month&limit=4')]
    return [{'name':n,'gained':g} for n,g in sorted(rows,key=lambda r:-r[1])[:4] if g>0]

RAIDS=['chambers_of_xeric','chambers_of_xeric_challenge_mode','theatre_of_blood','theatre_of_blood_hard_mode','tombs_of_amascut','tombs_of_amascut_expert']
def raids(now):
    """Raids members finished since the 1st of the month, UK time. Three members finishing one together counts as three."""
    first=now.astimezone(ZoneInfo('Europe/London')).replace(day=1,hour=0,minute=0,second=0,microsecond=0)
    zulu=lambda d:d.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    span=urllib.parse.urlencode({'startDate':zulu(first),'endDate':zulu(now)})
    return {'month':f'{first:%Y-%m}','done':sum(max(0,m['data']['gained']) for r in RAIDS for m in get(f'/groups/{GROUP}/gained?metric={r}&{span}'))}

def standings(contest,places):
    rows=[(p['player']['displayName'],p['progress']['gained']) for p in get(f"/competitions/{contest['id']}")['participations']]
    return {**contest,'total':sum(g for _,g in rows),'top':[{'name':n,'gained':g} for n,g in sorted(rows,key=lambda r:-r[1])[:places] if g>0]}

def collect(now):
    group=get(f'/groups/{GROUP}');stats=get(f'/groups/{GROUP}/statistics')
    average=stats['averageStats']['data'];players=[m['player'] for m in group['memberships']]
    kind=lambda metric:next((k[:-1] if k=='skills' else 'boss' for k in('skills','bosses') if metric in average[k]),'other')
    roles={}
    for m in group['memberships']:
        if m['role']:roles[m['role']]=roles.get(m['role'],0)+1
    order={r['role']:r['index'] for r in group['roleOrders']}
    contests=[{'id':c['id'],'title':c['title'],'metric':c['metric'],'kind':kind(c['metric']),'start':c['startsAt'],'end':c['endsAt']}
              for c in get(f'/groups/{GROUP}/competitions') if c.get('visible',True)]
    last=max((c for c in contests if c['kind']=='boss' and when(c['end'])<=now),key=lambda c:when(c['end']),default=None)
    race=min((c for c in contests if when(c['start'])<=now<when(c['end'])),key=lambda c:when(c['end']),default=None)
    return {
        'fetched':now.isoformat(timespec='seconds'),
        'members':len(players),'exp':sum(p['exp'] for p in players),'ehp':sum(p['ehp'] for p in players),'ehb':sum(p['ehb'] for p in players),
        'roles':[{'role':r,'count':n} for r,n in sorted(roles.items(),key=lambda x:order.get(x[0],len(order)))],
        'events':sorted((c for c in contests if when(c['end'])>now),key=lambda c:when(c['start'])),
        'lastBoss':last and standings(last,5),'race':race and {**standings(race,10),'at':now.isoformat(timespec='seconds')},
        'raids':raids(now),'ehbRecords':[{'name':r['player']['displayName'],'value':r['value']} for r in get(f'/groups/{GROUP}/records?metric=ehb&period=week&limit=5')][:5],
        'bosses':list(average['bosses']),'skills':list(average['skills']),'ehbGains':gains('ehb'),'xpGains':gains('overall'),
        # Achievements dated 1970 are ones Wise Old Man can't date.
        'achievements':[{'name':a['player']['displayName'],'title':a['name'],'date':a['createdAt']}
                        for a in get(f'/groups/{GROUP}/achievements?limit=20') if when(a['createdAt']).year>2000][:10]}

def check(new,old):
    for k in('members','exp','ehp','ehb','roles'):
        if not new[k]:raise SystemExit(f'Wise Old Man sent no {k}, keeping the last good data')
    if old and new['members']<old['members']/2:
        raise SystemExit(f"Wise Old Man lists {new['members']} members, down from {old['members']}, keeping the last good data")

if __name__=='__main__':
    old=json.load(open(OUT)) if os.path.exists(OUT) else None
    try:new=collect(datetime.now(timezone.utc))
    except (KeyError,TypeError,AttributeError) as e:raise SystemExit(f'Wise Old Man changed its data format, keeping the last good data: {e!r}')
    check(new,old)
    new['discordMembers']=discord_members(old)
    with open(OUT+'.tmp','w') as f:json.dump(new,f,indent=1,ensure_ascii=False);f.write('\n')
    os.replace(OUT+'.tmp',OUT)
    print('Saved',new['members'],'members,',len(new['events']),'events,',len(new['achievements']),'achievements,',new['discordMembers'],'on Discord')
