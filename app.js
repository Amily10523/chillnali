/* 狀態、篩選、清單、這天想去哪。活動資料在 window.EV */
(function(){
"use strict";
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const byId=Object.fromEntries(EV.map(e=>[e.slug,e]));
const today=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Taipei'}).format(new Date());
const num=s=>Date.UTC(+s.slice(0,4),s.slice(5,7)-1,+s.slice(8,10))/864e5;
const iso=n=>new Date(n*864e5).toISOString().slice(0,10);
const dow=s=>new Date(num(s)*864e5).getUTCDay();
const md=s=>(+s.slice(5,7))+'/'+(+s.slice(8,10));
const label=s=>md(s)+'（'+'日一二三四五六'[dow(s)]+'）';
const mem={};
const load=(k,d)=>{try{const v=localStorage.getItem('nali-'+k);return v?JSON.parse(v):(mem[k]??d)}catch(e){return mem[k]??d}};
const save=(k,v)=>{mem[k]=v;try{localStorage.setItem('nali-'+k,JSON.stringify(v))}catch(e){}};
const track=(n,p)=>{if(window.gtag)gtag('event',n,p||{})};
const list=()=>load('list',[]).filter(s=>byId[s]);
const LBL={ended:'已結束',upcoming:'即將開始',ending:'快結束了',ongoing:'進行中',later:'未來活動'};
function status(e){
  const t=num(today);
  if(e.end&&num(e.end)<t)return'ended';
  if(num(e.start)>t)return num(e.start)-t<=14?'upcoming':'later';
  return e.end&&num(e.end)-t<=7?'ending':'ongoing';
}
const onDay=(e,d)=>e.start<=d&&(!e.end||d<=e.end)&&!e.closed.includes(d);
const overlap=(e,a,b)=>e.start<=b&&(!e.end||e.end>=a);
function weekend(){const w=dow(today);if(w===0)return[today,today];const s=iso(num(today)+(6-w));return[s,iso(num(s)+1)]}

function paint(root){
  const l=list();
  $$('[data-count]').forEach(x=>x.textContent=l.length);
  $$('[data-add]',root).forEach(b=>{const on=l.includes(b.dataset.add);b.setAttribute('aria-pressed',on);b.textContent=on?'已加入 ✓':'＋ 加入清單'});
}
function toggle(slug){const l=list(),on=l.includes(slug);save('list',on?l.filter(x=>x!==slug):[...l,slug]);if(!on)track('list_add',{event_slug:slug})}

function init(root){
  $$('[data-st]',root).forEach(x=>{const s=status(byId[x.dataset.st]);x.textContent=LBL[s];x.className='tag st s-'+(s==='later'?'upcoming':s)});
  $$('.grid',root).forEach(g=>{$$('.card',g).filter(c=>status(byId[c.dataset.slug])==='ended').forEach(c=>{c.classList.add('ended');g.append(c)})});
  $$('[data-add]',root).forEach(b=>b.onclick=()=>{toggle(b.dataset.add);paint(root)});
  $$('[data-out]',root).forEach(a=>a.addEventListener('click',()=>track('official_click',{event_slug:a.dataset.out})));
  const ics=$('[data-ics]',root); if(ics)ics.onclick=()=>calendar(byId[ics.dataset.ics]);
  if($('#filters',root))home(root);
  if($('#check',root))check(root);
  paint(root);
}
function calendar(e){
  const c=s=>s.replaceAll('-',''),end=iso(num(e.end||e.start)+1),esc=s=>s.replace(/([,;\\])/g,'\\$1');
  const t=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Chill Nali//TW','BEGIN:VEVENT','UID:'+e.slug+'@chillnali','DTSTAMP:'+c(today)+'T000000Z','DTSTART;VALUE=DATE:'+c(e.start),'DTEND;VALUE=DATE:'+c(end),'SUMMARY:'+esc(e.name),'LOCATION:'+esc(e.vname+' '+e.spot),'END:VEVENT','END:VCALENDAR'].join('\r\n');
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([t],{type:'text/calendar'}));a.download=e.slug+'.ics';a.click();track('calendar_add',{event_slug:e.slug});
}
function home(root){
  const f={when:'all',type:'all',free:false,q:''};
  const apply=()=>{
    let n=0;const[a,b]=weekend();
    $$('.card',root).forEach(c=>{const e=byId[c.dataset.slug],s=status(e);
      let ok=f.when==='all'?s!=='ended':f.when==='weekend'?overlap(e,a,b):f.when==='future'?e.start>today:overlap(e,f.when+'-01',f.when+'-31');
      ok=ok&&(f.type==='all'||e.type===f.type)&&(!f.free||e.rule==='free');
      const h=(e.name+e.word+e.ipname+e.vname+e.vshort+e.district+e.tname).toLowerCase();
      ok=ok&&f.q.toLowerCase().split(/\s+/).every(w=>h.includes(w));
      c.hidden=!ok;if(ok)n++});
    $('#n',root).textContent=n;$('#none',root).hidden=n>0;
  };
  $$('#filters [data-k]',root).forEach(b=>b.onclick=()=>{
    const k=b.dataset.k;
    if(k==='free'){f.free=!f.free;b.setAttribute('aria-pressed',f.free)}
    else{f[k]=b.dataset.v;$$('#filters [data-k='+k+']',root).forEach(x=>x.setAttribute('aria-pressed',x===b))}
    track('filter_use',{filter:k});apply()});
  $('#q',root).oninput=ev=>{f.q=ev.target.value.trim();apply()};
  apply();
}
function judge(e,d,booked){
  const r=[];let lv='ok';
  if(d<e.start)return['no',['還沒開始，'+md(e.start)+' 才開始']];
  if(e.end&&d>e.end)return['no',['已經在 '+md(e.end)+' 結束']];
  if(e.closed.includes(d))return['no',['這天休館']];
  r.push('時間：'+e.hours);
  if(!e.end){r.push('結束日還沒公布，出發前先確認');lv='warn'}
  else if(num(e.end)-num(d)<=7)r.push(md(e.end)+' 就結束，要去請把握');
  if(e.rule==='free')r.push(e.entry);
  else if(booked.includes(e.slug))r.push('你已標記準備好了');
  else{lv='warn';r.push(e.entry)}
  if(e.rule==='ticket')r.push('票價：'+e.price);
  if(e.bonus)r.push('贈品：'+e.bonus);
  if(e.note)r.push(e.note);
  if(num(today)-num(e.checked)>14)r.push('資料超過 14 天沒更新，請再看官方公告');
  return[lv,r];
}
function check(root){
  const q=new URLSearchParams(location.search);
  if(q.get('events')){save('list',q.get('events').split(',').filter(s=>byId[s]));track('shared_check_open')}
  let day=/^\d{4}-\d\d-\d\d$/.test(q.get('date')||'')?q.get('date'):load('day',weekend()[0]);
  if(day<today)day=today;
  const inp=$('#day',root);
  const el=(t,c,x)=>{const n=document.createElement(t);if(c)n.className=c;if(x!=null)n.textContent=x;return n};
  const draw=()=>{
    save('day',day);inp.value=day;
    $$('[data-day]',root).forEach(b=>b.setAttribute('aria-pressed',b.dataset.day===day));
    const out=$('#out',root),l=list().map(s=>byId[s]),booked=load('booked',[]);out.textContent='';
    if(!l.length){const x=el('div','empty','清單還是空的。先去挑幾個想去的活動，或直接載入範例。');out.append(x);
      const b=el('button','btn hot','載入範例清單');b.style.margin='16px auto 0';b.style.display='flex';b.onclick=()=>{save('list',['chiikawa-clinic-huashan-2026','haikyu-10th-exhibition-songshan-2026','ufotable-popup-a11-2026','pokemon-craft-exhibition-songshan-2027']);draw();paint(root)};x.append(b);paint(root);return}
    const res=l.map(e=>[e,...judge(e,day,booked)]),c=k=>res.filter(r=>r[1]===k).length;
    const h=el('div','day');h.append(el('b','',md(day)),el('span','',`${c('ok')} 個可以直接去・${c('warn')} 個要先處理・${c('no')} 個去不了`));out.append(h);
    const V={ok:'✓ 可以直接去',warn:'！出發前要先處理',no:'✕ 這天去不了'};
    ['ok','warn','no'].forEach(k=>res.filter(r=>r[1]===k).forEach(([e,,why])=>{
      const b=el('div','chk '+k);b.append(el('span','verdict',V[k]),el('h3','',e.name),el('p','where',e.vname+' '+e.spot));
      const u=el('ul');why.forEach(w=>u.append(el('li','',w)));b.append(u);
      const row=el('div','row');
      if(k!=='no'&&e.rule!=='free'){const on=booked.includes(e.slug),t=el('button','chip',on?'取消標記':(e.rule==='ticket'?'我買好票了':'我確認好了'));t.onclick=()=>{save('booked',on?booked.filter(x=>x!==e.slug):[...booked,e.slug]);draw()};row.append(t)}
      const rm=el('button','chip','移出清單');rm.onclick=()=>{toggle(e.slug);draw()};row.append(rm);b.append(row);out.append(b)}));
    const go=res.filter(r=>r[1]!=='no').map(r=>r[0]);
    if(go.length>1){
      const g={};go.forEach(e=>(g[e.district]??=[]).push(e));
      out.append(el('h2','','同區排在一起'));const o=el('ol','route');
      Object.values(g).sort((a,b)=>b.length-a.length).flatMap(x=>x.sort((a,b)=>a.venue<b.venue?-1:1)).forEach(e=>{const li=el('li');li.append(el('b','',e.word),document.createTextNode('　'+e.district+'・'+e.vshort));o.append(li)});
      out.append(o,el('p','src','交通時間請用地圖 App 查。'))}
    const s=el('button','btn hot','複製清單分享給朋友');s.style.justifySelf='start';
    s.onclick=async()=>{const url=window.PREVIEW?'':'\n'+location.origin+location.pathname+'?date='+day+'&events='+l.map(e=>e.slug).join(',');
      const t=label(day)+' 想去：\n'+go.map(e=>'・'+e.name+'（'+e.vshort+'）').join('\n')+url;
      try{await navigator.clipboard.writeText(t);s.textContent='已複製，貼給朋友吧'}catch(e){s.textContent='這個瀏覽器不能自動複製'}track('check_share')};
    out.append(s);paint(root);track('check_view');
  };
  const[a,b]=weekend(),opts=[...new Set([today,a,b,'2027-01-23','2027-01-30','2027-02-20','2027-03-13'])].filter(d=>d>=today);
  const box=$('#days',root);box.textContent='';
  opts.forEach(d=>{const x=el('button','chip',(d===today?'今天 ':'')+label(d));x.dataset.day=d;x.onclick=()=>{day=d;draw()};box.append(x)});
  inp.min=today;inp.onchange=()=>{if(inp.value){day=inp.value;draw()}};
  draw();
}
window.NALI={init};
if(!window.PREVIEW)init(document);
})();
