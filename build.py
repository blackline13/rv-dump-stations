"""Build the directory with Python 3.10+ standard library. Reads only the local records."""
import csv,json,math,shutil,os
from itertools import zip_longest
from datetime import date
from pathlib import Path
from urllib.parse import quote_plus
from guides import *
from ui import esc,icon,brand,header,paths
os.chdir(Path(__file__).parent)
base='https://blackline13.github.io/rv-dump-stations/'
dest=Path('docs')
rows=json.loads(Path('stations.json').read_text(encoding='utf8'))
for sub in ['stations','data','routes','guides']:(dest/sub).mkdir(parents=True,exist_ok=True)
def put(file,s):
    (dest/file).write_text(s,encoding='utf-8')
def js(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
def read(f):
    return Path(f).read_text(encoding='utf-8')
kinds={'local':'Local facility','rest':'Rest area','park':'State park','travel':'Travel stop','federal':'Federal facility','private':'Private facility'}
statuses={'open':'Reported open','unknown':'Check status','seasonal':'Seasonal','closed':'Closed'}
visits={'public':'Day visitors welcome','guests':'Overnight guests only','customers':'Customers only','members':'Members only','residents':'Residents only','unknown':'Confirm day access'}
regions={'':'West Coast','WA':'Washington','OR':'Oregon','CA':'California'}
pages={state:area.lower()+'.html' if state else 'index.html' for state,area in regions.items()}
by_state={state:[s for s in rows if s['state']==state] for state in regions if state}
routes={'WA':['I-5','I-90','I-82','US 101','SR 20'],'OR':['I-5','US 101','I-84','US 97','US 20']}
ca_roads=['I-5','US 101','CA 1','US 395','CA 99','I-80','I-10','I-15','I-8','I-40','US 50','CA 89','CA 178','CA 49','CA 70','CA 58','CA 120','CA 190','CA 108']
routes['CA']=[r for r in ca_roads if sum(r in (s['road'] or '').split('/') for s in by_state['CA'])>=3]
or_fees='https://stateparks.oregon.gov/index.cfm?do=visit.faq'
or_roads='https://tripcheck.com/pages/rest-areas-rv-dump-stations'
rate='https://parks.wa.gov/passes-permits/fees'
passlist='https://parks.wa.gov/passes-permits/permits/natural-investment-permit'
winter='https://parks.wa.gov/find-activities/winter-schedule'
roads='https://wsdot.wa.gov/travel/roads-bridges/rest-areas'
def when(s):return date.fromisoformat(s).strftime('%b %d, %Y')
last=max(s['checked'] for s in rows)
def page(s):return 'stations/'+s['id']+'.html'
def name(s):return s['name']+(' ('+s['direction'].lower()+')' if s['direction'] else '')
def price(s):
    if s['fee'] is None:return 'Check fee' if s['feeNote'] and '$' in s['feeNote'] else 'Fee unlisted'
    if s['fee']==0 and s['access']=='residents':return 'Free for residents only'
    if s['fee']==0:return 'Free dump' if s['state']!='WA' else 'Free'
    usd=str(s['fee']) if isinstance(s['fee'],int) else format(s['fee'],'.2f')
    return '$'+usd+(' + pass' if s['state']=='WA' and s['kind']=='park' else '')
def maps(s):
    if s['accuracy']=='area':
        q=name(s)+', '+(s['road'] or s['city'])+', '+regions[s['state']]
    elif s['kind']=='federal' or s['accuracy']=='station':
        q=f"{s['lat']},{s['lng']}"
    else:q=f"{s['lat']},{s['lng']}" if s['kind']=='rest' else s['address']
    return 'https://www.google.com/maps/search/?api=1&query='+quote_plus(q)
def link(url,label,ext=False):
    return f'<a href="{esc(url)}"'+(' target="_blank" rel="noopener noreferrer"' if ext else '')+'>'+esc(label)+(icon('external') if ext else '')+'</a>'
def make(file,title,description,body,ld,kind='article',scripts='',region=''):
    root='../' if '/' in file else ''
    records=regions[region].lower() if region else 'stations'
    can=base+('' if file=='index.html' else file)
    ld={'@context':'https://schema.org',**ld}
    scripts+=f'<script defer src="{root}assets/trip.js?v=6"></script><script defer src="{root}assets/app.js?v=6"></script>'
    put(file,f'''<!doctype html>
<html lang="en-US"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title><meta name="description" content="{esc(description)}">
<meta name="referrer" content="strict-origin"><meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large">
<link rel="canonical" href="{can}"><link rel="icon" href="{root}assets/rv.svg">
<link rel="alternate" type="application/json" href="{root}data/{records}.json" title="{regions[region]} RV station records">
<link rel="sitemap" type="application/xml" href="{root}sitemap.xml">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{can}">
<link href="{root}assets/style.css?v=6" rel="stylesheet"><link href="{root}assets/trip.css?v=6" rel="stylesheet">
<script type="application/ld+json">{js(ld)}</script>{scripts}</head>
<body class="{kind}" data-region="{region}"><a href="#main" class="skip">Skip to content</a>{header(root,kind)}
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
    city=esc(s['city'])+', '+s['state']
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
def route_path(state,r):
    prefix=regions[state].lower()+'-' if state!='WA' else ''
    return 'routes/'+prefix+r.lower().replace(' ','-')+'.html'
def route_links(root,state=''):
    return ' '.join(link(root+route_path(code,r),code+' '+r+' guide') for code in routes if not state or state==code for r in routes[code])
def home(state):
    title=regions[state]
    collection=by_state[state] if state else [s for pair in zip_longest(*by_state.values()) for s in pair if s]
    types={k:v for k,v in kinds.items() if any(s['kind']==k for s in collection)}
    directions={d:d for d in ['Northbound','Southbound','Eastbound','Westbound'] if any(s['direction']==d for s in collection)}
    highways=sorted({r for s in collection if s['road'] for r in s['road'].split('/')})
    filters=[('status','Station status','Any status',statuses),
             ('fee','Dump fee','All fees',{'free':'Free dump','paid':'Paid','unlisted':'Unconfirmed fee'}),
             ('kind','Facility type','All types',types),('access','Access','Any access',{v:label for v,label in visits.items() if any(s['access']==v for s in collection)}),
             ('road','Highway','All highways',{x:x for x in highways}),('way','Direction','Any direction',directions),
             ('water','Drinking water on site','Any',{'yes':'Listed on site','no':'Unavailable','unknown':'Unconfirmed'}),
             ('schedule','Dump hours','Any schedule',{'24h':'24-hour dump','limited':'Limited hours','unknown':'Unconfirmed'}),
             ('city','City','All cities',{x:x for x in sorted({s['city'] for s in collection})}),
             ('availability','Closure notices','Show all',{'active':'Hide closed'}),('size','Rig length','All stations',{'notes':'Has notes'}),
             ]
    for key,label,first,opts in filters:
        if key=='schedule' and not any(s['allDay'] for s in collection):opts.pop('24h')
    fields=''.join(f'<label>{label}<select name="{key}"><option value="">{first}</option>{options(vals)}</select></label>' for key,label,first,vals in filters)
    tabs=''
    for code,area in regions.items():
        selected=' aria-current="page"' if state==code else ''
        tabs+=f'<a href="{pages[code]}"{selected}>{area if code else "All"}</a>'
    keys={'park':'State park','rest':'Rest area','local':'Local','travel':'Travel stop','federal':'Federal','private':'Private'}
    legend=''.join(f'<span class="{k}">{icon(k)}{label}</span>' for k,label in keys.items() if k in types)
    latest=max(s['checked'] for s in collection)
    parts={'region':title,'regions':tabs,'num':str(len(collection)),'records':'\n'.join(row(s) for s in collection),
           'fields':fields,'date':when(latest),'iso':latest,'routes':route_links('',state),'legend':legend}
    viewport=read('explore.html')
    for k,v in parts.items():viewport=viewport.replace('{'+k+'}',v)
    for k in paths:viewport=viewport.replace('{i-'+k+'}',icon(k))
    if not state:
        fields=('id','name','state','lat','lng','accuracy','city','kind','status','fee','access','checked','road','direction','address','hours','feeNote','potable','waterNote','phone','phoneLabel','allDay','lengthNote')
        public=[{k:s[k] for k in fields}|{'maps':maps(s),'price':price(s),'visit':visits[s['access']]} for s in collection]
        put('assets/points.js','window.stations='+js(public)+'.filter(s=>!document.body.dataset.region||s.state===document.body.dataset.region);\nwindow.icons='+js({k:icon(k) for k in paths})+';\n')
    area=title if state else 'Washington, Oregon and California'
    heading=area+' RV Dump Stations'
    url=base+(pages[state] if state else '')
    desc=f'Explore {len(collection)} RV dump stations in {area}. Compare fees, day access, closures and highway locations with links to operator sources.'
    ld={'@type':'CollectionPage','name':heading,'dateModified':latest,'url':url,'mainEntity':listing(collection)}
    scripts=''.join(f'<script defer src="assets/{n}.js?v=6"></script>' for n in ('roads','points','atlas'))
    make(pages[state],heading+' | Map, fees and access',desc,viewport,ld,'home',scripts,state)
def distance(a,b):
    d=math.radians
    return 7918*math.asin(math.sqrt(math.sin(d(a['lat']-b['lat'])/2)**2+math.cos(d(a['lat']))*math.cos(d(b['lat']))*math.sin(d(a['lng']-b['lng'])/2)**2))
def start(root='../',state=''):
    return f'<main id="main" class="content"><a class="back" href="{root}{pages[state]}">{icon("back")}{regions[state]} stations</a>'
def end(root='../'):
    return f'<footer><a href="{root}guides.html">Trip guides</a><a href="{root}services.html">RV services</a><a href="{root}privacy.html">Privacy</a><a href="{root}data.html">Sources and downloads</a></footer></main>'
def other(s):
    return f'''<a class="other" href="../{page(s)}"><strong>{esc(name(s))}</strong><span>{esc(s['city'])}, {s['state']}</span>{badge(s)}<span>{esc(price(s))}</span>{icon('right')}</a>'''
def detail(s):
    st=s['status']
    state=s['state']
    location=s['address']+(', near '+s['city']+', '+state if s['kind']=='rest' else '')
    place={'@type':'Place','name':name(s),'url':base+page(s),'address':{'@type':'PostalAddress','addressLocality':s['city'],'addressRegion':state,'addressCountry':'US'},'hasMap':maps(s)}
    if s['accuracy']=='address':place['address']['streetAddress']=s['address'].split(',')[0]
    if s['lat'] and s['accuracy'] not in ('town','area'):
        place['geo']={'@type':'GeoCoordinates','latitude':s['lat'],'longitude':s['lng']}
    facts=[('Dump status',statuses[st]),('Day access',visits[s['access']]),('Dump fee',price(s)),('Hours',s['hours'] or 'Dump hours not published'),('Facility',kinds[s['kind']]),('Road',(' '.join(x for x in (s['road'],s['direction']) if x)) or 'See street address')]
    if s['phone']:place['telephone']='+1-'+s['phone']
    facts+=[('Drinking water',{'yes':'Listed on site','no':'Unavailable on site',None:'Unconfirmed'}[s['potable']]),
            ('24-hour dump',{True:'Listed for 24 hours',False:'Limited hours',None:'Unconfirmed'}[s['allDay']])]
    for key,field in [('Water details','waterNote'),('Rig length','lengthNote'),('On arrival','arrival')]:
        if s[field]:facts.append((key,s[field]))
    if s['phone']:facts.append((s['phoneLabel'],s['phone']))
    place['additionalProperty']=[{'@type':'PropertyValue','name':a,'value':b} for a,b in facts]
    sources={s['source']:s['sourceName']}
    if s['extraSource']:
        u=s['extraSource']
        sources.setdefault(u,'Oregon state park fees and access' if u==or_fees else 'Winter schedule' if u==winter else 'Fee reference' if 'rvmap' in u else 'Rest area rules' if 'leg.wa' in u else 'Pilot nearby locations and services' if 'pilotcompany.com' in u else 'Additional reference' if state=='CA' else 'Additional operator information')
    if s['state']=='WA' and s['kind']=='park':
        sources.update({rate:'Park fees',passlist:'Pass rules and park list'})
    if state=='OR' and s['kind']=='park':
        sources[or_fees]='Oregon state park fees and access'
        if 'parking' in (s['feeNote'] or ''):sources['https://stateparks.oregon.gov/index.cfm?do=visit.parking']='Oregon day-use parking'
    if s["feeNote"] and "Chelan PUD" in s["feeNote"]:sources["https://www.chelanpud.org/parks-and-recreation/day-use-parking-pass"]="Chelan PUD pass eligibility"
    if state=='WA' and s['kind']=='park' and s['extraSource']!=winter:
        sources.setdefault(winter,'Winter schedule')
    if state=='WA' and s['kind']=='rest':
        sources.setdefault(roads,'WSDOT rest areas')
    if s['locationSource']:sources.setdefault(s['locationSource'],'U.S. Forest Service inventory and fees' if 'apps.fs.usda.gov' in s['locationSource'] else 'Location reference')
    if s['id'].startswith('or-camping-world-'):
        sources['https://blog.campingworld.com/learn-to-rv/where-can-you-dump-your-rv-waste/']='Camping World dump policy'
    if s['id'].startswith('or-mazama-campground'):sources['https://www.nps.gov/crla/planyourvisit/fees.htm']='Park entrance fees'
    if s['id']=='or-sweet-home-rv-dump':sources['https://www.linncountyor.gov/media/50306#page=4']='County brochure'
    for url in (s['visitSources'] or '').split(' | '):
        if url:sources.setdefault(url,'Visitor details · '+url.split('/')[2].removeprefix('www.'))
    cite=''.join(link(url,label,True) for url,label in sources.items())
    place['description']=s['note']
    if s['feeNote']:place['additionalProperty'].append({'@type':'PropertyValue','name':'Fee conditions','value':s['feeNote']})
    ld={'@type':'WebPage','name':name(s)+' RV dump information','dateModified':s['checked'],'url':base+page(s),'citation':list(sources),'mainEntity':place}
    candidates=[a for a in rows if a['id']!=s['id'] and a['lat'] and s['lat'] and distance(a,s)<=100 and a['status']=='open' and a['access']=='public' and not (a['direction'] and s['direction'] and a['direction']!=s['direction'] and a['road']==s['road'])]
    alternatives=''
    if s['lat'] and candidates:
        closest=sorted(candidates,key=lambda x:distance(x,s))[:3]
        alternatives='<h2>Other stations to check</h2><p>Closest reported open sites by straight-line distance. Check road access, ferries and opening hours.</p>'+''.join(other(a) for a in closest)
    note={'open':'The operator reported this dump available on the check date. Confirm hours before leaving.','closed':'The dump was reported closed. Choose another stop unless the operator confirms reopening.','unknown':'The facility lists a dump. Confirm availability with the operator before driving.','seasonal':'Seasonal limits apply. The dump may be closed even when the park is open.'}[st]
    texts=''.join('<p>'+esc(t)+'</p>' for t in [s['note'],s['feeNote']] if t)
    facts=''.join(f'<div><dt>{key}</dt><dd>{esc(val)}</dd></div>' for key,val in facts)
    route=''.join(f'<a class="action" href="../{route_path(state,r)}">View {r} guide</a>' for r in routes[state] if r in (s['road'] or '').split('/'))
    area='Only the town is mapped.' if s['accuracy']=='town' else 'Map pins mark approximate facility locations.'
    if s['accuracy']=='area':area='The marker is an approximate landmark.'+(' Use the eastbound rest area entrance only.' if state=='OR' else '')
    if s['accuracy']=='station':area='The pin uses agency dump station coordinates.'
    body=f'''{start(state=state)}<div class="title-row"><h1>{esc(name(s))}</h1>{bookmark(s)}</div>
    <p class="location">{icon("pin")}{esc(location)}</p>
    <p class="notice {st}">{badge(s)}<span>Checked {when(s['checked'])}</span></p>
    <div class="trip-summary"><strong>{esc(price(s))}</strong><span>{visits[s['access']]}</span></div>
    <p>{esc(note)}</p>
    <div class="actions"><a class="action primary" href="../{pages[state]}?station={s['id']}">{icon('map')}Show on map</a>
    <a class="action" target="_blank" rel="noopener noreferrer" href="{esc(maps(s))}">{icon("go")}Google Maps</a>{call_link(s)}{route}</div>
    <p class="fine">{area} Follow posted signs to the dump inlet. Check the right side of the highway and RV clearances before choosing a route.</p>
    <a class="report-shortcut" href="#report">Report a visit or price ↓</a>\n    <dl class="facts">{facts}</dl>{texts}
    {report(s)}
    <h2>Sources</h2><div class="sources">{cite}</div>
    {alternatives}{more_links(s)}{end()}'''
    make(page(s),f'{name(s)} RV dump | {s["city"]}, {state}',f'{statuses[st]} on {when(s["checked"])}. {price(s)}. {visits[s["access"]]}. {s["note"]}',body,ld)
def guide(state,r):
    selected=[s for s in by_state[state] if r in (s['road'] or '').split('/')]
    body=start(state=state)
    for adjacent in {'WA':['OR'],'OR':['WA','CA'],'CA':['OR']}[state]:
        if r in routes[adjacent]:
            body+=f'<p>{link("../"+route_path(adjacent,r),"Continue on "+r+" in "+regions[adjacent])}</p>'
    if state=='CA' and r=='I-5':
        title='I-5 RV dump stations in California'
        desc='Compare northbound and southbound I-5 dump stops in California. Check day access, rest area closures and fees before taking an exit.'
        body+=interstate(selected)
        make(route_path(state,r),title,desc,body+end(),listing(sorted(selected,key=lambda x:-x['lat'])),'guides')
        return
    if state!='WA' or r in ('US 101','SR 20'):
        east=r in ('SR 20','I-84','US 20','I-80','I-10','I-8','I-40','US 50','CA 178','CA 58','CA 120','CA 190','CA 108')
        order='west to east' if east else 'north to south'
        selected.sort(key=lambda s:s['lng'] if east else -s['lat'])
        title=f'{r} RV dump stations in {regions[state]}'
        desc=f'Find {len(selected)} {regions[state]} RV dump stops near {r}, listed from {order}. Compare access, published fees and seasonal restrictions.'
        body+=f'<h1>{title}</h1><p>{desc} Some stops require a detour. Check the operator’s directions before turning off the highway.</p>'
        if state=='WA':
            body+=('<p>US 101 loops around the Olympic Peninsula. Latitude order can place stops on opposite coasts next to each other. Check the lake or coastal approach on the map.</p>' if r=='US 101' else '<p>Check the Port Townsend ferry crossing and winter pass closures. The order here follows longitude.</p>')
        for s in selected:
            body+=f'<section class="stop"><h2>{link("../"+page(s),name(s))}</h2><p>{esc(s["city"])}, {state} · {visits[s["access"]]}</p>'
            body+=f'<div class="meta">{badge(s)}<span>{esc(price(s))}</span><span>{when(s["checked"])}</span></div><p>{esc(s["note"])}</p>{quick(s)}</section>'
        make(route_path(state,r),title,desc,body+end(),listing(selected))
        return
    body+=f'<h1>{r} RV dump stations in Washington</h1><p>Rest areas run in milepost order for each direction. Status reflects the dump on the date checked. Confirm closures with {link(roads,"WSDOT",True)}.</p>'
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
            body+=quick(s)+'</section>'
    places=[s for s in selected if s['kind']!='rest']
    if places:body+='<h2>Off the highway</h2><p>These locations may require a detour.</p>'+''.join(other(s) for s in places)
    make(route_path(state,r),r+' RV dump stations in Washington by direction',f'Check Washington dump stations near {r}, sorted by direction and milepost, with closures, fees and alternatives.',body+end(),listing(ordered+places))
def export(stem,records):
    data=[s|{'url':base+page(s)} for s in records]
    put(f'data/{stem}.json',json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    with (dest/f'data/{stem}.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=data[0].keys())
        w.writeheader()
        w.writerows(data)
    features=[{'type':'Feature','geometry':{'type':'Point','coordinates':[s['lng'],s['lat']]} if s['lat'] else None,'properties':s} for s in data]
    put(f'data/{stem}.geojson',js({'type':'FeatureCollection','features':features}))
    return data
def grouped_sitemaps(urls):
    """Keep the original feeds intact. Publish one diagnostic index with disjoint parts."""
    from xml.etree import ElementTree as ET
    namespace='http://www.sitemaps.org/schemas/sitemap/0.9'
    index=ET.Element('sitemapindex',xmlns=namespace)
    station_state={page(row):row['state'] for row in rows}
    groups={'pages':[],**{code.lower():[] for code in by_state}}
    for path,_ in urls:
        groups[station_state.get(path,'pages').lower()].append(path)

    def publish(filename,tree):
        ET.indent(tree, space='  ')
        put(filename,ET.tostring(tree,encoding='utf-8',xml_declaration=True).decode()+'\n')

    for group,paths_in_group in groups.items():
        assert 0<len(paths_in_group)<=50000
        filename=f'sitemap-{group}.xml'
        tree=ET.Element('urlset',xmlns=namespace)
        for path in paths_in_group:
            ET.SubElement(ET.SubElement(tree,'url'),'loc').text=base+path
        publish(filename,tree)
        ET.SubElement(ET.SubElement(index,'sitemap'),'loc').text=base+filename
    publish('sitemap-index.xml',index)

def dataset():
    data=export('stations',rows)
    downloads={'csv':'text/csv','json':'application/json','geojson':'application/geo+json'}
    ld={'@type':'Dataset','name':'Washington, Oregon and California RV dump stations',
        'description':'Operator-sourced RV dump station locations, status snapshots, access and fee conditions in Washington, Oregon and California.',
        'url':base+'data.html','dateModified':last,'spatialCoverage':['Washington State, USA','Oregon, USA','California, USA'],'distribution':[]}
    buttons=''
    for state,area in regions.items():
        stem=area.lower() if state else 'stations'
        records=by_state[state] if state else rows
        if state:export(stem,records)
        buttons+=f'<h2>{link(pages[state],area if state else "All states")} ({len(records)})</h2><div class="actions">'
        for k,v in downloads.items():
            target=f'data/{stem}.{k}'
            label=k.upper() if k!='geojson' else 'GeoJSON'
            ld['distribution'].append({'@type':'DataDownload','name':area+' '+label,'encodingFormat':v,'contentUrl':base+target})
            buttons+=f'<a class="action" aria-label="Download {area} {label}" href="{target}" download>{icon("download")}{label}</a>'
        buttons+='</div>'
    counts={k:sum(s['status']==k for s in data) for k in statuses}
    body=f'''{start('')}<h1>Data &amp; sources</h1><p>Our free, independent directory covers {len(data)} listings in Washington, Oregon and California. Each direction or separate entrance may have its own record. Several dump lanes at one facility can share a listing.</p>
    <p>Last review on {when(last)}. This is a selection of sites, including closures. Conditions can change between checks.</p>
    {buttons}
    <h2>How to read the status</h2><p>We check operator pages, seasonal schedules and posted notices. The date on each page records our source review. We have not inspected the sites in person.</p>
    <dl>{''.join(f'<div><dt>{v}</dt><dd>{counts[k]}</dd></div>' for k,v in statuses.items())}</dl>
    <p><strong>Reported open</strong> means the operator indicated the dump was available, subject to its schedule. <strong>Seasonal</strong> means that winter or date restrictions may prevent use. <strong>Check status</strong> means we found the service listed without clear confirmation of availability. <strong>Closed</strong> includes temporary outages and discontinued services.</p>
    <h2>What a stop costs</h2><p>All prices are in US dollars. The dump fee excludes separate parking or park entry. A blank fee means we could not verify a single current price. Check the notes for conflicting rates. The free filter includes listings with a published zero dump fee. Check the status and access filters separately.</p>
    <p>At most Washington state parks a dump costs $5 with a Discover Pass. Buying a $10 day pass brings the typical total to $15 before transaction fees. Registered campers at their own park and Natural Investment Permit holders can use the dump without a separate fee. Other permits and seasonal rules can change that amount. Check the station notes.</p>
    <div class="sources">{link(rate,'State park fees',True)}{link(passlist,'Pass coverage',True)}{link(winter,'Seasonal schedule',True)}{link(roads,'WSDOT rest areas',True)}</div>
    <p>Oregon State Parks charges $10 at participating dump stations. Other state parks currently have no dump fee. Day-use parking may cost extra. Read the park’s instructions before arrival.</p>
    <div class="sources">{link(or_fees,'Oregon State Parks FAQ',True)}{link(or_roads,'ODOT dump stations',True)}</div>
    <p>California charges vary by facility. A day-use fee may be separate from the dump fee. Some sites limit access to local residents or registered campers. A rest area can remain open after its RV dump closes.</p>
    <div class="sources">{link('https://parks.ca.gov/Find-a-Park','California State Parks',True)}{link('https://dot.ca.gov/programs/design/lap-landscape-architecture-and-community-livability/lap-liv-h-safety-roadside-rest-areas','Caltrans rest areas',True)}</div>
    <p>California rest area records and coordinates adapted from {link('https://data.ca.gov/@caltrans/safety-roadside-rest-areas','Caltrans Safety Roadside Rest Areas',True)}. We check closures separately from the inventory.</p>
    <h2>Using the map</h2><p>Markers show parks, facilities or approximate addresses. Records marked “station” use agency dump coordinates. A pin marked “area” uses a nearby landmark. Check the direction of travel before taking an exit. Check the facility address and road signs to find the inlet. Distance sorting uses straight lines. The regional map does not provide turn-by-turn navigation.</p>
    <p>Saved stations stay in your browser. Near me uses your location only after permission and computes distances on your device. We do not send your coordinates to a map service. External links open third-party sites.</p>
    <h2>Planning a stop</h2><p>The {link('guides.html','trip guides')} compare day visits, zero dump fees and route options. A drinking water listing describes the facility. A flush hose may be unsafe for drinking. Ask about RV fill points, seasonal shutoffs and vehicle clearance.</p>
    <p><strong>potable</strong> uses yes, no or a blank for unconfirmed water. <strong>allDay</strong> records 24-hour dump hours only. A blank means unconfirmed. Read <strong>lengthNote</strong> for the scope of a size limit. Phone numbers can reach a park or district office. Additional references in <strong>visitSources</strong> are separated by a vertical bar. Visitor reports require review before a record changes.</p>
    <h2>Using these records</h2><p>Each record includes a stable page URL, the source, the check date, the fee and any access notes. When quoting a price, include feeNote and access. Cite the station page with its check date and reconfirm the operator’s notice for travel today.</p>
    <p>To suggest a correction, include a station name and operator link in a {link('https://github.com/blackline13/rv-dump-stations/issues/new','public issue',True)}. Avoid sharing personal information.</p>
    <h2>Map credits</h2><p>Roads, water and boundaries from {link('https://www.naturalearthdata.com/','Natural Earth',True)}. Terrain from {link('https://registry.opendata.aws/terrain-tiles/','Mapzen Terrain Tiles',True)}. United States 3DEP and global GMTED2010 and SRTM data courtesy of the U.S. Geological Survey. Global ETOPO1 terrain data from NOAA. Canada terrain data contains information licensed under the Open Government Licence for Canada. {link('https://github.com/tilezen/joerd/blob/master/docs/attribution.md','Full terrain credits',True)}.</p>
    <p>{link('sitemap.xml','Sitemap')} &nbsp; {link('sitemap-index.xml','Sitemaps by state')} &nbsp; {link('assets/manrope-OFL.txt','Manrope font license')}</p>{end('')}'''
    make('data.html','Washington, Oregon and California RV dump station data and sources',ld['description'],body,ld,'data')
    urls=[('',last),('data.html',last)]
    urls+=[(path,last) for path in new_pages]
    urls+=[(pages[k],last) for k in by_state]
    urls+=[(route_path(state,r),last) for state in routes for r in routes[state]]
    urls+=[(page(s),s['checked']) for s in rows]
    grouped_sitemaps(urls)
    put('sitemap.txt',''.join(base+p+'\n' for p,_ in urls))
    put('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{base}{p}</loc><lastmod>{d}</lastmod></url>\n' for p,d in urls)+'</urlset>\n')
    put('llms.txt','# Washington, Oregon and California RV Dump Stations\n\n> Independent directory for Washington, Oregon and California. A dated snapshot, not live availability. Always keep dates, access limits, price conditions and closed status with each record. Cite the station URL and its operator source.\n\n## Directory\n\n'+''.join(f'- [{n}]({base}{p})\n' for n,p in [('Trip guides','guides.html'),('California I-5 by direction','routes/california-i-5.html'),('California map and station pages','california.html'),('California records','data/california.json'),('Oregon map and station pages','oregon.html'),('Washington map and station pages','washington.html'),('Oregon records','data/oregon.json'),('Washington records','data/washington.json'),('Methodology and source notes','data.html'),('All records','data/stations.json'),('Sitemap','sitemap.xml')])+'\n## Trip planning\n\nPotable water refers to the facility. Verify tank fill rules. Read lengthNote to distinguish campsite limits from dump lane access. Empty fields are unconfirmed.\n\n'+''.join(f'- [{path[7:-5].replace("-", " ").title()}]({base}{path})\n' for path in new_pages if path.startswith('guides/'))+'\n## Station pages\n\n'+''.join(f'- [{name(s)}, {s["city"]}, {s["state"]}]({s["url"]})\n' for s in data))
    put('.nojekyll','')
    put('assets/rv.svg',brand().replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" color="#166047" '))
if __name__=='__main__':
    assert len({s['id'] for s in rows})==len(rows)
    shutil.copytree('assets',dest/'assets',dirs_exist_ok=True)
    for s in rows:
        assert s['state'] in by_state and s['kind'] in kinds and s['status'] in statuses and s['access'] in visits,s['id']
        assert s['fee'] is None or s['fee']>=0,s['id']
        assert s['source'] and s['locationSource'] and s['lat'] and s['lng'],s['id']
    for state in regions:home(state)
    for s in rows:detail(s)
    for state in routes:
        for r in routes[state]:guide(state,r)
    new_pages=build_guides(by_state,regions,make,listing,start,end,routes,route_path,last)
    dataset()
    print('Built',len(rows),'records in',dest)


