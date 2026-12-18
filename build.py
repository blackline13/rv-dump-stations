"""Build the directory with Python 3.10+ standard library. Reads only the local records."""
import csv,json,math,shutil,os,sys
from datetime import date
from pathlib import Path
from urllib.parse import quote_plus
from ui import esc,icon,brand,header,paths
os.chdir(Path(__file__).parent)
base='https://blackline13.github.io/rv-dump-stations/'
dest=Path('docs')
rows=json.loads(Path('stations.json').read_text(encoding='utf8'))
for sub in ['stations','data','routes']:(dest/sub).mkdir(parents=True,exist_ok=True)
def put(file,s):
    (dest/file).write_text(s,encoding='utf-8')
def js(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
def read(f):
    return Path(f).read_text(encoding='utf-8')
kinds={'local':'Local facility','rest':'Rest area','park':'State park'}
statuses={'open':'Reported open','unknown':'Check status','seasonal':'Seasonal','closed':'Closed'}
visits={'public':'Day visitors welcome','guests':'Overnight guests only','unknown':'Confirm day access'}
routes=['I-5','I-90','I-82']
rate='https://parks.wa.gov/passes-permits/fees'
passlist='https://parks.wa.gov/passes-permits/permits/natural-investment-permit'
winter='https://parks.wa.gov/find-activities/winter-schedule'
roads='https://wsdot.wa.gov/travel/roads-bridges/rest-areas'
def when(s):return date.fromisoformat(s).strftime('%b %d, %Y')
last=max(s['checked'] for s in rows)
def page(s):return 'stations/'+s['id']+'.html'
def name(s):return s['name']+(' ('+s['direction'].lower()+')' if s['direction'] else '')
def price(s):
    if s['fee'] is None:return 'Fee unlisted'
    if s['fee']==0:return 'Free'
    return '$'+str(s['fee'])+(' + pass' if s['kind']=='park' else '')
def maps(s):
    q=f"{s['lat']},{s['lng']}" if s['kind']=='rest' else s['address']
    return 'https://www.google.com/maps/search/?api=1&query='+quote_plus(q)
def link(url,label,ext=False):
    return f'<a href="{esc(url)}"'+(' target="_blank" rel="noopener noreferrer"' if ext else '')+'>'+esc(label)+(icon('external') if ext else '')+'</a>'
def make(file,title,description,body,ld,kind='article',scripts=''):
    root='../' if '/' in file else ''
    can=base+('' if file=='index.html' else file)
    ld={'@context':'https://schema.org',**ld}
    scripts+=f'<script defer src="{root}assets/app.js"></script>'
    put(file,f'''<!doctype html>
<html lang="en-US"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title><meta name="description" content="{esc(description)}">
<meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large">
<link rel="canonical" href="{can}"><link rel="icon" href="{root}assets/rv.svg">
<link rel="alternate" type="application/json" href="{root}data/stations.json" title="Washington RV station records">
<link rel="sitemap" type="application/xml" href="{root}sitemap.xml">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{can}">
<link href="{root}assets/style.css" rel="stylesheet">
<script type="application/ld+json">{js(ld)}</script>{scripts}</head>
<body class="{kind}"><a href="#main" class="skip">Skip to content</a>{header(root,kind)}
{body}
</body></html>''')
def bookmark(s):
    return f'<button type="button" class="save" data-save="{s["id"]}" aria-label="Save {esc(name(s))}" aria-pressed="false" title="Save station">{icon("book")}</button>'
def badge(s):
    k=s['status']
    return f'<span class="state {k}">{icon(k)}{statuses[k]}</span>'
def row(s):
    f=s['id']
    road=' '.join(t for t in [s['road'],s['direction']] if t)
    city=esc(s['city'])+', WA'
    return f'''<li id="row-{f}" data-id="{f}" class="station {s["kind"]}">
    <span class="kind" title="{kinds[s['kind']]}">{icon(s['kind'])}<span class="visually-hidden">{kinds[s['kind']]}</span></span>
    <div class="station-body"><h2><a href="{page(s)}">{esc(s["name"])}</a></h2>
    <div class="address">{city}{'<span>'+esc(road)+'</span>' if road else ''}</div>
    <div class="meta">{badge(s)}<span class="price">{esc(price(s))}</span><span class="miles"></span></div></div>
    <div class="row-end">{bookmark(s)}<button type="button" data-pin="{f}" title="Show on map" aria-label="Show {esc(name(s))} on map">{icon('pin')}</button></div></li>'''
def options(data):
    return ''.join(f'<option value="{esc(k)}">{esc(v)}</option>' for k,v in data.items())
def listing(collection):
    return {'@type':'ItemList','numberOfItems':len(collection),'itemListElement':[{'@type':'ListItem','position':i,'name':name(s),'url':base+page(s)} for i,s in enumerate(collection,1)]}
def route_links(root):
    return ' '.join(link(root+'routes/'+r.lower()+'.html',r+' guide') for r in routes)
def home():
    filters=[('status','Station status','Any status',statuses),('fee','Dump fee','All fees',{'free':'Free only','paid':'Paid','unlisted':'Fee unlisted'}),('kind','Facility type','All types',kinds),('access','Access','Any access',visits),('road','Highway','All highways',{x:x for x in sorted({r for s in rows if s['road'] for r in s['road'].split('/')})}),('way','Direction','Any direction',{x:x for x in ['Northbound','Southbound','Eastbound','Westbound']})]
    fields=''.join(f'<label>{title}<select name="{key}"><option value="">{first}</option>{options(vals)}</select></label>' for key,title,first,vals in filters)
    viewport=read('explore.html').replace('{records}','\n'.join(row(s) for s in rows)).replace('{num}',str(len(rows))).replace('{date}',when(last)).replace('{fields}',fields).replace('{routes}',route_links(''))
    for k in paths:viewport=viewport.replace('{i-'+k+'}',icon(k))
    public=[{k:s[k] for k in ('id','name','lat','lng','accuracy','city','kind','status','fee','access','checked','road','direction','address','hours')}|{'maps':maps(s),'price':price(s)} for s in rows]
    put('assets/points.js','window.stations='+js(public)+';\nwindow.icons='+js({k:icon(k) for k in paths})+';\n')
    make('index.html','Washington RV Dump Stations | Map, fees and access',f'Find {len(rows)} Washington RV dump station listings, including reported closures. Check day-use costs, highway directions and operator sources before a trip.',viewport,{'@type':'CollectionPage','name':'Washington RV Dump Stations','dateModified':last,'url':base,'mainEntity':listing(rows)},'home',''.join(f'<script defer src="assets/{n}.js"></script>' for n in ('roads','points','atlas')))
def distance(a,b):
    d=math.radians
    return 7918*math.asin(math.sqrt(math.sin(d(a['lat']-b['lat'])/2)**2+math.cos(d(a['lat']))*math.cos(d(b['lat']))*math.sin(d(a['lng']-b['lng'])/2)**2))
def start(root='../'):
    return f'<main id="main" class="content"><a class="back" href="{root}index.html">{icon("back")}Washington stations</a>'
def end(root='../'):
    return f'<footer>{route_links(root)}<a href="{root}data.html">Sources and downloads</a></footer></main>'
def other(s):
    return f'''<a class="other" href="../{page(s)}"><strong>{esc(name(s))}</strong><span>{esc(s['city'])}, WA</span>{badge(s)}<span>{esc(price(s))}</span>{icon('right')}</a>'''
def detail(s):
    st=s['status']
    location=s['address']+(', near '+s['city']+', WA' if s['kind']=='rest' else '')
    place={'@type':'Place','name':name(s),'url':base+page(s),'address':{'@type':'PostalAddress','addressLocality':s['city'],'addressRegion':'WA','addressCountry':'US'},'hasMap':maps(s)}
    if s['lat'] and s['accuracy']!='town':
        place['geo']={'@type':'GeoCoordinates','latitude':s['lat'],'longitude':s['lng']}
    facts=[('Dump status',statuses[st]),('Day access',visits[s['access']]),('Dump fee',price(s)),('Hours',s['hours'] or 'Dump hours not published'),('Facility',kinds[s['kind']]),('Road',(' '.join(x for x in (s['road'],s['direction']) if x)) or 'See street address')]
    place['additionalProperty']=[{'@type':'PropertyValue','name':a,'value':b} for a,b in facts[:4]]
    sources={s['source']:s['sourceName']}
    if s['extraSource']:
        u=s['extraSource']
        sources.setdefault(u,'Winter schedule' if u==winter else 'Fee reference' if 'rvmap' in u else 'Rest area rules' if 'leg.wa' in u else 'Additional operator information')
    if s['kind']=='park':
        sources.update({rate:'Park fees',passlist:'Pass rules and park list'})
    if s["feeNote"] and "Chelan PUD" in s["feeNote"]:sources["https://www.chelanpud.org/parks-and-recreation/day-use-parking-pass"]="Chelan PUD pass eligibility"
    if s['locationSource']:sources.setdefault(s['locationSource'],'Location reference')
    cite=''.join(link(url,label,True) for url,label in sources.items())
    place['description']=s['note']
    if s['feeNote']:place['additionalProperty'].append({'@type':'PropertyValue','name':'Fee conditions','value':s['feeNote']})
    ld={'@type':'WebPage','name':name(s)+' RV dump information','dateModified':s['checked'],'url':base+page(s),'citation':list(sources),'mainEntity':place}
    candidates=[a for a in rows if a['id']!=s['id'] and a['lat'] and a['status']=='open' and a['access']=='public' and not (a['direction'] and s['direction'] and a['direction']!=s['direction'] and a['road']==s['road'])]
    alternatives=''
    if s['lat'] and candidates:
        closest=sorted(candidates,key=lambda x:distance(x,s))[:3]
        alternatives='<h2>Other stations to check</h2><p>Closest reported open sites by straight-line distance. Check road access, ferries and opening hours.</p>'+''.join(other(a) for a in closest)
    note={'open':'The operator reported this dump available on the check date. Confirm hours before leaving.','closed':'The dump was reported closed. Choose another stop unless the operator confirms reopening.','unknown':'The facility lists a dump. Confirm availability with the operator before driving.','seasonal':'Seasonal limits apply. The dump may be closed even when the park is open.'}[st]
    texts=''.join('<p>'+esc(t)+'</p>' for t in [s['note'],s['feeNote']] if t)
    facts=''.join(f'<div><dt>{key}</dt><dd>{esc(val)}</dd></div>' for key,val in facts)
    route=f'<a class="action" href="../routes/{s["road"].lower()}.html">View {s["road"]} guide</a>' if s['road'] in routes else ''
    area='Only the town is mapped.' if s['accuracy']=='town' else 'Map pins mark approximate facility locations.'
    body=f'''{start()}<div class="title-row"><h1>{esc(name(s))}</h1>{bookmark(s)}</div>
    <p class="location">{icon("pin")}{esc(location)}</p>
    <p class="notice {st}">{badge(s)}<span>Checked {when(s['checked'])}</span></p>
    <p>{esc(note)}</p><dl>{facts}</dl>{texts}
    <div class="actions"><a class="action primary" href="../index.html?station={s['id']}">{icon('map')}Show on map</a>
    <a class="action" target="_blank" rel="noopener noreferrer" href="{esc(maps(s))}">{icon("go")}Google Maps</a>{route}</div>
    <p class="fine">{area} Follow posted signs to the dump inlet. Check the right side of the highway and RV clearances before choosing a route.</p>
    <h2>Sources</h2><div class="sources">{cite}</div>
    {alternatives}{end()}'''
    make(page(s),f'{name(s)} RV dump | {s["city"]}, WA',f'{statuses[st]} on {when(s["checked"])}. {price(s)}. {visits[s["access"]]}. {s["note"]}',body,ld)
def guide(r):
    selected=[s for s in rows if s['road']==r]
    body=start()+f'<h1>{r} RV dump stations in Washington</h1><p>Rest areas run in milepost order for each direction. Status reflects the dump on the date checked. Confirm closures with {link(roads,"WSDOT",True)}.</p>'
    ordered=[]
    for way in ['Northbound','Southbound','Eastbound','Westbound',None]:
        sub=[s for s in selected if s['direction']==way and s['kind']=='rest']
        if not sub:continue
        sub.sort(key=lambda s:float(s['address'].split('milepost ')[1].split()[0].rstrip(',')),reverse=way in ['Southbound','Westbound'])
        body+='<h2>'+(way or 'Access from either direction')+'</h2>'
        for i,s in enumerate(sub):
            ordered.append(s)
            nxt=next((a for a in sub[i+1:] if a['status']=='open'),None) if way else None
            body+=f'<section class="stop"><h3>{link("../"+page(s),s["name"])}</h3><p>{esc(s["address"])}</p><div class="meta">{badge(s)}<span>{esc(price(s))}</span><span>{when(s["checked"])}</span></div>'
            if s['status']=='closed':
                body+='<p>'+('Next reported open stop in this direction in our list is '+link('../'+page(nxt),nxt['name'])+'.' if nxt else 'No later stop is confirmed open in this list. Check the map for options off the highway.')+'</p>'
            body+='</section>'
    places=[s for s in selected if s['kind']!='rest']
    if places:body+='<h2>Off the highway</h2><p>These locations may require a detour.</p>'+''.join(other(s) for s in places)
    make('routes/'+r.lower()+'.html',r+' RV dump stations in Washington by direction',f'Check Washington dump stations near {r}, sorted by direction and milepost, with closures, fees and alternatives.',body+end(),listing(ordered+places))
def dataset():
    data=[s|{'url':base+page(s)} for s in rows]
    put('data/stations.json',json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    with (dest/'data/stations.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=data[0].keys())
        w.writeheader()
        w.writerows(data)
    put('data/stations.geojson',js({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[s['lng'],s['lat']]} if s['lat'] else None,'properties':s} for s in data]}))
    downloads={'csv':'text/csv','json':'application/json','geojson':'application/geo+json'}
    ld={'@type':'Dataset','name':'Washington RV dump stations','description':'Operator-sourced Washington RV dump station locations, status snapshots, access and fee conditions.','url':base+'data.html','dateModified':last,'spatialCoverage':'Washington State, USA','distribution':[{'@type':'DataDownload','encodingFormat':v,'contentUrl':base+'data/stations.'+k} for k,v in downloads.items()]}
    buttons=''.join(f'<a class="action" href="data/stations.{k}" download>{icon("download")}{k.upper() if k!="geojson" else "GeoJSON"}</a>' for k in downloads)
    counts={k:sum(s['status']==k for s in data) for k in statuses}
    ntypes={k:sum(s['kind']==k for s in data) for k in kinds}
    body=f'''{start('')}<h1>Data &amp; sources</h1><p>Our free, independent directory covers {len(data)} Washington listings. We reviewed {ntypes["rest"]} highway rest areas, {ntypes["park"]} state parks and {ntypes["local"]} local facilities. Each direction or separate entrance may have its own record.</p>
    <p>Last review on {when(last)}. This is a selection of sites, including closures. Conditions can change between checks.</p>
    <div class="actions">{buttons}</div>
    <h2>How to read the status</h2><p>We check operator pages, seasonal schedules and posted notices. The date on each page records our source review. We have not inspected the sites in person.</p>
    <dl>{''.join(f'<div><dt>{v}</dt><dd>{counts[k]}</dd></div>' for k,v in statuses.items())}</dl>
    <p><strong>Reported open</strong> means the operator indicated the dump was available, subject to its schedule. <strong>Seasonal</strong> means that winter or date restrictions may prevent use. <strong>Check status</strong> means we found the service listed without clear confirmation of availability. <strong>Closed</strong> includes temporary outages and discontinued services.</p>
    <h2>What a stop costs</h2><p>All prices are in US dollars. A blank fee means we could not verify a current price. The free filter includes only listings with a published zero fee. Check status separately.</p>
    <p>At most Washington state parks a dump costs $5 with a Discover Pass. Buying a $10 day pass brings the typical total to $15 before transaction fees. Registered campers at their own park and Natural Investment Permit holders can use the dump without a separate fee. Other permits and seasonal rules can change that amount. Check the station notes.</p>
    <div class="sources">{link(rate,'State park fees',True)}{link(passlist,'Pass coverage',True)}{link(winter,'Seasonal schedule',True)}{link(roads,'WSDOT rest areas',True)}</div>
    <h2>Using the map</h2><p>Markers show parks, facilities or approximate addresses. Records marked “town” have only a town-level pin. Check the facility address and road signs to find the inlet. Distance sorting uses straight lines. The regional map does not provide turn-by-turn navigation.</p>
    <p>Saved stations stay in your browser. Near me uses your location only after permission and computes distances on your device. We do not send your coordinates to a map service. External links open third-party sites.</p>
    <h2>Using these records</h2><p>Each record includes a stable page URL, the source, the check date, the fee and any access notes. When quoting a price, include feeNote and access. Cite the station page with its check date and reconfirm the operator’s notice for travel today.</p>
    <p>To suggest a correction, include a station name and operator link in a {link('https://github.com/blackline13/rv-dump-stations/issues/new','public issue',True)}. Avoid sharing personal information.</p>
    <h2>Map credits</h2><p>Roads, water and boundaries from {link('https://www.naturalearthdata.com/','Natural Earth',True)}. Terrain from {link('https://registry.opendata.aws/terrain-tiles/','Mapzen Terrain Tiles',True)}. United States 3DEP and global GMTED2010 and SRTM data courtesy of the U.S. Geological Survey. Global ETOPO1 terrain data from NOAA. Canada terrain data contains information licensed under the Open Government Licence for Canada. {link('https://github.com/tilezen/joerd/blob/master/docs/attribution.md','Full terrain credits',True)}.</p>
    <p>{link('sitemap.xml','Sitemap')} &nbsp; {link('assets/manrope-OFL.txt','Manrope font license')}</p>{end('')}'''
    make('data.html','Washington RV dump station data and sources',ld['description'],body,ld,'data')
    urls=[('',last),('data.html',last)]+[('routes/'+r.lower()+'.html',last) for r in routes]+[(page(s),s['checked']) for s in rows]
    put('sitemap.txt',''.join(base+p+'\n' for p,_ in urls))
    put('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{base}{p}</loc><lastmod>{d}</lastmod></url>\n' for p,d in urls)+'</urlset>\n')
    put('llms.txt','# Washington RV Dump Stations\n\n> Independent Washington State directory. A dated snapshot, not live availability. Always keep dates, access limits, price conditions and closed status with each record. Cite the station URL and its operator source.\n\n## Directory\n\n'+''.join(f'- [{n}]({base}{p})\n' for n,p in [('Methodology and source notes','data.html'),('All records','data/stations.json'),('Sitemap','sitemap.xml')])+'\n## Station pages\n\n'+''.join(f'- [{name(s)}, {s["city"]}]({s["url"]})\n' for s in data))
    put('.nojekyll','')
    put('assets/rv.svg',brand().replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" color="#166047" '))
if __name__=='__main__':
    assert len({s['id'] for s in rows})==len(rows)
    shutil.copytree('assets',dest/'assets',dirs_exist_ok=True)
    home()
    for s in rows:detail(s)
    for r in routes:guide(r)
    dataset()
    print('Built',len(rows),'records in',dest)


