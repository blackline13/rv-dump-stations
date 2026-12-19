// Pages advanced mode. build_release.py supplies the two allowlists below.
// RV_WRITE_V8 is a Cloudflare secret with aggregate write access only.
const SITE='https://rvdumpfinder.pages.dev';
const ROUTES=new Set(__RV_ROUTES__);
const TARGETS=__RV_TARGETS__;
const SECURITY=__RV_HEADERS__;
const backend='https://udhtbbagodazuuvbtzvz.supabase.co/rest/v1/rpc/rv_record_v8';
const publicKey='sb_publishable_VmmVkgSTDwBYuoxF1zfp5w_cfwJvpUm';
const names=[
 ['other','RV-Check',/^RV-Dump-Finder-Monitoring\/8\b/i],
 ['ai','OAI-SearchBot',/\bOAI-SearchBot\b/i,'https://openai.com/searchbot.json'],
 ['ai','GPTBot',/\bGPTBot\b/i,'https://openai.com/gptbot.json'],
 ['ai','ChatGPT-User',/\bChatGPT-User\b/i,'https://openai.com/chatgpt-user.json'],
 ['ai','Claude-SearchBot',/\bClaude-SearchBot\b/i],
 ['ai','Claude-User',/\bClaude-User\b/i],
 ['ai','ClaudeBot',/\bClaudeBot\b/i],
 ['ai','PerplexityBot',/\bPerplexityBot\b/i,'https://www.perplexity.ai/perplexitybot.json'],
 ['ai','Perplexity-User',/\bPerplexity-User\b/i,'https://www.perplexity.ai/perplexity-user.json'],
 ['ai','Amazonbot',/\bAmazonbot\b/i],
 ['ai','Meta-ExternalAgent',/\bMeta-ExternalAgent\b/i],
 ['ai','Bytespider',/\bBytespider\b/i],
 ['ai','MistralAI-User',/\bMistralAI-User\b/i],
 ['searchbot','Googlebot',/\bGooglebot(?:-\w+)?\b/i,'https://developers.google.com/static/crawling/ipranges/common-crawlers.json'],
 ['searchbot','Bingbot',/\bbingbot\b/i,'https://www.bing.com/toolbox/bingbot.json'],
 ['searchbot','YandexBot',/\bYandexBot\b/i],
 ['searchbot','DuckDuckBot',/\bDuckDuckBot\b/i],
 ['searchbot','Applebot',/\bApplebot\b/i],
 ['other','Google-InspectionTool',/\bGoogle-InspectionTool\b/i],
 ['other','SocialPreview',/facebookexternalhit|twitterbot|slackbot|telegrambot|discordbot|linkedinbot|whatsapp\//i],
 ['other','SEO',/\b(?:AhrefsBot|SemrushBot|MJ12bot|DotBot|SiteAuditBot|Screaming Frog|BLEXBot)\b/i],
 ['other','Automation',/headlesschrome|phantomjs|selenium|python-requests|curl\/|wget\/|go-http-client|python-httpx|spider|crawler|scrapy|bot\b|lighthouse|httpclient|monitoring/i]
];
function classify(ua){return names.find(x=>x[2].test(ua.slice(0,768)))||null}
function address(s){
 if(!s||s.length>46)return null;
 if(!s.includes(':')){
   if(!/^\d{1,3}(?:\.\d{1,3}){3}$/.test(s))return null;
   const a=s.split('.').map(Number);return a.every(n=>n<=255)?a:null;
 }
 const parts=s.toLowerCase().split('::');
 if(parts.length>2)return null;
 const a=parts[0]?parts[0].split(':'):[],b=parts[1]?parts[1].split(':'):[];
 const gap=8-a.length-b.length;
 if(parts.length===2?gap<=0:gap!==0)return null;
 const words=a.concat(Array(gap).fill('0'),b);
 if(!words.every(x=>/^[0-9a-f]{1,4}$/.test(x)))return null;
 return words.flatMap(x=>{let n=parseInt(x,16);return [n>>8,n&255]});
}
function matches(ip,net){
 if(!ip||typeof net!=='string')return false;
 const [s,n,extra]=net.split('/'),a=address(s);
 if(!a||extra!=null||a.length!==ip.length||!/^\d{1,3}$/.test(n)||+n<1||+n>a.length*8)return false;
 for(let i=0;i*8<+n;i++){
  const bits=Math.min(8,+n-i*8);
  if((a[i]>>(8-bits))!==(ip[i]>>(8-bits)))return false;
 }
 return true;
}
// Older Pages compatibility dates do not implement redirect: error.
// Handle all non-2xx responses locally. Never forward the write credential.
async function limited(url,options,ms){
 const controller=new AbortController();
 const timer=setTimeout(()=>controller.abort(),ms);
 try{return await fetch(url,{...options,redirect:'manual',signal:controller.signal})}
 finally{clearTimeout(timer)}
}
const feeds=new Map();
async function published(url){
 const existing=feeds.get(url);
 if(existing&&existing.until>Date.now())return existing.list;
 try{
  const r=await limited(url,{cf:{cacheEverything:true,cacheTtl:21600}},3500);
  if(!r.ok||Number(r.headers.get('content-length'))>262144)throw Error();
  const info=await r.json();
  if(!Array.isArray(info?.prefixes)||info.prefixes.length>4096)throw Error();
  const list=info.prefixes.map(x=>x.ipv4Prefix||x.ipv6Prefix).filter(x=>typeof x==='string');
  feeds.set(url,{list,until:Date.now()+21600000});
  return list;
 }catch{feeds.set(url,{list:[],until:Date.now()+300000});return []}
}
const encode=s=>new TextEncoder().encode(s);
async function bucket(key,ip,group){
 const k=await crypto.subtle.importKey('raw',encode(key),{name:'HMAC',hash:'SHA-256'},false,['sign']);
 const msg=Math.floor(Date.now()/900000)+'|'+group+'|'+ip;
 return Array.from(new Uint8Array(await crypto.subtle.sign('HMAC',k,encode(msg))).slice(0,16),v=>v.toString(16).padStart(2,'0')).join('');
}
async function send(env,ip,group,k,a,p='',e='',v=null,f=null){
 const key=env.RV_WRITE_V8;
 if(!key||key.length!==64||!ip)return 503;
 try{
  const b=await bucket(key,ip,group);
  const r=await limited(backend,{method:'POST',
    headers:{'content-type':'application/json',apikey:publicKey,'x-rv-writer':key,Prefer:'return=minimal'},
    body:JSON.stringify({k,a,p,e,b,v,f})},5500);
  if(r.body)await r.body.cancel().catch(()=>{});
  return r.ok?204:r.status===429?429:503;
 }catch{return 503}
}
async function recordBot(env,ip,path,bot){
 const [k,a,,url]=bot;
 const bytes=address(ip);
 const match=!!(bytes&&url&&(await published(url)).some(net=>matches(bytes,net)));
 const evidence=match?'network':k==='other'?'signal':'name';
 await send(env,ip,'robot-'+evidence,k,a,path,evidence);
}
function reply(status){
 return new Response(null,{status,headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff',
  'Content-Security-Policy':"default-src 'none'; frame-ancestors 'none'",'X-Robots-Tag':'noindex'}});
}
async function parseBody(r){
 if(!r.body||Number(r.headers.get('content-length'))>1024)return null;
 const reader=r.body.getReader(),chunks=[];let n=0;
 try{
  while(true){const part=await reader.read();if(part.done)break;
   n+=part.value.length;if(n>1024){await reader.cancel();return null}chunks.push(part.value)}
  const data=new Uint8Array(n);let i=0;
  for(const x of chunks){data.set(x,i);i+=x.length}
  return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(data));
 }catch{return null}
}
const events=new Map(Object.entries({
 entry:'entry',station:'station',preview:'station',map:'station','google-maps':'station',phone:'station',
 search:'term','empty-search':'term','quick-filter':'quick-filter',filter:'filter',service:'service',placement:'service',
 open:'station',closed:'station',fee:'station'
}));
async function receive(req,env,ip,bot,off){
 if(req.method!=='POST')return reply(405);
 const h=req.headers;
 if(h.get('origin')!==SITE||(h.has('sec-fetch-site')&&h.get('sec-fetch-site')!=='same-origin'))return reply(403);
 if(!/^application\/json(?:\s*;\s*charset=utf-8)?$/i.test(h.get('content-type')||'')||h.has('content-encoding'))return reply(415);
 const q=await parseBody(req);
 if(q===null||typeof q!=='object'||Array.isArray(q))return reply(400);
 const {event:k,subject:a,visited:v,fee:f,path:p}=q;
 if(typeof a!=='string'||a.length>150||typeof k!=='string'||k.length>20)return reply(400);
 const report=['open','closed','fee'].includes(k);
 if(bot||!ip)return reply(403);
 if(!report&&(off||q.consent!==true))return reply(403);
 const allowed=report?['event','subject','visited',...(k==='fee'?['fee']:[])]:['event','subject','consent',...(k==='engaged'?['path']:[])];
 if(Object.keys(q).some(key=>!allowed.includes(key)))return reply(400);
 if(k==='engaged'){
  if(!ROUTES.has(p)||p.includes('.')||!(a==='internal'||TARGETS.entry.includes(a)))return reply(400);
  return reply(await send(env,ip,'actions',k,a,p,'gesture'));
 }
 if(!events.has(k)||!TARGETS[events.get(k)].includes(a))return reply(400);
 if(report){
   if(typeof v!=='string'||!/^\d{4}-\d\d-\d\d$/.test(v)||!Number.isFinite(Date.parse(v))||new Date(v).toISOString().slice(0,10)!==v)return reply(400);
   const days=(Date.now()-Date.parse(v))/86400000;
   if(days<0||days>367)return reply(400);
   if(k==='fee'&&(!Number.isFinite(f)||f<0||f>999||Number(f.toFixed(2))!==f))return reply(400);
 }
 return reply(await send(env,ip,report?'report':'actions',k,a,'','',v??null,f??null));
}
export default {
 async fetch(req,env,ctx){
  const url=new URL(req.url),path=url.pathname,h=req.headers;
  const live=url.origin===SITE;
  const bot=classify(h.get('user-agent')||'');
  const ip=h.get('cf-connecting-ip');
  const off=h.get('dnt')==='1'||h.get('sec-gpc')==='1';
  if(path==='/rv-events')return live?receive(req,env,ip,bot,off):reply(404);
  if(!['GET','HEAD'].includes(req.method))return reply(405);
  const r=await env.ASSETS.fetch(req);
  if(live&&req.method==='GET'&&r.status===200&&ip&&!off&&bot&&ROUTES.has(path)){
   ctx.waitUntil(recordBot(env,ip,path,bot).catch(()=>{}));
  }
  const out=new Response(r.body,r);
  for(const [name,value] of Object.entries(SECURITY))out.headers.set(name,value);
  return out;
 }
};
