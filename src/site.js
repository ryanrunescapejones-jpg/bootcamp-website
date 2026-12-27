// Shared by every page: the menu, events, competitions and the What's On strip. build.py puts DATA in the page before this.
const {race:RACE,names:NAMES}=DATA;
const $=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';'),n0=n=>Math.round(n).toLocaleString('en-GB');
// The player looked up on My Bootcamp, remembered on this device only.
const store={get(){try{return JSON.parse(localStorage.getItem('bootcamp:me'))}catch{return null}},set(v){try{v?localStorage.setItem('bootcamp:me',JSON.stringify(v)):localStorage.removeItem('bootcamp:me')}catch{}}};
const now=Date.now(),H=36e5,f=(d,o)=>new Intl.DateTimeFormat('en-GB',o).format(d),w={weekday:'short',day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'};
const soon=(a,p='Starts in ',h=Math.ceil((a-now)/H))=>h<48?`${p}${h} hour${h>1?'s':''}`:`${p}${Math.round(h/24)} days`;

// Before there were three pages, everything was on the front page. Old links to a section now on the Clan Hub go there.
if(location.pathname==='/'&&/^#(events|competitions|members|ranks|(event|competition)-\d+)$/.test(location.hash))location.replace('/clan-hub/'+location.hash);

const bar=document.querySelector('.bar'),burger=bar.querySelector('.burger'),menu=o=>{bar.classList.toggle('open',o);burger.setAttribute('aria-expanded',o)};
document.addEventListener('click',e=>menu(burger.contains(e.target)&&!bar.classList.contains('open')));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&bar.classList.contains('open')){menu(false);burger.focus()}});

/* events and competitions */
const events=(DATA.events||[]).map(e=>{const a=new Date(e.start),b=e.end?new Date(e.end):new Date(+a+2*H);return{...e,a,b,on:e.live||now>=a&&now<b}}).filter(e=>e.on||e.a>now).slice(0,6);
const contests=DATA.contests.map(e=>{const a=new Date(e.start),b=new Date(e.end);return{...e,a,b,over:now>=b,on:now>=a&&now<b}});
const eventCard=(e,id)=>`<li class="cell"${id?` id="${e.anchor}"`:''}><span class="day rs">${f(e.a,{weekday:'short'})}<b class="rs">${e.a.getDate()}</b>${f(e.a,{month:'short'})}</span><div style="display:block"><h3>${e.title}</h3>${e.facts.map(x=>`<p>${x}</p>`).join('')}${e.opening?`<p>${e.opening}</p>`:''}${e.repeats?`<p class="note" style="margin-top:4px">${e.repeats}</p>`:''}${id&&e.details?`<details class="more"><summary class="rs">Details</summary><p>${e.details}</p></details>`:''}</div><span class="when"><span class="rs" style="color:${e.on?'#0dc10d':'#ffff00'}">${e.on?'On now':soon(e.a)}</span><p>${f(e.a,{hour:'2-digit',minute:'2-digit'})}, your time</p><a class="link rs" href="${e.url}">View in Discord</a></span></li>`;
const noEvents=`<li class="cell" style="display:block"><h3>${DATA.events?'No events booked right now':'See what\'s coming up'}</h3><p>${DATA.events?'New events are':'Our group events are'} announced in our Discord.</p><a class="link rs" href="https://discord.com/invite/3hx3jBcs7Z">Join our Discord</a></li>`;
if($('gather'))$('gather').innerHTML=events.map(e=>eventCard(e,1)).join('')||noEvents;
if($('nextone'))$('nextone').innerHTML=events[0]?eventCard(events[0]):noEvents;
// The one in the race panel isn't listed twice.
if($('ev'))$('ev').innerHTML=contests.filter(e=>!e.over&&e.id!==RACE?.id).map(e=>`<li class="cell" id="${e.anchor}">${e.icon}<div style="display:block"><h3>${e.title}</h3><p>${e.kind}</p><p>${f(e.a,w)} to ${f(e.b,w)}, your time</p><p class="rs" style="color:${e.on?'#0dc10d':'#ffff00'};margin-top:8px">${e.on?'On now':soon(e.a)}</p><a class="link rs" href="${e.url}">Competition page</a></div></li>`).join('')||'<li class="cell"><div style="display:block;grid-column:1/-1"><h3>No competitions booked yet</h3><p>New ones are announced in our Discord.</p></div></li>';

