'use strict';
(()=>{
const $=id=>document.getElementById(id),all=q=>[...document.querySelectorAll(q)];
const key='wa-rv-favorites-v1';
let saved=new Set(),temporary=false;
try{saved=new Set(JSON.parse(localStorage.getItem(key)||'[]'))}catch{temporary=true}
function updateBookmarks(){
 all('[data-save]').forEach(b=>{
   let chosen=saved.has(b.dataset.save);
   b.setAttribute('aria-pressed',String(chosen));
   b.title=chosen?'Remove saved station':'Save station';
   b.setAttribute('aria-label',b.getAttribute('aria-label').replace(/^(Save|Unsave) /,chosen?'Unsave ':'Save '))
 });
 const n=$('saved').querySelector('b');n.hidden=!saved.size;n.textContent=saved.size;
}
function save(id){
 if(saved.has(id))saved.delete(id);else saved.add(id);
 try{localStorage.setItem(key,JSON.stringify([...saved]))}catch{temporary=true}
 updateBookmarks();
 if(temporary){let msg=$('notice')||document.createElement('p');msg.id='notice';msg.hidden=false;msg.textContent='Storage is disabled. Bookmarks will last only on this page.';if(!msg.parentNode)$('main').prepend(msg)}
}
window.addEventListener('storage',event=>{
 if(event.key!==key&&event.key!==null)return;
 try{saved=new Set(JSON.parse(event.newValue||'[]'))}catch{return}
 updateBookmarks();
 if(document.body.classList.contains('home')&&onlySaved)render()
});
updateBookmarks();
if(!document.body.classList.contains('home')){
 all('[data-save]').forEach(b=>b.onclick=()=>save(b.dataset.save));return
}
const initialHeading=$('heading').textContent;
const query=$('query'),form=$('form'),sort=$('sort'),popup=$('callout'),list=$('list');
const rows=new Map(all('[data-id]').map(li=>[li.dataset.id,li])),p=new URLSearchParams(location.search);
const small=()=>matchMedia('(max-width:760px)').matches;
let filters={},onlySaved=p.get('saved')==='1',area=null,point=null,current=null,busy=false;
const norm=t=>t.toLowerCase().replace(/[^a-z0-9]+/g,'');
const text=t=>String(t).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function fmt(s){return s.name+(s.direction?' ('+s.direction.toLowerCase()+')':'')}
function notice(t){$('notice').textContent=t;$('notice').hidden=!t}
// Compare complete route numbers and directions, never digits in a street or ZIP code.
function searchTerms(value){
 const roads=[];
 const rest=value.replace(/\b(interstate|i|u\.?s\.?|s\.?r\.?|wa|or|ca|washington|oregon|california)\s*[- ]?\s*(\d{1,3}[a-z]?)\b/gi,(_,prefix,number)=>{
  const part=norm(prefix);
  const kind={interstate:'i',wa:'sr',washington:'sr',oregon:'or',california:'ca'}[part]||part;
  const route=kind+number.toLowerCase();
  const ca=part==='sr'&&(document.body.dataset.region==='CA'||/\b(ca|california)\b/i.test(value)||!stations.some(s=>s.highways?.includes(route)));
  roads.push(ca?'ca'+number.toLowerCase():route);
  return ' '
 });
 const words=rest.split(/[\s,]+/).map(norm).filter(Boolean);
 const state={wa:'WA',washington:'WA',or:'OR',oregon:'OR',ca:'CA',california:'CA'};
 const ways={nb:'Northbound',sb:'Southbound',wb:'Westbound',eb:'Eastbound'};
 const city=/^oregoncity(or)?$/.test(norm(rest))?'Oregon City':/^californiacity(ca)?$/.test(norm(rest))?'California City':null;
 return s=> (!city||s.city===city)&&roads.every(r=>s.highways.includes(r))&&words.every(w=>{
  if(Object.hasOwn(state,w))return s.state===state[w];
  if(Object.hasOwn(ways,w))return s.direction===ways[w];
  return s.haystack.includes(w)
 })
}
let matchesQuery=searchTerms('');
function match(s,f=filters){
 return (!area||area.includes(s.id))&&(!onlySaved||saved.has(s.id))
  &&matchesQuery(s)
  &&(!f.access||s.access===f.access)&&(!f.status||s.status===f.status)
  &&(!f.kind||s.kind===f.kind)&&(!f.way||s.direction===f.way)
  &&(!f.water||(s.potable||'unknown')===f.water)
  &&(!f.schedule||(s.allDay===true?'24h':s.allDay===false?'limited':'unknown')===f.schedule)
  &&(!f.city||s.city===f.city)&&(!f.availability||s.status!=='closed')&&(!f.size||s.lengthNote)
  &&(!f.road||s.road?.split('/').includes(f.road))
  &&(!f.fee||(s.fee===null?'unlisted':s.fee===0?'free':'paid')===f.fee)
}
function miles(a,b){
 const r=Math.PI/180,delta=(x,y)=>Math.sin((x-y)*r/2)**2;
 return 7918*Math.asin(Math.sqrt(delta(a[0],b.lat)+Math.cos(r*a[0])*Math.cos(r*b.lat)*delta(a[1],b.lng)))
}
function syncURL(){
 const params=new URLSearchParams();
 for(let [k,v] of Object.entries({...filters,q:query.value.trim(),saved:onlySaved?'1':'',sort:sort.value==='near'?'':sort.value,station:current?.id||'',view:document.body.classList.contains('mapping')?'map':''})){
   if(v)params.set(k,v)
 }
 try{history.replaceState(null,'',location.pathname+(params.size?'?'+params:''))}catch{}
}
function mode(show){
 $('mapkey').setAttribute('aria-expanded','false');
 document.body.classList.toggle('mapping',show&&small());
 $('mode').innerHTML=show&&small()?icons.list+'List ('+list.querySelectorAll('li:not([hidden])').length+')':icons.map+'Map';
 if(show)atlas.geometry();
}
window.addEventListener('pageshow',event=>{
 if(!event.persisted)return;
 try{saved=new Set(JSON.parse(localStorage.getItem(key)||'[]'))}catch{}
 updateBookmarks();if(onlySaved)render()
});
function clearPick(){
 popup.hidden=true;popup.replaceChildren();current=null;
 list.querySelector('.selected')?.classList.remove('selected');
 atlas.select(null)
}
function pick(item){
 if(!item){clearPick();syncURL();return}
 mode(true);clearPick();
 popup.hidden=false;
 popup.innerHTML='<button type="button" class="close" aria-label="Close station preview">'+icons.cancel+'</button>';
 popup.querySelector('.close').onclick=()=>pick(null);
 if(Array.isArray(item)){
  popup.insertAdjacentHTML('beforeend','<h2>Choose a station</h2>');
  for(let s of item){
   const btn=document.createElement('button');btn.type='button';btn.className='other';btn.textContent=fmt(s);
   btn.onclick=()=>pick(s);popup.append(btn)
  }
 }else{
  current=item;
  const row=rows.get(item.id);row.classList.add('selected');
  const panel=list.parentElement;
  if(!small()){
   const dy=row.getBoundingClientRect().top-panel.getBoundingClientRect().top;
   if(dy<0||dy+row.offsetHeight>panel.clientHeight)panel.scrollTop+=dy-12;
  }
  popup.insertAdjacentHTML('beforeend','<h2>'+text(fmt(item))+'</h2><p>'+text(item.address)+'</p><div class="meta">'+row.querySelector('.state').outerHTML+'<span class="price">'+text(item.price)+'</span></div><p>'+text(item.visit)+' · '+text(item.hours||'Confirm hours with the operator.')+'</p>'+(item.feeNote?'<p>'+text(item.feeNote)+'</p>':'')+'<div class="actions"><a class="primary action" href="stations/'+item.id+'.html">Station details</a><a class="action" target="_blank" rel="noopener noreferrer" href="'+text(item.maps)+'">'+icons.go+'Google Maps</a></div>')
  const links=popup.querySelector('.actions');
  links.dataset.stop=item.id;
  if(item.waterNote||item.lengthNote){
    const facts=document.createElement('p');facts.className='fine';
    facts.textContent=[item.waterNote,item.lengthNote].filter(Boolean).join(' ');links.before(facts)
  }
  if(item.phone){
    const a=document.createElement('a');a.className='action';a.href='tel:+1'+item.phone.replace(/-/g,'');
    a.title=item.phoneLabel;a.innerHTML=icons.phone+text(item.phone);
    links.append(a)
  }
  atlas.select(item);
 }
 syncURL()
}
const atlas=makeAtlas(pick,ids=>{area=ids;render(false)});
function render(fit=true){
 matchesQuery=searchTerms(query.value);
 clearPick();
 const results=stations.filter(s=>match(s));
 const rule=sort.value;
 if(rule==='name'||rule==='city')results.sort((a,b)=>a[rule].localeCompare(b[rule]));
 if(rule==='fee')results.sort((a,b)=>(a.fee??Infinity)-(b.fee??Infinity));
 if(rule==='near'&&point)results.sort((a,b)=>miles(point,a)-miles(point,b));
 const frag=document.createDocumentFragment(),set=new Set(results);
 for(let s of [...results,...stations.filter(s=>!set.has(s))]){
   const row=rows.get(s.id);row.hidden=!set.has(s);frag.append(row);
   row.querySelector('.miles').textContent=point?miles(point,s).toFixed(1)+' mi':''
 }
 list.replaceChildren(frag);list.parentElement.scrollTop=0;
 $('saved').classList.toggle('active',onlySaved);$('explore').classList.toggle('active',!onlySaved);
 $('heading').textContent=onlySaved?'Saved stations':filters.city||initialHeading;
 $('regions').hidden=onlySaved;
 $('fee-info').hidden=filters.fee!=='free';
 $('day').setAttribute('aria-pressed',String(filters.access==='public'));
 $('free').setAttribute('aria-pressed',String(filters.fee==='free'));$('open').setAttribute('aria-pressed',String(filters.status==='open'));
 const n=Object.values(filters).filter(Boolean).length;
 $('filters').classList.toggle('on',!!n);$('filters').querySelector('b').hidden=!n;$('filters').querySelector('b').textContent=n;
 $('count').textContent=results.length+(results.length===1?' station':' stations')+(area?' in view':'');
 if(document.body.classList.contains('mapping'))$('mode').innerHTML=icons.list+'List ('+results.length+')';
 $('clear').hidden=!(n||area||query.value||point);
 $('empty').hidden=!!results.length;
 const blank=onlySaved&&!saved.size;
 $('empty').querySelector('h2').textContent=blank?'No saved stations yet':'No stations found';
 $('empty').querySelector('p').textContent=blank?'Use a bookmark beside a station to save it on this device.':'Try a different city or remove a filter.';
 $('near').setAttribute('aria-pressed',String(!!point));
 if(!results.length){$('mapMessage').textContent='No stations found. Try another area or clear the filters.';$('mapMessage').hidden=false}else{$('mapMessage').hidden=true}
 if(fit&&results.length===stations.length)atlas.reset();
 atlas.show(results,fit&&results.length!==stations.length);
 syncURL();
}
let locationRequest=0;
function reset(savedView=false){
 locationRequest++;busy=false;$('near').disabled=false;$('near').removeAttribute('aria-busy');
 onlySaved=savedView;filters={};area=null;point=null;sort.value='';query.value='';
 notice('');mode(false);atlas.locate(null);atlas.reset();render()
}
function gps(){
 if(point){point=null;atlas.locate(null);sort.value='';notice('');render();return}
 if(busy)return;
 const request=++locationRequest;
 const button=$('near');busy=true;button.setAttribute('aria-busy','true');button.disabled=true;
 function finish(){busy=false;button.disabled=false;button.removeAttribute('aria-busy')}
 function failed(){
   if(locationRequest!==request)return;
   finish();sort.value='';mode(false);notice('Location unavailable. Allow location access or search by city.');render(false)
 }
 notice('Finding your location…');
 if(!navigator.geolocation)return failed();
 navigator.geolocation.getCurrentPosition(pos=>{
   if(locationRequest!==request)return;
   finish();point=[pos.coords.latitude,pos.coords.longitude];sort.value='near';area=null;
   notice('Sorted by straight-line distance. Tap Near me again to turn off location.');render(false);atlas.locate(point)
 },failed,{timeout:11000,maximumAge:180000})
}
for(let s of stations){
 const li=rows.get(s.id);
 s.highways=(s.road||'').split('/').map(norm);
 s.haystack=[s.name,s.city,s.address,s.road,s.direction,s.kind].filter(Boolean).map(norm).join(' ');
 li.querySelector('[data-save]').onclick=()=>{save(s.id);if(onlySaved)render()};
 li.querySelector('[data-pin]').onclick=()=>pick(s);
 li.onmouseenter=()=>atlas.highlight(s.id);li.onmouseleave=()=>atlas.highlight(null)
}
for(const key of ['saved','explore'])$(key).onclick=e=>{if(!document.body.dataset.region&&!e.metaKey&&!e.ctrlKey){e.preventDefault();reset(key==='saved')}};
$('day').onclick=()=>{filters.access=filters.access==='public'?'':'public';render()};
$('free').onclick=()=>{filters.fee=filters.fee==='free'?'':'free';render()};
$('open').onclick=()=>{filters.status=filters.status==='open'?'':'open';render()};
$('clear').onclick=()=>reset(onlySaved);
$('empty').querySelector('button').onclick=()=>reset(false);
$('near').onclick=gps;
query.oninput=()=>{area=null;render()};
sort.onchange=()=>{if(sort.value==='near'&&!point)gps();else render(false)};
$('mapkey').onclick=()=>{const k=$('mapkey');k.setAttribute('aria-expanded',k.getAttribute('aria-expanded')!=='true')};
$('mode').onclick=()=>{mode(!document.body.classList.contains('mapping'));syncURL()};
function preview(){
 const next=Object.fromEntries(new FormData(form)),n=stations.filter(s=>match(s,next)).length;
 form.querySelector('[type=submit]').textContent='Show '+n+(n===1?' station':' stations')
}
$('filters').onclick=()=>{
 [...form.querySelectorAll('select')].forEach(select=>select.value=filters[select.name]||'');
 preview();$('dialog').showModal()
};
$('dismiss').onclick=()=>$('dialog').close();
form.onchange=preview;form.onreset=()=>requestAnimationFrame(preview);
form.onsubmit=e=>{e.preventDefault();filters=Object.fromEntries(new FormData(form));$('dialog').close();render()};
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!$('dialog').open){pick(null);$('mapkey').setAttribute('aria-expanded','false');$('layeroptions').hidden=true;$('layer').setAttribute('aria-pressed','false')}});
for(const sel of form.querySelectorAll('select')){
  sel.value=p.get(sel.name)||'';filters[sel.name]=sel.value
}
query.value=p.get('q')||'';sort.value=p.get('sort')||'';
mode(p.get('view')==='map');render();
if(p.has('station'))pick(stations.find(s=>s.id===p.get('station')&&match(s)));
if(p.get('near')==='1'||sort.value==='near')gps()
})();

