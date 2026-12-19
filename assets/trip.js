'use strict';
(()=>{
 const url='/rv-events';
 const live=location.origin==='https://blackline13.github.io'&&location.pathname.startsWith('/rv-dump-stations/');
 async function send(record){
   const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),10000);
   try{
     const response=await fetch(url,{method:'POST',credentials:'omit',referrerPolicy:'no-referrer',
       headers:{'Content-Type':'application/json'},
       body:JSON.stringify(record),keepalive:true,signal:controller.signal});
     await response.text();
     return response.status===201||response.status===204
   }catch{return false}finally{clearTimeout(timer)}
 }
 const el=id=>document.getElementById(id);
 const totalsKey='rv-trip-totals-v1',choice='rv-trip-consent-v2',legacy='rv-trip-disabled-v1';
 // Storage is origin-specific. A missing preference (including after a move)
 // or an older opt-out flag can never constitute permission.
 function privacyState(){
   if(navigator.doNotTrack==='1'||window.doNotTrack==='1'||navigator.globalPrivacyControl===true)return 'signal';
   try{
     return localStorage.getItem(choice)==='yes'&&localStorage.getItem(legacy)!=='yes'?'on':'off'
   }catch{return 'unavailable'}
 }
 const blocked=()=>privacyState()!=='on';
 const clean=t=>t.toLowerCase().replace(/[^a-z0-9]/g,'');
 const station=el('report')?.dataset.stop;
 function totals(){
   try{return JSON.parse(localStorage.getItem(totalsKey)||'{}')||{}}catch{return {}}
 }
 function count(action,subject='all'){
   if(blocked())return;
   if(live&&!navigator.webdriver)void send({event:action,subject,consent:true,
     ...(action==='engaged'?{path:location.pathname}:{})});
   const day=new Date().toISOString().slice(0,10),key=action+'/'+subject;
   const rows=totals();
   for(const d of Object.keys(rows))if(d<new Date(Date.now()-89*86400000).toISOString().slice(0,10))delete rows[d];
   rows[day]??={};
   rows[day][key]=(Number(rows[day][key])||0)+1;
   try{localStorage.setItem(totalsKey,JSON.stringify(rows))}catch{}
 }
 function source(){
   let host='';
   try{host=new URL(document.referrer).hostname.toLowerCase()}catch{}
   const utm=(new URLSearchParams(location.search).get('utm_source')||'').toLowerCase();
   for(const [key,list] of Object.entries({chatgpt:['chatgpt.com','chat.openai.com'],perplexity:['perplexity.ai'],claude:['claude.ai'],gemini:['gemini.google.com'],copilot:['copilot.microsoft.com'],google:['google.com'],bing:['bing.com']})){
     if(list.some(h=>host===h||host.endsWith('.'+h)||utm===h)||utm===key)return key
   }
   if(host&&host===location.hostname)return 'internal';
   return host?'other':'unattributed'
 }
 if(!blocked()){
   const referral=source();
   if(referral!=='internal')count('entry',referral);
   if(station)count('station',station);
 }
 // One page with a trusted interaction, never a unique visitor ID.
 let engaged=false;
 function engagement(e){
   if(engaged||!e.isTrusted||document.visibilityState!=='visible'||navigator.webdriver||blocked())return;
   if(e.target?.closest?.('#controls')||e.ctrlKey||e.metaKey||e.altKey||e.repeat)return;
   if(e.type==='keydown'&&!['Enter',' ','Tab','ArrowDown','ArrowUp','PageDown','PageUp'].includes(e.key))return;
   engaged=true;
   count('engaged',source());
 }
 for(const type of ['pointerdown','keydown','click','wheel'])document.addEventListener(type,engagement,{capture:true,passive:true});
 const q=el('query');
 if(q){
   const terms=new Map();
   for(const s of window.stations||[]){
     terms.set(clean(s.name),'station-'+s.id);
     for(const r of s.road?.split('/')||[])terms.set(clean(r),'road-'+clean(r));
     for(const t of [s.city,s.city+s.state])terms.set(clean(t),'city-'+clean(s.city)+'-'+s.state);
   }
   let timer;
   function finish(){
     if(!timer)return;
     clearTimeout(timer);timer=0;
     const word=clean(q.value);
     if(!word)return;
     count(el('empty').hidden?'search':'empty-search',terms.get(word)||'other')
   }
   function cancelSearch(){clearTimeout(timer);timer=0}
   window.addEventListener('storage',e=>{
     if(e.key===null||e.key===choice||e.key===legacy)cancelSearch()
   });
   q.addEventListener('input',()=>{
     cancelSearch();
     if(!blocked())timer=setTimeout(finish,1300)
   });
   q.addEventListener('change',finish);
   q.addEventListener('keydown',e=>{if(e.key==='Enter')finish()});
   window.addEventListener('pagehide',finish);
   el('form').addEventListener('submit',e=>{
     for(const [k,v] of new FormData(e.target))if(v)count('filter',k+'-'+clean(v))
   });
 }
 document.addEventListener('click',e=>{
   const a=e.target.closest('a,button');if(!a)return;
   const subject=a.closest('[data-stop]')?.dataset.stop||station;
   if(a.dataset.pin)count('preview',a.dataset.pin);
   if(['day','free','open'].includes(a.id)&&a.getAttribute('aria-pressed')==='true')count('quick-filter',a.id);
   if(a.dataset.service)count(a.dataset.paid?'placement':'service',a.dataset.service);
   else if(a.protocol==='tel:')count('phone',subject);
   else if(a.hostname==='www.google.com'&&a.pathname.startsWith('/maps/'))count('google-maps',subject);
   else if(a.search?.includes('station=')&&subject)count('map',subject);
 });
 if(el('controls')){
   el('controls').hidden=false;
   const opt=el('opt'),status=el('opt-status');
   function refresh(){
     const state=privacyState(),enabled=state==='on';
     opt.textContent=enabled?'Disable and clear counters':'Enable counters';
     opt.disabled=state==='signal'||state==='unavailable';
     el('download-counts').hidden=!enabled;
     status.textContent={
       on:'Counters are on. Downloads include this browser only.',
       off:'Counters are off. You can use the whole directory without enabling them.',
       signal:'Counters are off because your browser has a privacy signal enabled.',
       unavailable:'Counters are off because browser storage is unavailable.'
     }[state]
   }
   opt.onclick=()=>{
     const state=privacyState();
     if(state==='signal'||state==='unavailable')return refresh();
     const enable=state==='off';
     try{
       if(enable){
         localStorage.removeItem(legacy);
         localStorage.setItem(choice,'yes')
       }else{
         localStorage.removeItem(choice);
         localStorage.removeItem(totalsKey);
         localStorage.setItem(legacy,'yes');
         localStorage.setItem(choice,'no')
       }
       refresh()
     }catch{
       try{localStorage.removeItem(choice)}catch{}
       refresh();
       status.textContent=blocked()?'Counters are off. This browser could not save all changes.':'Unable to change counters. Clear this site’s data in your browser.'
     }
   };
   window.addEventListener('pageshow',refresh);
   window.addEventListener('storage',e=>{
     if(e.key===null||e.key===choice||e.key===legacy)refresh()
   });
   el('download-counts').onclick=()=>{
     if(blocked())return refresh();
     const a=document.createElement('a');
     const url=URL.createObjectURL(new Blob([JSON.stringify(totals(),null,2)],{type:'application/json'}));
     a.href=url;a.download='rv-local-totals.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),5000)
   };
   refresh()
 }
 if(!station)return;
 const form=el('trip-report'),visit=form.elements.visited,fee=form.elements.amount,result=el('report-result');
 const labels={fee:'Price paid',open:'Dump working',closed:'Dump closed or out of service'};
 const buttons=[...document.querySelectorAll('[data-report]')];
 const today=new Intl.DateTimeFormat('en-CA',{timeZone:'America/Los_Angeles',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());
 const part=t=>today.find(x=>x.type===t).value;
 visit.max=part('year')+'-'+part('month')+'-'+part('day');
 visit.min=new Date(Date.parse(visit.max)-365*86400000).toISOString().slice(0,10);
 let picked,working=false;
 const mode=el('report-mode');
 if(live)mode.textContent='Send a visit report without an account. Your report goes to our private review queue.';
 const submit=form.querySelector('[type=submit]');
 function lock(on){
   working=on;
   for(const control of [submit,visit,el('cancel-report'),fee])control.disabled=on;
   if(!on)fee.disabled=picked?.dataset.report!=='fee';
   for(const b of buttons)b.setAttribute('aria-disabled',String(on))
 }
 const select=b=>{
   picked=b;form.hidden=!b;result.replaceChildren();
   for(const btn of buttons)btn.setAttribute('aria-pressed',String(btn===b));
   if(!b)return;
   const amount=b.dataset.report==='fee';
   fee.disabled=!amount;fee.required=amount;el('amount').hidden=!amount;
   if(!visit.value)visit.value=visit.max;
   el('report-help').textContent=amount?'Enter the dump charge only. Exclude parking or camping. Use 0 for a free dump.':'Report what you observed on your visit within the past year.';
   (amount?fee:visit).focus({preventScroll:true});
   form.scrollIntoView({block:'nearest'})
 };
 buttons.forEach(b=>b.onclick=e=>{if(working){e.preventDefault();return}if(!e.metaKey&&!e.ctrlKey){e.preventDefault();select(b)}});
 el('cancel-report').onclick=()=>{const btn=picked;select(null);btn.focus()};
 form.oninput=()=>result.replaceChildren();
 form.onsubmit=e=>{
   e.preventDefault();if(!picked||!form.reportValidity())return;
   const type=picked.dataset.report;
   const line=labels[type]+(type==='fee'?' $'+fee.valueAsNumber.toFixed(2):'')+' on '+visit.value;
   const url=new URL(picked.href);
   url.searchParams.set('body','Station ID '+station+'\n'+line+'\n'+document.querySelector('link[rel=canonical]').href+'\n\nOptional operator reference\nPlease omit personal information.');
   const a=document.createElement('a');a.target='_blank';a.rel='noopener noreferrer';a.href=url.href;a.textContent='Open public GitHub draft';
   if(live){
     const record={event:type,subject:station,visited:visit.value};
     if(type==='fee')record.fee=fee.valueAsNumber;
     const confirm=document.createElement('button');confirm.className='action primary';confirm.type='button';confirm.textContent='Send report';
     result.replaceChildren(line+'. ',confirm);
     confirm.onclick=async()=>{
       if(working)return;
       lock(true);result.textContent='Sending report…';
       const accepted=await send(record);lock(false);
       if(accepted){
         select(null);form.reset();result.textContent='Thank you. Your report was received for review. It will not change the listing automatically.';
       }else{
         result.replaceChildren('Delivery could not be confirmed. Try again later or use a public issue. A GitHub account is required. ',a)
       }
       result.scrollIntoView({block:'nearest'})
     };
     result.scrollIntoView({block:'nearest'});confirm.focus({preventScroll:true});return
   }
   result.replaceChildren(line+'. ',a,' to post publicly. Your report has not been sent yet.');
   result.scrollIntoView({block:'nearest'});
   a.focus({preventScroll:true});
 }
})();
