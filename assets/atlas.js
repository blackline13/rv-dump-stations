/* Offline regional map. The terrain raster and Natural Earth paths share a
   Web Mercator frame, measured in zoom-8 pixels from tile (30,84). */
'use strict';
function makeAtlas(onPick,onArea) {
 const $=id=>document.getElementById(id), plane=$('plane'), canvas=$('terrain'), ctx=canvas.getContext('2d'), marks=$('marks');
 const image=new Image(), detail=new Image(),clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
 const project=(lat,lng)=>[(lng+180)*65536/360-7680,32768*(1-Math.asinh(Math.tan(lat*Math.PI/180))/Math.PI)-21504];
 const locations=stations.map(s=>Object.assign(s,{xy:project(s.lat,s.lng)}));
 const labels=[
 ['Los Angeles',34.05,-118.24,1],['San Francisco',37.77,-122.42,1],['San Diego',32.72,-117.16,1],['Sacramento',38.58,-121.49,1],
 ['Fresno',36.74,-119.79,2],['Redding',40.59,-122.39,2],['Bakersfield',35.37,-119.02,2],['Eureka',40.8,-124.16,2],['Reno',39.53,-119.81,2],['Las Vegas',36.17,-115.14,2],['Phoenix',33.45,-112.07,2],['Tijuana',32.52,-117.03,3],
 ['San Jose',37.34,-121.89,3],['Mammoth Lakes',37.65,-118.97,3],['Chico',39.73,-121.84,3],['Truckee',39.33,-120.18,3],['Bishop',37.36,-118.4,3],['Palm Springs',33.83,-116.54,3],['Barstow',34.9,-117.02,3],['Yreka',41.73,-122.64,3],['Crescent City',41.76,-124.2,3],['Fort Bragg',39.44,-123.81,3],['Santa Barbara',34.42,-119.7,3],['Monterey',36.6,-121.89,3],['Modesto',37.64,-121,3],['Stockton',37.96,-121.29,3],['Santa Rosa',38.44,-122.71,3],['San Luis Obispo',35.28,-120.66,3],['San Bernardino',34.11,-117.29,3],['Yuma',32.69,-114.63,3],['Carson City',39.16,-119.77,3],
 ['Alturas',41.49,-120.54,4],['Susanville',40.42,-120.65,4],['Weed',41.42,-122.38,4],['Ukiah',39.15,-123.21,4],['Oakland',37.8,-122.27,4],['Vallejo',38.1,-122.26,4],['Santa Cruz',36.97,-122.03,4],['Napa',38.3,-122.29,4],['Salinas',36.68,-121.66,4],['Merced',37.3,-120.48,4],['Visalia',36.33,-119.29,4],['Oceanside',33.2,-117.38,4],['Ventura',34.28,-119.29,4],['Long Beach',33.77,-118.19,4],['Anaheim',33.84,-117.91,4],['Riverside',33.98,-117.38,4],['Indio',33.72,-116.22,4],['Lone Pine',36.61,-118.06,4],['Needles',34.85,-114.61,4],['El Centro',32.79,-115.56,4],['Paso Robles',35.63,-120.69,4],['Yosemite Valley',37.75,-119.59,4],
 ['Seattle',47.61,-122.33,1],['Spokane',47.66,-117.43,1],['Portland',45.52,-122.68,1],['Vancouver',49.28,-123.12,1],
 ['Eugene',44.05,-123.09,1],['Medford',42.33,-122.87,2],['Klamath Falls',42.22,-121.78,2],['Coos Bay',43.37,-124.22,2],['Boise',43.61,-116.20,2],['Burns',43.59,-119.05,2],
 ['Newport',44.64,-124.05,3],['Florence',43.98,-124.10,3],['Brookings',42.05,-124.28,3],['Lakeview',42.19,-120.35,3],['Ontario',44.03,-116.96,3],['La Grande',45.32,-118.09,3],['Baker City',44.78,-117.83,3],['Roseburg',43.22,-123.34,3],['Grants Pass',42.44,-123.33,3],['John Day',44.42,-118.95,3],
 ['Seaside',45.99,-123.92,4],['Tillamook',45.46,-123.84,4],['Lincoln City',44.96,-124.02,4],['Bandon',43.12,-124.41,4],['Gold Beach',42.41,-124.42,4],['Corvallis',44.56,-123.26,4],['Albany',44.64,-123.11,4],['Redmond',44.27,-121.17,4],['Ashland',42.19,-122.71,4],['Sisters',44.29,-121.55,4],['La Pine',43.67,-121.50,4],['Chemult',43.22,-121.78,4],['Madras',44.63,-121.13,4],['Hood River',45.70,-121.52,4],['Hermiston',45.84,-119.29,4],['Prineville',44.30,-120.84,4],
 ['Olympia',47.04,-122.9,2],['Yakima',46.6,-120.51,2],['Wenatchee',47.42,-120.31,2],['Bellingham',48.75,-122.48,2],['Tacoma',47.25,-122.44,2],['Kennewick',46.21,-119.14,2],['Victoria',48.43,-123.37,2],['Walla Walla',46.06,-118.34,2],['Moses Lake',47.13,-119.28,2],['Pullman',46.73,-117.18,2],['Port Angeles',48.12,-123.43,2],
 ['Aberdeen',46.98,-123.82,3],['Longview',46.14,-122.94,3],['Forks',47.95,-124.39,3],['Omak',48.41,-119.53,3],['Ellensburg',47,-120.55,3],['Colville',48.55,-117.9,3],['Wenatchee',47.42,-120.31,3],['Everett',47.98,-122.2,3],['Astoria',46.19,-123.83,3],['The Dalles',45.6,-121.18,3],['Pendleton',45.67,-118.79,2],['Lewiston',46.42,-117,3],['Goldendale',45.82,-120.82,3],['Salem',44.94,-123.03,2],['Coeur d’Alene',47.67,-116.78,3],['Ephrata',47.32,-119.55,3],['Republic',48.65,-118.74,3],['Winthrop',48.48,-120.19,3],['Chelan',47.84,-120.02,3],['Grand Coulee',47.94,-119,3],['Ocean Shores',47,-124.16,3],['Ritzville',47.13,-118.38,3],['Sunnyside',46.32,-120.01,3],['Bend',44.06,-121.31,2],['Kamloops',50.67,-120.33,3],['Kelowna',49.89,-119.5,3],['Chilliwack',49.16,-121.95,3],['Cranbrook',49.51,-115.77,3],
 ['Vancouver',45.63,-122.67,4],['Anacortes',48.52,-122.61,4],['Bellevue',47.61,-122.2,4],['Bremerton',47.57,-122.63,4],['Shelton',47.21,-123.1,4],['Centralia',46.72,-122.95,4],['Mount Vernon',48.42,-122.34,4],['Poulsbo',47.74,-122.65,4],['North Bend',47.49,-121.79,4],['Renton',47.48,-122.22,4],['Kent',47.38,-122.23,4],['Leavenworth',47.6,-120.66,4],['Redmond',47.67,-122.12,4],['Puyallup',47.19,-122.29,4],['Cle Elum',47.2,-120.94,4],['Sequim',48.08,-123.1,4],['Stevenson',45.69,-121.88,4],['Sedro-Woolley',48.5,-122.24,4],['Richland',46.29,-119.29,4],['Pasco',46.23,-119.1,4],['Quincy',47.23,-119.85,4],['Issaquah',47.53,-122.03,4],['Westport',46.89,-124.1,4],['Spokane Valley',47.67,-117.24,4],['Prosser',46.21,-119.77,4],['Othello',46.83,-119.17,4],['Port Townsend',48.12,-122.76,4],['Chehalis',46.66,-122.96,4]];
 const highways=[[5,41.44,-122.39],[5,40.09,-122.22],[5,39.22,-122.02],[5,37.16,-121.05],[5,36.18,-120.2],[5,34.96,-118.94],[5,33.32,-117.51],[80,39.18,-120.85],[80,38.4,-121.96],[10,33.68,-115.48],[15,34.62,-117.32],[15,35.36,-115.91],[40,34.79,-115.48],[8,32.76,-115.73],[5,46.48,-122.89],[90,47.39,-121.4],[90,47.04,-118.93],[82,46.21,-119.8],[5,48.55,-122.34],[84,45.69,-121.47],[90,47.52,-117.84],[5,43.55,-123.30],[5,44.72,-123.05],[5,42.50,-123.39],[84,45.72,-120.22],[84,45.19,-117.99],[84,44.30,-117.23]];
 const colors={river:'#85bedb',state:'#8a9687',border:'#858f88',minor:'#c6ba9c',road:'#e0ac64',line:'#fffdf6',high:'#e4ae59',city:'#263e42',small:'#435555',water:'#437e9b',name:'#63765f',shield:'#3964a0',red:'#cc5244',here:'#2275df'};
 const region=document.body.dataset.region;
 const home=region==='OR'||region==='WA'?project(region==='OR'?44.10:47.22,-120.82):project(region==='CA'?37.32:41.19,-119.55);
 const latSpan=region==='WA'?1030:region==='OR'?1130:region==='CA'?2210:4020;
 const lonSpan=region==='WA'||region==='OR'?1470:1950;
 function homeZoom(){return Math.min((w-Math.min(w*.18,100))/lonSpan,(h-Math.min(h*.34,178))/latSpan)}
 let cx=home[0],cy=home[1],z=.5,w=0,h=0,floor=.3,selected=null,hover=null,shown=[],groups=[],style='terrain',dirty=false,gps=null;
 let nextFrame=0,pendingFit=false;
 function screen(pair){return [(pair[0]-cx)*z+w/2,(pair[1]-cy)*z+h/2]}
 function inside(s){let [x,y]=screen(s.xy);return x>=0&&x<=w&&y>=0&&y<=h}
 function limit(){
   z=clamp(z,floor,5.8);
   const a=w/(2*z),b=h/(2*z);
   cx=clamp(cx,Math.max(2280,Math.min(home[0],a-3072)),Math.min(4390,Math.max(home[0],9216-a)));
   cy=clamp(cy,Math.max(930,Math.min(home[1],b-1024)),Math.min(5130,Math.max(home[1],7168-b)));
 }
 function geometry(){
   const width=plane.clientWidth,height=plane.clientHeight;
   if(!width||!height)return;
   const old=floor;
   w=width;h=height;
   floor=Math.min(homeZoom(),Math.max(w/12286,h/8190,homeZoom()*.88));
   if(!shown.length||z<=old*1.16)z=Math.max(floor,homeZoom());
   const d=Math.min(window.devicePixelRatio||1,2);
   canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);
   ctx.setTransform(d,0,0,d,0,0);
   if(pendingFit&&shown.length){pendingFit=false;focusResults();return}
   const chosen=shown.find(s=>s.id===selected);
   if(chosen){focusStation(chosen);return}
   draw();
 }
 function pack(){
   const a=shown.filter(s=>{let [x,y]=screen(s.xy);return x>-25&&x<w+25&&y>-25&&y<h+25});
   let sets=a.map(s=>{const [x,y]=screen(s.xy);return {x,y,rows:[s]}});
   let again=true;
   while(again){
     again=false;
     for(let i=0;i<sets.length;i++){
       const first=sets[i];
       for(let j=sets.length-1;j>i;j--){
         const other=sets[j];
         if(selected&&(first.rows[0].id===selected||other.rows[0].id===selected))continue;
         if(Math.hypot(first.x-other.x,first.y-other.y)<(w<530?48:51)){
           const na=first.rows.length,nb=other.rows.length;
           first.x=(first.x*na+other.x*nb)/(na+nb);first.y=(first.y*na+other.y*nb)/(na+nb);
           first.rows.push(...other.rows);sets.splice(j,1);again=true;
         }
       }
     }
   }
   return sets;
 }
 function cartography(){
   ctx.clearRect(0,0,w,h);
   if(image.naturalWidth){
     ctx.save();if(style==='road'){ctx.fillStyle=colors.line;ctx.fillRect(0,0,w,h);ctx.globalAlpha=.37}
     const X=w/2-cx*z,Y=h/2-cy*z;
     if(X-3072*z>0||X+9216*z<w||Y-1024*z>0||Y+7168*z<h){
       ctx.fillStyle='#f7f5e8';ctx.fillRect(0,0,w,h);
       ctx.fillStyle='#9ecfe3';ctx.fillRect(0,0,X+2200*z,h);
     }
     ctx.drawImage(image,X-3072*z,Y-1024*z,12288*z,8192*z);
     if(z>.48){
       if(!detail.src)detail.src='assets/coast-detail.webp?v=4';
       if(detail.naturalWidth&&style==='terrain')ctx.drawImage(detail,X+1280*z,Y,3840*z,6144*z);
     }
     ctx.restore();
   }
   function roadsDraw(kind,color,width,dash=[]){
     ctx.beginPath();ctx.lineJoin='round';ctx.lineCap='round';ctx.setLineDash(dash);
     for(const a of window.roads[kind]){
       for(let i=0;i<a.length;i+=2)ctx[i?'lineTo':'moveTo']((a[i]-cx)*z+w/2,(a[i+1]-cy)*z+h/2)
     }
     ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke();ctx.setLineDash([]);
   }
   const factor=clamp(z**.37,.73,1.65);
   roadsDraw('river',colors.river,1.9*factor);
   roadsDraw('minor',colors.minor,1.8*factor);roadsDraw('minor',colors.line,1.2*factor);
   for(let k of ['road','freeway']){roadsDraw(k,colors.line,4*factor);roadsDraw(k,colors.high,2.1*factor)}
   roadsDraw('state',colors.state,1.4,[5,3]);roadsDraw('border',colors.border,1.6,[6,3]);
   const blocks=groups.map(g=>[g.x-22,g.y-25,g.x+22,g.y+19]);
   blocks.push([0,0,153,72],[w-80,0,w,180],[0,h-80,Math.min(390,w),h]);
   const free=(x,y,b,c)=>x>3&&x+b<w-3&&y>3&&y+c<h-3&&!blocks.some(([l,t,r,d])=>x+b>l&&x<r&&y+c>t&&y<d);
   ctx.textBaseline='middle';ctx.textAlign='center';ctx.lineJoin='round';
   function type(t,x,y,size,weight,color,edge=3){
     ctx.font=weight+' '+size+'px Manrope, Arial, sans-serif';ctx.lineWidth=edge;ctx.strokeStyle=colors.line;
     if(edge)ctx.strokeText(t,x,y);
     ctx.fillStyle=color;ctx.fillText(t,x,y);
   }
   function city([t,lat,lng,n]){
     if(n===4&&z<.75||n===3&&z<.36||n===2&&z<.16)return;
     const [x,y]=screen(project(lat,lng)),size=(z<.23?[0,14,12]:[0,17,14,12,12])[n];
     ctx.font='700 '+size+'px Manrope, Arial, sans-serif';
     const a=ctx.measureText(t).width+6,b=size+6;
     for(const [xx,yy] of [[x+a/2+5,y],[x-a/2-5,y],[x,y-b/2-4],[x,y+b/2+4],[x,y-b/2-22],[x,y+b/2+22],...(n===1?[[x+a/2+5,y-19],[x+a/2+5,y+22],[x-a/2-5,y+23],[x-a/2-5,y-22]]:[])]){
       if(!free(xx-a/2,yy-b/2,a,b))continue;
       blocks.push([xx-a/2-2,yy-b/2-3,xx+a/2+2,yy+b/2+3]);
       ctx.fillStyle=colors.city;ctx.beginPath();ctx.arc(x,y,n===1?3:2,0,7);ctx.fill();
       type(t,xx,yy,size,n===1?800:700,n<=2?colors.city:colors.small);return;
     }
   }
   labels.filter(l=>l[3]<3).forEach(city);
   for(const [t,lat,lng] of highways){
     const [x,y]=screen(project(lat,lng));
     if(!free(x-12,y-11,24,22))continue;
     blocks.push([x-15,y-14,x+15,y+14]);
     ctx.save();ctx.translate(x,y);ctx.beginPath();ctx.moveTo(-9,-9);ctx.lineTo(9,-9);ctx.bezierCurveTo(12,2,8,7,0,10);ctx.bezierCurveTo(-8,7,-12,2,-9,-9);
     ctx.fillStyle=colors.shield;ctx.fill();ctx.strokeStyle=colors.line;ctx.lineWidth=1.9;ctx.stroke();ctx.clip();ctx.fillStyle=colors.red;ctx.fillRect(-10,-10,20,5);type(t,0,1.3,10,800,colors.line,0);ctx.restore();
   }
   if(z<1.15){
     for(const [text,lat,lng,water] of [['Washington',47.95,-120.82],['Oregon',43.93,-119.45],['British Columbia',50.22,-120.05],['Idaho',47,-116.2],['Nevada',39.1,-116.78],['California',36.22,-119.72],['Arizona',34.7,-112.22],['Utah',38.2,-111.49],['Pacific Ocean',region==='OR'?44.4:region==='WA'?46.7:36.7,region==='CA'?-125.8:-127.4,true]]){
       let [x,y]=screen(project(lat,lng)),l=text.length*10;
       for(const offset of [0,25,-25,54,-54,80,-80]){
         if(!water&&Math.abs(offset)>z*176)continue;
         if(!free(x-l/2,y+offset-11,l,22))continue;
         blocks.push([x-l/2,y+offset-12,x+l/2,y+offset+12]);type(text,x,y+offset,water?14:17,700,water?colors.water:colors.name,0);break
       }
     }
   }
   labels.filter(l=>l[3]>=3&&l[0]!=='Wenatchee').forEach(city);
   if(gps){let [x,y]=screen(gps);ctx.beginPath();ctx.arc(x,y,8,0,7);ctx.fillStyle=colors.here;ctx.fill();ctx.lineWidth=3;ctx.strokeStyle=colors.line;ctx.stroke()}
 }
 function highlight(id){
   hover=id;
   groups.forEach(g=>g.btn?.classList.toggle('hot',g.rows.some(s=>s.id===(hover||selected))));
 }
 function draw(){
   if(!w||!h)return;
   limit();groups=pack();cartography();
   const frag=document.createDocumentFragment();
   groups.forEach(g=>{
     const btn=g.btn=document.createElement('button'),s=g.rows[0],n=g.rows.length;
     const name=n>1?n+' stations. Zoom in':s.name+', '+s.city+', '+s.state+(s.direction?' '+s.direction:'');
     btn.type='button';btn.setAttribute('aria-label',name);btn.title=name;
     btn.style.left=g.x+'px';btn.style.top=g.y+'px';
     btn.className=s.status==='closed'?'shut':s.kind;
     btn.innerHTML=n>1?'<span class="cluster">'+n+'</span>':'<span class="pin">'+icons[s.status==='closed'?'closed':s.kind]+'</span>';
     btn.onclick=()=>{
       if(n===1)onPick(s);
       else if(z>5.76)onPick(g.rows);
       else{cx+=(g.x-w/2)/z;cy+=(g.y-h/2)/z;z*=2.25;change()}
     };
     frag.append(btn);
   });
   marks.replaceChildren(frag);highlight(hover);
   $('plus').disabled=z>=5.79;$('minus').disabled=z<=floor+.001;
   $('area').hidden=!dirty;
 }
 function change(){
   dirty=true;selected=null;onPick(null);
   cancelAnimationFrame(nextFrame);nextFrame=requestAnimationFrame(draw);
 }
 function reset(){cx=home[0];cy=home[1];z=homeZoom();dirty=false;selected=null;onPick(null);draw()}
 function focusResults(){
     let xs=shown.map(s=>s.xy[0]),ys=shown.map(s=>s.xy[1]),x=Math.min(...xs),y=Math.min(...ys),dx=Math.max(...xs)-x,dy=Math.max(...ys)-y;
     center([x+dx/2,y+dy/2],Math.min(2.6,(w-110)/(dx||1),(h-200)/(dy||1)))
 }
 function focusStation(s){
   const scale=Math.max(2,z);
   const popup=$('callout').getBoundingClientRect();
   const available=popup.top-plane.getBoundingClientRect().top;
   const target=clamp(available*.60,48,h*.5);
   center([s.xy[0],s.xy[1]+(h/2-target)/scale],scale)
 }
 function center(point,zoom){
   [cx,cy]=point;z=Math.max(zoom,floor);dirty=false;draw()
 }
 function zoom(mult,x=w/2,y=h/2){
   const nz=clamp(z*mult,floor,5.8);
   cx+=(x-w/2)*(1/z-1/nz);cy+=(y-h/2)*(1/z-1/nz);z=nz;change()
 }
 $('plus').onclick=()=>zoom(1.55);$('minus').onclick=()=>zoom(1/1.55);
 $('fit').onclick=()=>{reset();onArea(null)};
 $('area').onclick=()=>{dirty=false;onArea(locations.filter(inside).map(s=>s.id));draw()};
 $('layer').onclick=()=>{$('layeroptions').hidden=!$('layeroptions').hidden;$('layer').setAttribute('aria-pressed',!$('layeroptions').hidden)};
 function choose(t){
   document.querySelectorAll('[data-style]').forEach(b=>b.classList.toggle('active',b.dataset.style===t));
   style=t;$('layer').querySelector('span').textContent=t==='road'?'Roads':'Terrain';
   $('layeroptions').hidden=true;$('layer').setAttribute('aria-pressed','false');draw()
 }
 document.querySelectorAll('[data-style]').forEach(b=>b.onclick=()=>choose(b.dataset.style));
 document.addEventListener('click',e=>{if(!e.target.closest('#layer,#layeroptions')&&!$('layeroptions').hidden)choose(style)});
 plane.addEventListener('wheel',e=>{
   e.preventDefault();let r=plane.getBoundingClientRect();
   zoom(Math.pow(1.0019,-clamp(e.deltaY,-180,180)),e.clientX-r.left,e.clientY-r.top)
 },{passive:false});
 plane.onkeydown=e=>{
   if(e.key==='+'||e.key==='=')zoom(1.5);
   else if(e.key==='-')zoom(1/1.5);
   else if(e.key.startsWith('Arrow')){
     e.preventDefault();cx+=(e.key==='ArrowRight'?85:e.key==='ArrowLeft'?-85:0)/z;
     cy+=(e.key==='ArrowDown'?85:e.key==='ArrowUp'?-85:0)/z;change()
   }
 };
 const pointers=new Map();
 const span=()=>{const [a,b]=pointers.values();return Math.hypot(a[0]-b[0],a[1]-b[1])};
 plane.onpointerdown=e=>{
   if(e.target.closest('button')||e.button!==0)return;
   plane.setPointerCapture(e.pointerId);
   pointers.set(e.pointerId,[e.clientX,e.clientY]);onPick(null);
 };
 plane.onpointermove=e=>{
   const p=pointers.get(e.pointerId);if(!p)return;
   const prev=pointers.size===2?span():null;
   pointers.set(e.pointerId,[e.clientX,e.clientY]);
   if(prev){const rect=plane.getBoundingClientRect();zoom(span()/prev,(e.clientX+p[0])/2-rect.left,(e.clientY+p[1])/2-rect.top)}
   else{cx-=(e.clientX-p[0])/z;cy-=(e.clientY-p[1])/z;change()}
 };
 plane.onpointercancel=plane.onpointerup=plane.onlostpointercapture=e=>pointers.delete(e.pointerId);
 image.onload=draw;detail.onload=draw;image.onerror=()=>{$('mapMessage').textContent='Relief unavailable. Roads and station pins still work.';$('mapMessage').hidden=false};
 image.src='assets/cascades.webp?v=4';choose('terrain');geometry();
 new ResizeObserver(geometry).observe(plane);
 document.fonts.ready.then(draw);
 return {reset,highlight,draw,geometry,show(list,fit){
   shown=list;
   if(fit&&shown.length){
     if(!plane.clientWidth){pendingFit=true;return}
     focusResults()
   }else{pendingFit=false;draw()}
 },select(s){
   const hadSelection=!!selected;
   selected=s?.id||null;hover=null;
   if(s){pendingFit=false;focusStation(s)}
   else if(hadSelection)draw();
   else highlight(null)
 },locate(point){
   gps=point?project(...point):null;
   if(point&&point[0]>32.3&&point[0]<49.5&&point[1]>-125.3&&point[1]<-114.0)center(gps,1.7);
   else draw()
 }};
}

