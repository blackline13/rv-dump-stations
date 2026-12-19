"""Curated guides and station actions. The station file supplies every listing."""
from ui import esc, icon
from urllib.parse import quote_plus, urlencode, urlsplit
from pathlib import Path
import json

__all__=['more_links','call_link','quick','interstate','report','build_guides']
states={'CA':'California','WA':'Washington','OR':'Oregon'}
cities={
 'CA':{
  'San Diego':'Both city dumps are in Mission Bay. Use the RV turnout on East Mission Bay Drive for Playa Pacifica. At South Shores, follow the boat launch entrance to the north end of the parking lot. Check access before making the detour from I-5.',
  'Madera':'Compare the fairgrounds on West Cleveland Avenue with the travel centers on Avenue 12 and Avenue 17. Check payment instructions at the fairgrounds before paying online. Call the travel centers for a same-day price.',
  'El Centro':'On I-8, match the Sunbeam rest area to your direction of travel. The Pilot dealer on Wake Avenue is a separate option if you are already in town.',
  'San Clemente':'San Onofre has separate entrances for Bluffs and San Mateo. Confirm dump-only entry with the park before paying for day use. The fee at nearby San Clemente State Beach does not establish a rate for either San Onofre campground.',
  'Lodi':'Two travel centers on North Thornton Road serve the I-5 corridor. Flying J is at 15100 and Love’s at 15250. Ask which entrance leads to the RV lanes and check the dump charge before pulling in.',
  'Bakersfield':'Compare the Taft Highway and Zachary Avenue stops before choosing your approach. Ask the store whether the dump lane is operating and whether a fuel purchase changes the fee.'},
 'OR':{
  'Florence':'The Port of Siuslaw is on Harbor Street. Compare its visitor rate with the two state park stops on US 101. At Washburne, look for the day-use area. Check parking costs even if the dump fee is zero.',
  'Newport':'Two state parks and the Port of Newport marina have separate rules. At South Beach, confirm whether you are heading to the marina or the state park before paying a fee.',
  'Eugene':'Check the River Avenue treatment plant first for a day visit. Richardson Park has a separate dump status. A campsite reservation there does not guarantee that the dump is available.'},
 'WA':{
  'Olympia':'The LOTT facility on Franklin Street has limited service days and an entrance between A and B avenues. Check its construction notice first. Millersylvania State Park has separate pass and dump fees.',
  'Ridgefield':'Choose the Gee Creek ramp for your direction of travel. The two rest area listings serve opposite sides of I-5. Paradise Point is a separate park stop with pass requirements.',
  'Yakima':'Selah Creek has separate I-82 approaches at different mileposts. Check your direction first. For a stop in town, review the seasonal restrictions at Yakima Sportsman State Park.'}}
tips={
 'WA':'At Washington state parks, check both the dump fee and pass requirement. Registered campers may qualify for a waiver at their own park. Check seasonal schedules before driving to a park.',
 'OR':'Oregon’s participating state parks charge for dumping. Other parks may still charge for day parking. Check the fee note for the specific site and bring a way to pay on the day of your visit.',
 'CA':'California facilities set their own fees. Check for park entrance costs and day-use restrictions. A working rest area does not guarantee an operating dump lane.'}
free_tips={
 'WA':'For personal RVs, compare the municipal stops in Olympia and Bremerton. The Elma rest area is on the eastbound side of SR 8. A missing fee at another rest area means the price is unconfirmed.',
 'OR':'Eugene lists a no-charge municipal option. On the coast, compare state park dump charges with their separate parking rules, especially at Washburne and Bullards Beach.',
 'CA':'The public options in this list are in Vallejo and San Diego’s Mission Bay. Resident-only programs and free dumping bundled with a paid camping stay are excluded.'}
issues='https://github.com/blackline13/rv-dump-stations/issues/new'
services={'campground':'RV campgrounds','pump':'Mobile RV pump-out','rental':'RV rentals'}
partners=json.loads(Path(__file__).with_name('partners.json').read_bytes())

def guidepath(state,topic):
    return 'guides/'+states[state].lower()+'-'+topic.lower().replace(' ','-')+'.html'
def station(s):return 'stations/'+s['id']+'.html'
def call_link(s):
    if not s['phone']:return ''
    label=esc(s['phoneLabel'])
    return f'<a class="action" href="tel:+1{s["phone"].replace("-","")}" title="{label}" aria-label="Call {label} at {s["phone"]}">{icon("phone")}{s["phone"]}</a>'
def quick(s):
    return f'<div class="actions" data-stop="{s["id"]}"><a class="action" href="../{states[s["state"]].lower()}.html?station={s["id"]}">{icon("pin")}Show on map</a>{call_link(s)}</div>'