/* the competition race. `me` adds the remembered player's own row */
function drawRace(me){
  const a=new Date(RACE.start),b=new Date(RACE.end),on=now>=a&&now<b;
  // the player's own figure is newer than the saved standings, so it's put in before they are ranked
  const is=p=>me&&p.name.toLowerCase()===me.name.toLowerCase(),list=[...RACE.top.filter(p=>!is(p)),...(me&&(RACE.top.some(is)||me.gained>RACE.top.at(-1).gained)?[me]:[])].sort((a,b)=>b.gained-a.gained).slice(0,10).map((p,i)=>({...p,rank:i+1}));
  const top=list[0].gained,row=(p,you)=>`<li${you?' class="you"':''}><span class="rs w">${p.rank}</span><span class="nm rs">${esc(p.name)}</span><span class="rs y">${n0(p.gained)}</span><div class="meter"><i style="width:${Math.max(1,p.gained/top*100)}%"></i></div></li>`;
  $('racebody').innerHTML=`<div class="sum"><span class="rs ${on?'live':'w'}">${on?soon(b,'Ends in '):'Finished'}</span><span class="rs w">Clan total ${n0(RACE.total)} ${RACE.unit}</span></div><ul class="rows race">${list.map(p=>row(p,is(p))).join('')}${me&&!list.some(is)?row(me,1):''}</ul>
<p class="note">Standings from ${f(new Date(RACE.at),w)}.${me?'':' <a href="/my-bootcamp/">Enter your username</a> to see where you are.'}</p><a class="link rs" href="https://wiseoldman.net/competitions/${RACE.id}">See the full standings</a>`;
}
const known=store.get();
if($('racebody')){const r=known?.race;drawRace(r?.id===RACE.id&&r.gained>0?{name:known.name,...r}:null)}
if($('minelink')&&known)$('minelink').innerHTML=`Continue as <span class="n">${esc(known.name)}</span>`;
// The cards are made here, so a link straight to one has to be followed again.
if(location.hash.length>1)document.getElementById(location.hash.slice(1))?.scrollIntoView();

// What's On: a list that scrolls itself. It stays a normal scrolling list, so swiping and tabbing work too.
const heads=[...events,...contests.filter(e=>!e.over)].sort((x,y)=>y.on-x.on||x.a-y.a);
if($('run')&&heads.length){
const run=$('run'),hold=$('hold'),still=matchMedia('(prefers-reduced-motion:reduce)'),list=document.createElement('ul');
list.innerHTML=heads.map(e=>`<li><a class="rs" href="/clan-hub/#${e.anchor}">${e.headline}: <span${e.on?' class="on"':''}>${e.on?'on now':f(e.a,w)}</span></a></li>`).join('');
run.append(list);$('whats-on').hidden=false;
let off=false,over=false,touch=false,pos=0,last=0;
const setup=()=>{while(run.children.length>1)run.lastChild.remove();hold.hidden=still.matches;run.scrollLeft=pos=0;
if(!still.matches){const copy=list.cloneNode(true);copy.setAttribute('aria-hidden','true');copy.inert=true;copy.querySelectorAll('a').forEach(a=>a.tabIndex=-1);run.append(copy)}};
const step=t=>{const dt=Math.min(t-last,100);last=t;
if(!still.matches){if(off||over||touch||run.querySelector(':focus-visible'))pos=run.scrollLeft;
else{pos+=dt*.04;const one=list.offsetWidth;if(pos>=one)pos-=one;run.scrollLeft=pos}}
requestAnimationFrame(step)};
run.addEventListener('focusin',e=>{if(e.target.matches('a:focus-visible'))run.scrollLeft+=e.target.getBoundingClientRect().left-run.getBoundingClientRect().left-8});
run.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse')over=true});run.addEventListener('pointerleave',()=>over=false);
let wait;run.addEventListener('touchstart',()=>{clearTimeout(wait);touch=true},{passive:true});for(const n of['touchend','touchcancel'])run.addEventListener(n,()=>{wait=setTimeout(()=>touch=false,1500)});
hold.addEventListener('click',()=>{off=!off;hold.classList.toggle('off',off);hold.setAttribute('aria-label',off?'Play':'Pause')});
still.addEventListener('change',setup);setup();requestAnimationFrame(step)}
