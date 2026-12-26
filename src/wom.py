"""Turns the saved Wise Old Man figures into the words and icon names that build.py puts on the page."""
import re
from datetime import datetime
from zoneinfo import ZoneInfo
# A metric that is missing here still works: it gets the plain combat or skills icon.
BOSS_ICONS=dict(
    abyssal_sire='abyssalOrphan',alchemical_hydra='ikkleHydraSerpentine',amoxliatl='moxi',araxxor='nid',
    artio='callistoCub',barrows_chests='dharoksHelm',brutus='beef',bryophyta='bryophytasEssence',
    callisto='callistoCub',calvarion='vetionJr',cerberus='hellpuppy',chambers_of_xeric='olmlet',
    chambers_of_xeric_challenge_mode='olmlet',chaos_elemental='petChaosElemental',commander_zilyana='petZilyana',corporeal_beast='petDarkCore',
    crazy_archaeologist='fedora',dagannoth_prime='petDagannothPrime',dagannoth_rex='petDagannothRex',dagannoth_supreme='petDagannothSupreme',
    doom_of_mokhaiotl='dom',duke_sucellus='baron',general_graardor='petGeneralGraardor',giant_mole='babyMole',
    grotesque_guardians='noon',hespori='bottomlessCompostBucket',kalphite_queen='kalphitePrincess',king_black_dragon='princeBlackDragon',
    kraken='petKraken',kreearra='petKreearra',kril_tsutsaroth='petKrilTsutsaroth',lunar_chests='eclipseMoonHelm',
    mimic='mimic',nex='nexling',nightmare='littleNightmare',obor='hillGiantClub',
    phantom_muspah='muphinMelee',phosanis_nightmare='littleNightmare',sarachnis='sraracha',scorpia='scorpiasOffspring',
    scurrius='scurry',shellbane_gryphon='gryphonFeather',skotizo='skotos',sol_heredit='smolHeredit',
    spindel='venenatisSpiderling',tempoross='tinyTempor',the_corrupted_gauntlet='corruptedYoungllef',the_gauntlet='youngllef',
    the_hueycoatl='huberte',the_leviathan='lilviathan',the_royal_titans='twinflameStaff',the_whisperer='wisp',
    theatre_of_blood='lilZik',theatre_of_blood_hard_mode='lilZik',thermonuclear_smoke_devil='petSmokeDevil',tombs_of_amascut='tumekensGuardian',
    tombs_of_amascut_expert='tumekensGuardian',tzkal_zuk='jalNibRek',tztok_jad='tzrekJad',vardorvis='butch',
    venenatis='venenatisSpiderling',vetion='vetionJr',vorkath='vorki',wintertodt='phoenix',
    yama='yami',zalcano='smolcano',zulrah='petSnakeling',)
NAMES=dict(kril_tsutsaroth="K'ril Tsutsaroth",kreearra="Kree'arra",vetion="Vet'ion",calvarion="Calvar'ion",phosanis_nightmare="Phosani's Nightmare",
    tzkal_zuk='TzKal-Zuk',tztok_jad='TzTok-Jad',the_corrupted_gauntlet='Corrupted Gauntlet',overall='Total XP',ehp='Efficient hours played',ehb='Efficient hours bossed')
STAFF=['owner','deputy_owner','general','officer','coordinator']
# Temporary ranks given out for fun, left off the page.
SPECIAL=['magician','kitten','gnome_child','iron','beast','competitor']

def name(metric):return NAMES.get(metric) or re.sub(r'(?<=\w )(Of|The)\b',lambda m:m[0].lower(),metric.replace('_',' ').title())
def icon(metric,kind,icons):
    n=BOSS_ICONS.get(metric) or metric.replace('runecrafting','runecraft')+'Icon'
    return n if n in icons else 'combatIcon' if kind=='boss' else 'skillsIcon'
def rank_icon(role,icons):
    n='clanIcon'+role.replace('_',' ').title().replace(' ','')
    return n if n in icons else 'skillsIcon'
def local(s):return datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(ZoneInfo('Europe/London'))
def day(d,year=True):return f'{d.day} {d:%B %Y}' if year else f'{d.day} {d:%b}'
def span(a,b):
    a,b=local(a),local(b)
    return (str(a.day) if (a.year,a.month)==(b.year,b.month) else f'{a.day} {a:%B}' if a.year==b.year else day(a))+' to '+day(b)
def stack(n):
    """The game's own way to shorten a stack: yellow, then white from 100K, then green from 10M."""
    n=int(n);return (f'{n//10**6:,}M','g') if n>=10**7 else (f'{n//1000:,}K','w') if n>=10**5 else (f'{n:,}','y')
def event(e):
    """Heading and line below it. Weekly events are named after their boss or skill, others keep their own title."""
    if e['kind'] in('boss','skill') and re.search(r'\b[bs]otw\b|of the week',e['title'],re.I):return name(e['metric']),e['kind'].title()+' of the Week'
    return e['title'],name(e['metric'])
def achievement(title):
    big=lambda s:re.sub(r'^(\d+)k\b',lambda m:f'{int(m[1])*1000:,}',s)
    if m:=re.fullmatch(r'(\S+) Overall Exp\.?',title):return f'reached {m[1]} total XP.'
    if m:=re.fullmatch(r'Base (\d+) Stats',title):return f'reached base {m[1]} stats.'
    if m:=re.fullmatch(r'(\S+) Collections Logged',title):return f'logged {big(m[1])} collections.'
    if m:=re.fullmatch(r'(\S+) Clue Scrolls \((\w+)\)',title):return f"completed {big(m[1])} {'' if m[2]=='All' else m[2].lower()+' '}clue scrolls."
    if re.fullmatch(r'\S+ .+ kills',title):return f'reached {big(title)}.'
    if m:=re.fullmatch(r'(\d+m) (.+?)(?: Exp\.?)?',title):return f'reached {m[1]} {m[2]} XP.'
    if re.match(r'\d',title):return f'reached {big(title)}.'
    return f'earned {title}.'