def report(s):
    buttons=''
    for k,t in [('open','Confirm working'),('closed','Report closure'),('fee','Report price')]:
        url=issues+'?'+urlencode({'title':t+' • '+s['name']+', '+s['state'],'body':'Station ID '+s['id']+'\nVisit date (YYYY-MM-DD) \nObservation or dump fee in USD \nOptional operator link \nPlease omit personal information.'})
        buttons+=f'<a target="_blank" rel="noopener noreferrer" href="{esc(url)}" class="action" data-report="{k}">{t}</a>'
    return f'''<section class="feedback" id="report" data-stop="{s['id']}"><h2>Visited this station?</h2>
    <p class="fine" id="report-note"><span id="report-mode">Use a public GitHub issue to suggest an update. Sign-in required.</span> We check reports before changing a listing. <a href="../privacy.html">Privacy</a></p>
    <div class="actions">{buttons}</div>
    <form hidden id="trip-report"><div class="fields">
    <label>Visit date<input required type="date" name="visited"></label>
    <label hidden id="amount">Dump fee in USD<input name="amount" type="number" inputmode="decimal" min="0" max="999" step="0.01" placeholder="0 for free"></label></div>
    <p class="fine" id="report-help"></p><div class="actions"><button type="submit" class="action primary">Review report</button><button type="button" id="cancel-report" class="action">Cancel</button></div>
    </form><p role="status" class="fine" id="report-result"></p></section>'''
def more_links(s):
    state=s['state']
    city=s['city']
    area=city+', '+state
    links=''
    if city in cities[state]:links+=f'<a href="../{guidepath(state,city)}">{esc(city)} guide</a>'
    for tag,label in services.items():
        query=quote_plus(label+' near '+area)
        links+=f'<a data-service="{tag}" href="https://www.google.com/maps/search/?api=1&amp;query={query}" target="_blank" rel="noopener noreferrer">{label} {icon("external")}</a>'
    return f'''<h2>More near {esc(area)}</h2><p class="fine">Service searches open Google Maps. Confirm availability and costs with the provider.</p>
    <div class="sources">{links}</div>{sponsors(state,city)}
    <p class="fine"><a href="../services.html">Compare services or suggest a local business</a></p>'''
def sponsors(state,city):
    result=''
    for p in partners:
        if (state,city)!=(p['state'],p['city']):continue
        disclosure='Affiliate link · We may earn a commission' if p['type']=='affiliate' else 'Sponsored placement'
        result+=f'<aside class="placement"><small>{disclosure}</small><p><a data-service="{p["category"]}" data-paid="1" href="{esc(p["url"])}" target="_blank" rel="sponsored nofollow noopener noreferrer">{esc(p["name"])} · {services[p["category"]]}</a></p></aside>'
    return result
def item(s,details=True):
    fee='Fee unconfirmed' if s['fee'] is None else 'Free dump' if s['fee']==0 else '$'+str(s['fee'])+(' + pass' if s['state']=='WA' and s['kind']=='park' else '')
    status={'open':'Reported open','unknown':'Check status','closed':'Closed','seasonal':'Seasonal'}[s['status']]
    access={'public':'Day use','unknown':'Confirm day access','guests':'Guests only','members':'Members only','customers':'Customers only','residents':'Residents only'}[s['access']]
    direction=' · '+s['direction'] if s['direction'] else ''
    conditions=''.join('<p>'+esc(t)+'</p>' for t in [s['hours'],s['feeNote'],s['note']] if t) if details else ''
    return f'''<section class="stop"><div class="eyebrow">{esc(s["city"])} · {s["state"]}{direction}</div>
    <h3><a href="../{station(s)}">{esc(s["name"])}</a></h3>
    <div class="meta"><span class="state {s["status"]}">{icon(s["status"])}{status}</span><strong>{fee}</strong><span>{access}</span><span>Checked {s["checked"]}</span></div>
    <p>{esc(s["address"])}</p>{conditions}
    {quick(s)}</section>'''
def interstate(selected):
    public=[s for s in selected if s['access']=='public' and s['status']!='closed']
    closed=[s for s in selected if s['status']=='closed']
    body=f'''<h1>I-5 RV dump stations in California</h1>
    <p>Of {len(selected)} listings, {len(public)} allow day visits and have no reported closure. Check each dump before leaving. Both directions include off-highway options that can require a detour.</p>
    <div class="actions"><a class="action primary" href="#northbound">Northbound ↑</a><a class="action primary" href="#southbound">Southbound ↓</a><a class="action" href="#closures">Closures ({len(closed)})</a></div>'''
    for direction in ['Northbound','Southbound']:
        group=[s for s in selected if s['status']!='closed' and s['direction'] in [None,direction]]
        group.sort(key=lambda x:x['lat'],reverse=direction=='Southbound')
        check=[s for s in group if s['access']!='public']
        anchor=direction.lower()
        body+=f'<h2 id="{anchor}">{direction}</h2><p>Day visitor stops in approximate travel order. <a href="#{anchor}-check">Check access at {len(check)} other stops</a>.</p>'
        body+=''.join(item(s) for s in group if s['access']=='public')
        body+=f'<h2 id="{anchor}-check">{direction} · Check access first</h2><p>Ask about dump-only entry, camping requirements and entry fees.</p>'
        body+=''.join(item(s,False) for s in check)
        body+='<a class="back" href="#main">Back to directions ↑</a>'
    body+='<h2 id="closures">Reported closures</h2><p>Check the operator’s update before including these in your route.</p>'
    return body+''.join(item(s) for s in closed)


