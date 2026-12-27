// Works out a player's skill bars and picks the next bosses. No page code, so the rules can be read and tested on their own.
const LEVELS=['attack','strength','defence','ranged','magic','hitpoints','prayer','slayer','agility','farming'];
const COMPETENT=10;        // kills before a boss counts. Fewer than that and it's one to keep practising. One-off bosses (`once`), such as Jad, need 1
const NEAR=5;              // how far below the wiki's recommended levels is still fine
const PERCENT=[20,40,60,80,100,100];   // what the hardest boss they are competent at is worth, Easy to Grandmaster. Full from Master up: 100% means ready to start anything, not able to do everything

// one step to the next, as drawn on the web: its slides, routes and prayer thread
const NEXT={brutus:['scurrius','amox'],scurrius:['titans','moons','huey'],huey:['jad','titans','vorkath'],amox:['huey','vorkath'],
  titans:['moons','toa','zulrah'],moons:['vorkath','jad','toa'],jad:['zulrah','gauntlet','zuk'],gauntlet:['cg','muspah'],vorkath:['toa','zulrah'],zulrah:['toa']};
const LADDER=['brutus','scurrius','amox','moons','titans','huey','toa','gauntlet','cg','duke','levi','whisp','vard','yama','tob','doom','sol'];

const killsOf=(b,kc)=>b.wom.reduce((n,k)=>n+Math.max(0,kc[k]||0),0);
const competent=(b,p)=>p.ticks[b.id]??killsOf(b,p.kc)>=(b.once?1:b.solo||COMPETENT);
// team kills could be behind a solo God Wars count, so those are never called practice
const practising=(b,p)=>!competent(b,p)&&!b.solo&&killsOf(b,p.kc)>0;

// levels still missing: `hard` ones block the boss, the rest are advice
function gap(b,lv){
  const miss=g=>Object.entries(g||{}).filter(([s,n])=>(lv[s]||1)<n).map(([s,n])=>({skill:s,want:n,have:lv[s]||1,by:n-(lv[s]||1)}));
  const worst=l=>Math.max(0,...l.map(x=>x.by));
  const soft=(b.need||[{}]).map(miss).sort((x,y)=>worst(x)-worst(y)||x.length-y.length)[0];
  return {hard:miss(b.hard),soft,worst:worst(soft)};
}

// each skill is set by the hardest boss they are competent at that uses it
function skillBars(bosses,skills,p){
  const tier=Object.fromEntries(skills.map(s=>[s.id,-1]));
  bosses.filter(b=>competent(b,p)).forEach(b=>b.skills.forEach(s=>{tier[s]=Math.max(tier[s],b.tier);}));
  return {tier,percent:Object.fromEntries(Object.entries(tier).map(([s,t])=>[s,PERCENT[t]??0]))};
}

// up to three new bosses that bring up the weakest skills without jumping too far ahead, and up to three started ones to keep practising
function recommend(bosses,skills,p){
  const done=bosses.filter(b=>competent(b,p)), {tier,percent}=skillBars(bosses,skills,p);
  // the highest tier with two competent bosses is where the player stands, so one odd boss doesn't move it
  let at=-1; for(let t=0;t<6;t++) if(done.filter(b=>b.tier===t).length>=2) at=t;
  const started=bosses.filter(b=>practising(b,p));
  const reach=at>=0?Math.min(5,at+1):done.length||started.length?1:0;
  const linked=b=>[...done,...started].some(d=>(NEXT[d.id]||[]).includes(b.id));
  const score=(b,now)=>{
    const g=gap(b,p.lv); let n=0;
    b.skills.forEach(s=>{
      n+=Math.max(0,PERCENT[b.tier]-now[s])*(130-now[s])/1500;     // the weaker the skill, the more it counts
      n-=.8*Math.max(0,b.tier-tier[s]-2);                           // too big a jump for that skill
    });
    n-=.8*Math.abs(b.tier-(at<0?reach*.5:at+.5));
    if(LADDER.includes(b.id)) n+=1;
    if(linked(b)) n+=1.5;
    if(at<1) n+=.6*b.skills.filter(s=>s==='move'||s==='pray').length;   // movement and prayer are the core of the base
    if(b.wild) n-=2;
    if(b.solo&&!done.some(d=>d.id==='gwdteam')) n-=1.5;
    return n-.4*g.worst;
  };
  const left=bosses.filter(b=>b.wom.length&&!competent(b,p)&&!practising(b,p)&&b.tier<=reach&&!gap(b,p.lv).hard.length);
  let list=left.filter(b=>gap(b,p.lv).worst<=NEAR); const early=!list.length;
  if(early) list=left.sort((x,y)=>gap(x,p.lv).worst-gap(y,p.lv).worst).filter(b=>gap(b,p.lv).worst<=20).slice(0,3);
  const picks=[], now={...percent}, take=b=>{picks.push(b);list=list.filter(x=>x!==b);b.skills.forEach(s=>{now[s]=Math.max(now[s],PERCENT[b.tier]);});};
  const first=bosses.find(b=>b.id==='brutus');
  if(!done.length&&!started.length) take(first);                                   // everyone starts at Brutus
  while(picks.length<3&&list.length)                                // each pick is judged as if the ones before it were done
    take(list.reduce((x,y)=>score(y,now)>score(x,now)?y:x));
  const card=b=>({b,g:gap(b,p.lv)});
  const practice=started.sort((x,y)=>score(y,percent)-score(x,percent)).slice(0,3);
  return {picks:picks.map(card),practice:practice.map(card),done,percent,early};
}
if(typeof module!=='undefined') module.exports={recommend,competent,killsOf,gap,LEVELS};
