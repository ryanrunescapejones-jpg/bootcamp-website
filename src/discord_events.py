"""Saves the Discord server's scheduled events to ../data/events.json, which build.py reads.
Needs a bot in the server and its token in the environment as DISCORD_BOT_TOKEN. The bot only reads: it sees
events in channels its roles can open, and events held elsewhere. If Discord fails, the last good copy stays."""
import json,os,re,urllib.request
from datetime import datetime,timedelta,timezone
API='https://discord.com/api/v10'
INVITE='3hx3jBcs7Z'
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data','events.json')

def get(path,token=None):
    headers={'User-Agent':'DiscordBot (https://bootcamp.10boot.com, 1.0)'}
    if token:headers['Authorization']='Bot '+token
    with urllib.request.urlopen(urllib.request.Request(API+path,headers=headers),timeout=30) as r:return json.load(r)

def plain(s,limit=220):
    """Discord text without its markup, mentions and custom emoji, cut at a word."""
    s=re.sub(r'<a?:\w+:\d+>|<[@#][!&]?\d+>|<t:\d+(:\w)?>','',s or '')
    s=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',s);s=re.sub(r'(?m)^(#{1,3}|-#|>+|[-*])\s+','',s);s=re.sub(r'\*+|~~|\|\||`+|__','',s)
    lines=[' '.join(l.split()) for l in s.splitlines() if l.strip()]
    s=' '.join(l if l[-1] in '.,:;!?' or l is lines[-1] else l+'.' for l in lines)
    return s if len(s)<=limit else s[:limit].rsplit(' ',1)[0].rstrip('.,;:!')+'…'

def repeats(rule):
    if not rule:return None
    unit=['year','month','week','day'][rule['frequency']];n=rule.get('interval') or 1
    if unit=='day' and rule.get('by_weekday'):return 'Several days a week'
    return f'Every {unit}' if n==1 else f'Every {n} {unit}s'

def upcoming(e,now):
    """Start and end of the event, moved to its next date if a daily or weekly one still carries a past date."""
    a=datetime.fromisoformat(e['scheduled_start_time']);b=e.get('scheduled_end_time');b=datetime.fromisoformat(b) if b else None
    length=(b-a) if b else timedelta(hours=2);rule=e.get('recurrence_rule');start=a
    if rule and e['status']==1 and a+length<now and rule['frequency'] in(2,3):
        n=rule.get('interval') or 1;days=rule.get('by_weekday') or []
        for d in range(1,800):
            start=a+timedelta(days=d)
            fits=d%(7*n)==0 if rule['frequency']==2 else (start.weekday() in days if days else d%n==0)
            if fits and start+length>=now:break
    return start,start+(b-a) if b else None

def collect(token,now):
    guild=get('/invites/'+INVITE)['guild']['id']
    # A public server answers bots that aren't in it with an empty list, so make sure that this one is a member.
    me=get('/users/@me',token)['id'];roles=len(get(f'/guilds/{guild}/members/{me}',token)['roles'])
    found=[e for e in get(f'/guilds/{guild}/scheduled-events',token) if e['status'] in(1,2)]
    if not found:print(f'Discord shows no upcoming events. The bot has {roles} roles, its own included. Without the verified role it misses events in member channels.')
    names={}
    if any(e.get('channel_id') for e in found):
        try:names={c['id']:c['name'] for c in get(f'/guilds/{guild}/channels',token)}
        except OSError as x:print('Could not read channel names:',x)
    out=[]
    for e in found:
        a,b=upcoming(e,now)
        out.append({'id':e['id'],'guild':guild,'title':plain(e['name'],100),'text':plain(e.get('description')),
            'start':a.isoformat(),'end':b.isoformat() if b else None,'live':e['status']==2,'repeats':repeats(e.get('recurrence_rule')),
            'place':plain((e.get('entity_metadata') or {}).get('location') or (names.get(e.get('channel_id')) and f"{names[e['channel_id']]} voice channel"),80)})
    return sorted(out,key=lambda e:e['start'])

def main():
    token=os.environ.get('DISCORD_BOT_TOKEN','').strip()
    if not token:return print('No bot token (repository secret BOT), so no Discord events')
    try:events=collect(token,datetime.now(timezone.utc))
    except (OSError,ValueError,KeyError,TypeError,IndexError) as e:
        why={401:'the bot token is wrong or was reset',403:'the bot is not in the server',404:'the bot is not in the server'}.get(getattr(e,'code',None),repr(e))
        return print(f'::warning::Discord events not read, keeping the last good ones: {why}')
    with open(OUT+'.tmp','w') as f:json.dump(events,f,indent=1,ensure_ascii=False);f.write('\n')
    os.replace(OUT+'.tmp',OUT)
    print('Saved',len(events),'Discord events')

if __name__=='__main__':main()
