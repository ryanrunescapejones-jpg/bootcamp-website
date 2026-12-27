// My Bootcamp. Everything shown is asked from Wise Old Man in the visitor's browser when a name is entered; nothing about players is stored on the site.
// finder/bosses.js and finder/pick.js, copied from the guides-website repository, come before this and choose the bosses.
const API='https://api.wiseoldman.net/v2/',GROUP=14142;
const nice=m=>NAMES[m]||m.replace(/_/g,' ').replace(/^./,c=>c.toUpperCase()),pic=m=>`<img src="/assets/icons/${m in NAMES?m:'overall'}.png" alt="">`;
const get=async(path,method='GET')=>{const r=await fetch(API+path,{method});if(!r.ok)throw Object.assign(new Error(),{status:r.status});return r.json()};
// Everything comes from Wise Old Man when the name is entered. Names it hasn't checked for a day are refreshed first.
async function fetchPlayer(name){
  const q='players/'+encodeURIComponent(name);let p;
  try{p=await get(q);if(Date.now()-new Date(p.updatedAt)>864e5)p=await get(q,'POST').catch(()=>p)}
  catch(e){if(e.status!==404)throw e;$('msg').textContent='Reading the hiscores…';p=await get(q,'POST');p=await get(q).catch(()=>p)}
  const soft=u=>get(q+u).catch(()=>null);
  const [week,month,groups,standings]=await Promise.all([soft('/gained?period=week'),soft('/gained?period=month'),soft('/groups'),soft('/competitions/standings?status=ongoing')]);
  return{p,week,month,groups,standings};
}
// The guides that are out, read from the guides site's own list so a new one shows up here by itself. No list, no guide buttons.
const GUIDES='https://guides.10boot.com/',guides=fetch(GUIDES+'sitemap.xml',{signal:AbortSignal.timeout?.(4000)}).then(r=>r.ok?r.text():'').then(t=>[...t.matchAll(/<loc>https:\/\/guides\.10boot\.com\/([\w-]+)\/<\/loc>/g)].map(m=>m[1])).catch(()=>[]);
let turn=0;
async function lookup(name){
  const mine=++turn,msg=$('msg');msg.className='msg';msg.textContent='Checking Wise Old Man…';$('go').disabled=true;
  try{
    const [d,out]=await Promise.all([fetchPlayer(name),guides]);
    if(mine!==turn)return;
    show(d,out);msg.textContent='';
  }catch(e){
    if(mine!==turn)return;msg.className='msg bad';
    msg.textContent=e.status===429?'Too many look-ups at once. Try again in a minute.':e.status===404||e.status===400?`"${name}" isn't on the hiscores. Check the spelling.`:!e.status?"Couldn't reach Wise Old Man. Check your connection and try again.":'Wise Old Man is having trouble right now. Try again in a minute.';
  }finally{if(mine===turn)$('go').disabled=false}
}
const xpAt=l=>{let t=0;for(let i=1;i<l;i++)t+=Math.floor(i+300*2**(i/7));return Math.floor(t/4)};
function milestones(s){
  const near=(a,k)=>a.sort((x,y)=>x.left/x.to-y.left/y.to).slice(0,k);
  const boss=Object.entries(s.bosses).filter(([,v])=>v.kills>=10).map(([m,v])=>{const to=[50,100,250,500,1000,2500,5000,10000].find(t=>t>v.kills);return to&&{m,to,left:to-v.kills,at:v.kills/to,t:`${n0(to)} ${nice(m)}`,u:'KC'}}).filter(Boolean);
  const skill=Object.entries(s.skills).filter(([m,v])=>m!=='overall'&&v.level<99&&v.experience>0).map(([m,v])=>{const l=[50,60,70,80,90,99].find(t=>t>v.level),to=xpAt(l);return{m,to,left:to-v.experience,at:v.experience/to,t:`${l} ${nice(m)}`,u:'XP'}});
  const lv=s.skills.overall.level,to=(Math.floor(lv/100)+1)*100;
  return[...near(boss,3),...near(skill,2),...(to<=2376?[{m:'overall',to,left:to-lv,at:lv/to,t:`${n0(to)} total level`,u:'levels'}]:[])];
}
function gains(g){
  if(!g?.data)return '<p class="none">Nothing tracked yet.</p>';
  const o=g.data,xp=o.skills.overall?.experience.gained||0,ehb=o.computed.ehb?.value.gained||0,lv=o.skills.overall?.level?.gained||0;
  const b=Object.values(o.bosses).filter(x=>x.kills.gained>0).sort((x,y)=>y.kills.gained-x.kills.gained).slice(0,4).map(x=>[x.metric,n0(x.kills.gained)+' KC']);
  const s=Object.values(o.skills).filter(x=>x.metric!=='overall'&&x.experience.gained>0).sort((x,y)=>y.experience.gained-x.experience.gained).slice(0,b.length?3:5).map(x=>[x.metric,n0(x.experience.gained)+' XP']);
  if(!xp&&!b.length)return '<p class="none">No gains in this time.</p>';
  return `<dl class="place"><div><dt class="rs">XP</dt><dd class="rs y">${xp>=1e7?Math.floor(xp/1e6)+'M':n0(xp)}</dd></div><div><dt class="rs">Levels</dt><dd class="rs y">${lv}</dd></div><div><dt class="rs">EHB</dt><dd class="rs y">${ehb.toFixed(1)}</dd></div></dl><ul class="rows">${[...b,...s].map(([m,v])=>`<li>${pic(m)}<span class="nm rs">${esc(nice(m))}</span><span class="rs w">${v}</span></li>`).join('')}</ul>`;
}
function show({p,week,month,groups,standings},out){
  const s=p.latestSnapshot.data,g=groups?.find(x=>x.groupId===GROUP),outside=groups&&!g,c=!outside&&standings?.find(x=>x.competition.groupId===GROUP);
  const me=c?{id:c.competition.id,rank:c.rank,gained:c.progress.gained}:null,same=me&&me.id===RACE?.id;
  store.set({name:p.displayName,race:me});
  const player={ticks:{},lv:Object.fromEntries(LEVELS.map(k=>[k,Math.max(1,s.skills[k]?.level||1)])),kc:Object.fromEntries(Object.entries(s.bosses).map(([k,v])=>[k,v.kills]))};
  const r=recommend(BOSSES,SKILLS,player),tenth=same&&RACE.top.length===10?RACE.top.at(-1).gained:0;
  const unit=c&&c.competition.metric in s.bosses?'KC':'XP';
  const card=({b},keep)=>`<div class="pick cell"><img src="${'/assets/bosses/'+b.img+'.png'}" alt=""><h3>${esc(b.name)}</h3><p>${keep?'Keep practising · ':''}${TIERS[b.tier]}${killsOf(b,player.kc)&&!b.solo?` · ${n0(killsOf(b,player.kc))} KC`:''}</p>${b.group?`<p>If you're struggling to find a group to do this content with, get involved in our <a href="https://discord.com/invite/3hx3jBcs7Z">community discord server</a>.</p>`:''}${b.v?`<a class="btn rs" href="https://www.youtube.com/watch?v=${b.v}">Watch the Video</a>`:''}${b.guides.filter(x=>out.includes(x)).slice(0,1).map(x=>`<a class="btn rs" href="${GUIDES+x}/">Read the Guide</a>`).join('')}</div>`;
  const next=[...r.practice.map(x=>[x,1]).slice(0,1),...r.picks.map(x=>[x,0])].slice(0,3);
  $('mine').innerHTML=`<section class="panel"><div class="body me">${g&&DATA.ranks.includes(g.role)?`<img src="/assets/ranks/${g.role}.png" width="52" alt="">`:''}<div class="who"><h2>${esc(p.displayName)}</h2><p>${g?`${esc(nice(g.role))}. In the clan since ${f(new Date(g.clientSyncJoinedAt||g.createdAt),{day:'numeric',month:'long',year:'numeric'})}.`:outside?"We can't get your clan stats, but you can still check out what content you should be working on if you want to improve!":''}</p><p class="note" style="margin-top:4px">Checked on Wise Old Man ${f(new Date(p.updatedAt),w)}.</p></div><button class="txt" id="forget" type="button">Not you? Change name</button></div></section>
<section class="panel"><h2 class="title">What to fight next</h2><div class="body"><p class="intro">Progression is about practicing new bosses. If you want to up your PVM skills, this content looks to be around your skill level!</p><div class="picks">${next.map(([x,k])=>card(x,k)).join('')||"<p>There's nothing left to suggest.</p>"}</div></div></section>
${outside?'':`<section class="two"><div class="panel"><h2 class="title">Your gains</h2><div class="body"><div class="tabs"><button type="button" class="rs" aria-pressed="true">This week</button><button type="button" class="rs" aria-pressed="false">This month</button></div><div id="gains">${gains(week)}</div></div></div>
<div class="panel"><h2 class="title">Next milestones</h2><div class="body"><ul class="rows near">${milestones(s).map(x=>`<li>${pic(x.m)}<span class="nm rs">${esc(x.t)}</span><span class="rs w">${n0(x.left)} ${x.left===1&&x.u==='levels'?'level':x.u} left</span><div class="meter" role="img" aria-label="${Math.floor(x.at*100)}%"><i style="width:${x.at*100}%"></i></div></li>`).join('')}</ul></div></div></section>
${me||RACE&&now<new Date(RACE.end)?`<section class="panel"><h2 class="title">${esc(same||!me?RACE.title:c.competition.title)}</h2><div class="body">${me?`<dl class="place" style="margin-top:0">${me.gained>0?`<div><dt class="rs">Your place</dt><dd class="rs y">${n0(me.rank)}</dd></div>`:''}<div><dt class="rs">Your ${unit}</dt><dd class="rs y">${n0(me.gained)}</dd></div>${me.gained<tenth?`<div><dt class="rs">To reach the top 10</dt><dd class="rs w">${n0(tenth-me.gained+1)}</dd></div>`:''}</dl>`:`<p class="none">You're not in this one.</p>`}<a class="link rs" href="${same||!me?'/clan-hub/#race':'https://wiseoldman.net/competitions/'+me.id}">See the standings</a></div></section>`:''}`}`;
  $('mine').hidden=false;$('name').value=p.displayName;
  const t=[...document.querySelectorAll('.tabs button')];t.forEach((b,i)=>b.onclick=()=>{t.forEach(x=>x.setAttribute('aria-pressed',x===b));$('gains').innerHTML=gains(i?month:week)});
  $('forget').onclick=()=>{store.set(null);$('mine').hidden=true;$('name').value='';scrollTo({top:0,behavior:'instant'});$('name').focus()};
}
$('form').onsubmit=e=>{e.preventDefault();const n=$('name').value.trim().replace(/\s+/g,' ');if(n)lookup(n)};
if(known){$('name').value=known.name;lookup(known.name)}