def build_guides(by_state,regions,make,listing,start,end,routes,route_path,last):
    pages=[]
    for p in partners:
        assert p['state'] in states and any(s['city']==p['city'] for s in by_state[p['state']])
        url=urlsplit(p['url'])
        assert url.scheme=='https' and url.hostname and not url.username and not url.password
        assert p['type'] in ('affiliate','sponsored') and p['category'] in services and p['name'].strip()
    def standalone(path,title,desc,body,kind='WebPage'):
        make(path,title,desc,start('')+body+end(''),{'@type':kind,'name':title,'description':desc,'dateModified':last},'guides' if path=='guides.html' else 'article')
        pages.append(path)
    index='''<h1>RV dump station guides</h1><p>Choose a state, then compare day stops, free dumps or the route ahead. Each listing has a source and a check date. Call ahead for today’s conditions.</p>
    <div class="actions">'''+''.join(f'<a class="action" href="#{st}">{area}</a>' for st,area in states.items())+'</div>'
    for state,area in states.items():
        rows=by_state[state]
        index+=f'<section class="region" id="{state}"><h2>{area}</h2><p>{tips[state]}</p>'
        public=[s for s in rows if s['access']=='public' and s['status']!='closed']
        public.sort(key=lambda s:(s['city'],s['name']))
        free=[s for s in public if s['fee']==0]
        assert free
        for topic,group in [('free',free),('without-camping',public),*((city,[s for s in rows if s['city']==city]) for city in cities[state])]:
            path=guidepath(state,topic)
            is_city=topic in cities[state]
            if is_city:
                assert len(group)>1
                label=topic
                title=f'RV dump stations in {topic}, {state}'
                intro=cities[state][topic]
                query='city='+quote_plus(topic)
                if topic==next(iter(cities[state])):index+='<h3>By city</h3><div class="guide-links">'
            elif topic=='free':
                label='Free dumps'
                title='Free RV dump stations in '+area
                intro=free_tips[state]+' These day-use stops list a $0 dump fee. Parking or entry charges may still apply.'
                query='access=public&amp;fee=free&amp;availability=active'
                index+='<div class="pair">'
            else:
                label='Without camping'
                title=f'RV dump stations without camping in {area}'
                intro='These facilities allow day visitors without an overnight stay. We exclude reported closures and places with unclear day access. '+tips[state]
                query='access=public&amp;availability=active'
            if is_city:index+=f'<a href="{path}">{label} <small>{len(group)}</small></a>'
            else:index+=f'<a href="{path}"><span>{label}</span><strong>{len(group)} {icon("right")}</strong></a>'
            if topic=='without-camping':index+='</div>'
            nopen=sum(s['status']=='open' for s in group)
            summary=f'{len(group)} listings · '+(f'{nopen} reported open' if nopen else 'Confirm status before travel')+f' · Checked {last}'
            body=start(state=state)+f'<h1>{esc(title)}</h1><p>{esc(intro)}</p><p class="fine">{summary}</p>'
            body+=f'<div class="actions"><a class="action primary" href="../{area.lower()}.html?{query}">{icon("map")}View on map</a><a class="action" href="../guides.html#{state}">{area} guides</a></div>'
            if len(group)>12:
                letters=sorted(set(s['city'][0] for s in group))
                body+='<div class="letters" aria-label="Jump to city initial">'+''.join(f'<a href="#cities-{l}">{l}</a>' for l in letters)+'</div>'
            initial=''
            for s in group:
                if len(group)>12 and s['city'][0]!=initial:
                    initial=s['city'][0]
                    body+=f'<h2 id="cities-{initial}">{initial}</h2>'
                body+=item(s)
            make(path,title+' | Fees and access',f'Compare {len(group)} stops. '+intro[:210].rsplit('. ',1)[0].rstrip('.')+'.',body+end(),listing(group),'guides')
            pages.append(path)
        index+='</div><h3>By highway</h3><div class="guide-links">'
        for r in routes[state]:index+=f'<a href="{route_path(state,r)}">{r}</a>'
        index+=f'</div><p><a href="{area.lower()}.html">All {len(rows)} {area} stations on the map →</a></p></section>'
    standalone('guides.html','RV dump station guides by state, city and route','Compare free dumps, stops without camping and highway access in California, Oregon and Washington.',index,'CollectionPage')
    suggest=issues+'?'+urlencode({'title':'Local RV service suggestion','body':'Public business name\nCity and state\nService area\nService type\nOfficial business website\nPublic pricing link\nPlease omit private contact details.'})
    standalone('services.html','RV services for your trip','Compare RV pump-out services, campgrounds and RV rental terms before booking.',f'''<h1>RV services for your trip</h1>
    <p>Each station page links to local searches around its town. Contact providers directly for coverage and prices. We do not take bookings or payments.</p>
    <h2>Mobile RV pump-out</h2><p>When a dump is closed or your rig cannot move, check whether a mobile provider can reach the site. Ask about mileage, hose reach, tank capacity, disposal charges and the minimum call-out fee.</p>
    <h2>Campgrounds</h2><p>Ask if dumping is included with a stay and whether a day visitor can pay separately. Compare your total length with the approach, campsite and dump lane.</p>
    <h2>RV rentals</h2><p>Check the tank return policy, cleaning fee and drop-off time before booking. Leave time to reach a second dump if the first is unavailable.</p>
    <div class="actions"><a class="action primary" href="index.html">Find a station</a><a class="action" href="guides.html">Browse guides</a></div>
    <h2>For operators</h2><p>Suggest an RV service in California, Oregon or Washington for editorial review. Include its official website, coverage area and public rates. Submissions are public and require a GitHub account.</p>
    <p><a href="{esc(suggest)}" target="_blank" rel="noopener noreferrer">Suggest a service {icon("external")}</a></p>
    <p class="fine">We label paid placements and commission links where they appear. Commercial relationships cannot change station status, prices or map order. Local search links are unpaid.</p>''')
    standalone('privacy.html','Privacy and visitor reports','How the directory handles location, local search, saved stations and visitor reports.',privacy())
    return pages

