"""Offline integrity checks for the generated directory. Run after build.py."""
import csv,json,re,os
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
from xml.etree import ElementTree
import guides
os.chdir(Path(__file__).parent)
root=Path('docs')
rows=json.loads(Path('stations.json').read_bytes())
urls=(root/'sitemap.txt').read_text().splitlines()
assert len(set(urls))==len(urls)
assert urls==[u.text for u in ElementTree.parse(root/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
pages={s['id']:s for s in rows}
assert len(pages)==len(rows)
assert set(s['state'] for s in rows)==set(guides.states)
# The state maps and the site pages must partition the canonical URL set exactly.
origin=urls[0]
ns='{http://www.sitemaps.org/schemas/sitemap/0.9}'
assert origin.endswith('/') and origin.startswith('https://')
def read_map(name,parent,child):
    path=root/name
    assert 0<path.stat().st_size<52428800
    xml=ElementTree.parse(path).getroot()
    assert xml.tag==ns+parent and 0<len(xml)<=50000
    result=[x.findtext(ns+'loc') for x in xml if x.tag==ns+child]
    assert len(result)==len(xml) and len(set(result))==len(xml)
    assert all(u.startswith(origin) and len(u)<2048 and not urlsplit(u).fragment for u in result)
    return result

sections=read_map('sitemap-index.xml','sitemapindex','sitemap')
expected={code.lower():{origin+'stations/'+s['id']+'.html' for s in rows if s['state']==code} for code in guides.states}
expected['pages']={url for url in urls if not url.startswith(origin+'stations/')}
assert set(sections)=={origin+'sitemap-'+key+'.xml' for key in expected}
seen=set()
for key,group in expected.items():
    part=set(read_map('sitemap-'+key+'.xml','urlset','url'))
    assert part==group and not part.intersection(seen)
    seen.update(part)
assert seen==set(urls)
print('Grouped sitemap verified', {key:len(group) for key,group in expected.items()})

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set()
        self.refs=[]
        self.h1=0
        self.canonical=[]
    def handle_starttag(self,name,attrs):
        d=dict(attrs)
        if 'id' in d:
            assert d['id'] not in self.ids,d['id']
            self.ids.add(d['id'])
        if name=='h1':self.h1+=1
        if d.get('rel')=='canonical':self.canonical.append(d['href'])
        for key in ('href','src'):
            if key in d and not urlsplit(d[key]).scheme:self.refs.append(urlsplit(d[key]))
canonical=[]
ids={}
targets=set()
for f in root.rglob('*.html'):
    if f.name.startswith('google'):continue
    src=f.read_text(encoding='utf8')
    doc=Links()
    doc.feed(src)
    assert doc.h1==1 and len(doc.canonical)==1,f
    canonical+=doc.canonical
    ids[f.resolve()]=doc.ids
    for r in doc.refs:
        target=(f.parent/r.path if r.path else f).resolve()
        assert target.is_relative_to(root.resolve()) and target.is_file(),(f,r)
        if r.fragment:targets.add((target,r.fragment))
    ld=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',src)[1])
    if f.parent.name=='stations':
        row=pages[f.stem]
        assert ld['mainEntity']['telephone']=='+1-'+row['phone']
        assert row['source'] in ld['citation']
        assert set(row['visitSources'].split(' | '))<=set(ld['citation'])
        assert sorted(re.findall('data-report="([a-z]+)"',src))==['closed','fee','open']
        assert ld['dateModified']==row['checked']
    if f.parent.name=='guides':
        state=next(key for key,name in guides.states.items() if f.name.startswith(name.lower()+'-'))
        group=[s for s in rows if s['state']==state]
        if f.stem.endswith(('-free','-without-camping')):
            group=[s for s in group if s['access']=='public' and s['status']!='closed' and (not f.stem.endswith('-free') or s['fee']==0)]
        else:group=[s for s in group if guides.guidepath(state,s['city'])==f.relative_to(root).as_posix()]
        assert group and sorted(s['id'] for s in group)==sorted(Path(x['url']).stem for x in ld['itemListElement']),f
        assert len(group)==ld['numberOfItems']
for target,key in targets:assert key in ids[target],(target,key)
assert sorted(canonical)==sorted(urls)
for state,stem in [('', 'stations'),*((x,y.lower()) for x,y in guides.states.items())]:
    records=json.loads((root/'data'/(stem+'.json')).read_bytes())
    assert [s for s in rows if not state or s['state']==state]==[{k:v for k,v in s.items() if k!='url'} for s in records]
    geo=json.loads((root/'data'/(stem+'.geojson')).read_bytes())['features']
    assert [s['properties'] for s in geo]==records
    with (root/'data'/(stem+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        assert list(csv.DictReader(f))==[{k:'' if v is None else str(v) for k,v in s.items()} for s in records]
assert all(re.fullmatch(r'\d{3}-\d{3}-\d{4}',s['phone']) and s['phoneLabel'] for s in rows)
assert all(s['potable'] in ('yes','no',None) and (s['allDay'] is None or type(s['allDay']) is bool) for s in rows)
# Exercise both disclosure types without adding a public partner or writing a file.
saved=guides.partners
try:
    guides.partners=[dict(type=t,state='CA',city='San Diego',name='Fixture',url='https://example.org/',category='pump') for t in ('sponsored','affiliate')]
    test=guides.sponsors('CA','San Diego')
    assert 'Sponsored placement' in test and 'Affiliate link' in test
    assert test.count('rel="sponsored nofollow noopener noreferrer"')==2 and not guides.sponsors('OR','Newport')
finally:guides.partners=saved
print(f'Passed {len(pages)} station records, {len(canonical)} pages, all local links and anchors, reports, disclosures, structured data and exports.')