def privacy():
    return '''<h1>Privacy and visitor reports</h1>
    <h2>Location and search</h2><p>Near me asks for permission. Distance calculations happen in this browser. Saved stations stay on this device. Search text and current filters can appear in the address bar, history and links you share. Avoid entering personal information.</p>
    <h2>Optional usage statistics</h2>
    <p id="usage-note">Counters are off by default. The directory works without them. If you used our old address, your browser keeps that choice separate. We only count activity here after you select Enable counters on this site.</p>
    <p>If enabled, we send events through our site to Supabase for daily totals and keep a copy in this browser. One trusted interaction per visible page (a click, tap, wheel movement or navigation key) counts as an active page. We store its directory path and referral category without query parameters. No keystroke or pointer details are sent. Events cover referral categories, station views, filters, searches and clicks on maps, phone numbers and service links. Searches use a list of station, city and route identifiers. Other searches count as “other”. We exclude raw search text, GPS coordinates, phone numbers and visitor IDs from these totals.</p>
    <div class="actions" id="controls" hidden><button class="action" id="opt" type="button" aria-describedby="opt-status">Enable counters</button><button class="action" id="download-counts" type="button" hidden>Download local totals</button></div><p class="fine" role="status" id="opt-status"></p>
    <p>Turning counters off stops future counting here and clears this browser’s totals. Daily totals already sent cannot be linked back to you. Old counts are cleared on activity after 90 days. We respect Global Privacy Control and Do Not Track.</p>
    <h2>Automated requests and abuse prevention</h2>
    <p>Separately, the server counts requests that identify as crawlers or automated tools, including search and AI crawlers. It records daily counts, public page paths, a crawler label, the identification method and the time of the latest request. We compare IP addresses with published network lists when available. An unverified label can be inaccurate. These totals cover up to 90 days and older rows are removed on activity. We skip requests carrying Do Not Track or Global Privacy Control signals for these statistics.</p>
    <p>For rate limits, the server derives a temporary code from a network address. The code changes every 15 minutes. Older codes are removed as new traffic arrives. Directory statistics do not store raw IP addresses, full user agents or query strings.</p>
    <p>GitHub Pages and Supabase receive standard network information such as an IP address when serving requests and may keep operational logs. <a href="https://supabase.com/privacy" rel="noreferrer">Supabase privacy</a> · <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noreferrer">GitHub privacy</a>.</p>
    <h2>Reports and external links</h2><p id="privacy-report">A report goes to the directory through Supabase after you press Send report. We store the station, visit date, submission day, observation, optional fee and review status. The review queue is private. Reports older than one year are cleared when new ones arrive. Verified changes may appear on the station page. A separate public GitHub option is available if the form is unavailable. It requires sign-in and displays your username and submitted text. Omit personal information.</p><p>Calls go through your phone app. Maps, operator websites and GitHub handle data according to their own policies. The directory does not process payments.</p>'''
