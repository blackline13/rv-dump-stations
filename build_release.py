"""Build both versions of the directory from repository files. Python 3.10+, offline.

Run python build_release.py from the repository. Use --write-docs to refresh only
the historical HTML pages in docs/ after validating both staged trees.
"""
import argparse
import csv
import html
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree as ET

OLD = 'https://blackline13.github.io/rv-dump-stations/'
origin = 'https://rvdumpfinder.pages.dev'
base = origin + '/'
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source', type=Path, default=Path(__file__).resolve().parent,
                    help='repository root, default is the directory containing this script')
parser.add_argument('--out', type=Path, help='output directory, default is .release inside the repository')
parser.add_argument('--write-docs', action='store_true', help='also replace the historical HTML pages inside docs/')
args = parser.parse_args()
if not __debug__:
    raise RuntimeError('Do not disable validation with Python -O')
root = args.source.resolve()
docs = root / 'docs'
stage = (args.out or root / '.release').resolve()
assert docs.is_dir() and docs.resolve() == docs
assert stage != root and not any(stage.is_relative_to(root / d) for d in ['docs','assets','.git'])
stage.mkdir(parents=True, exist_ok=True)


def get_legacy():
    # Use the original GitHub Pages sitemap as an immutable migration manifest.
    # Never silently delete or retarget a historical URL when its source disappears.
    urls = (docs / 'sitemap.txt').read_text(encoding='utf8').splitlines()
    assert urls == [x.text for x in ET.parse(docs / 'sitemap.xml').iter(NS + 'loc')]
    assert len(urls) == len(set(urls)) and urls[0] == OLD
    names = {}
    for url in urls:
        assert url.startswith(OLD)
        path = url[len(OLD):]
        assert path == '' or re.fullmatch(r'(?:[a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+\.html', path), path
        name = path or 'index.html'
        assert name not in names and (docs / name).resolve().is_relative_to(docs) and (docs / name).is_file()
        names[name] = url
    return names


def normalize(name, raw):
    # Match the release's bytes on both LF and CRLF checkouts, including its
    # original mixed-ending trip.js. Never translate binary assets.
    if name.endswith(('.webp', '.woff2')):
        return raw
    lf = raw.replace(b'\r\n', b'\n')
    if name in {'assets/base.css','assets/tokens.css','assets/manrope-OFL.txt','BingSiteAuth.xml'}:
        return lf
    data = lf.replace(b'\n', b'\r\n')
    if name == 'assets/trip.js':
        data = data.replace(b'     await response.text();\r\n', b'     await response.text();\n', 1)
    return data


def build_source():
    global allowed_targets
    # Run the original generator and its verification suite away from docs/.
    # Only the three public verification assets are inputs from the old site.
    with tempfile.TemporaryDirectory(prefix='source-', dir=stage) as directory:
        temp = Path(directory)
        for name in ('build.py','verify.py','guides.py','ui.py','stations.json','partners.json','explore.html'):
            shutil.copyfile(root / name, temp / name)
        shutil.copytree(root / 'assets', temp / 'assets', ignore=shutil.ignore_patterns('.DS_Store','Thumbs.db'))
        for program in ('build.py','verify.py'):
            subprocess.run([sys.executable, '-B', '-E', '-X', 'utf8', program], cwd=temp, check=True)
        shutil.copyfile(root / 'targets.py',temp/'targets.py')
        allowed_targets = json.loads(subprocess.check_output([sys.executable,'-B','-E','-X','utf8','targets.py'],cwd=temp))
        generated = temp / 'docs'
        data = {p.relative_to(generated).as_posix(): p.read_bytes()
                for p in generated.rglob('*') if p.is_file() and p.name != '.nojekyll'}
        for p in docs.iterdir():
            if p.is_file() and re.fullmatch(r'BingSiteAuth\.xml|google[a-z0-9]+\.html|[a-f0-9]{32}\.txt', p.name):
                data[p.name] = p.read_bytes()
        return {n:normalize(n, raw) for n, raw in data.items()}


legacy_names = get_legacy()
archive = build_source()
assert all(re.fullmatch(r'[\w./-]+', i) and not i.startswith('/') and '..' not in i for i in archive)
originals = archive['sitemap.txt'].decode().splitlines()
assert len(originals) == len(set(originals)) > 0
assert all(u.startswith(OLD) and (u == OLD or u.endswith('.html')) for u in originals)
pages = {(u[len(OLD):] or 'index.html'): ('/' + u[len(OLD):].removesuffix('.html'))
         for u in originals}
assert pages.keys() <= archive.keys() and pages['index.html'] == '/'
urls = [origin + path for path in pages.values()]
google, = [name for name in archive if re.fullmatch('google[a-z0-9]+[.]html', name)]
key, = [name for name in archive if re.fullmatch('[a-f0-9]{32}[.]txt', name)]
assert archive[key].decode().strip() == key[:-4]
assert archive[google].decode().strip() == 'google-site-verification: ' + google
assert ET.fromstring(archive['BingSiteAuth.xml']).findtext('user')
assert set(i for i in archive if i.endswith('.html')) == set(pages) | {google}
absolute = re.compile(re.escape(OLD) + r'([a-zA-Z0-9_./-]*)')
relative = re.compile(r'(\b(?:src|href)=")([^"]+)(")')


def replace_absolute(m):
    name = m[1] or 'index.html'
    assert name in archive, name
    return origin + pages.get(name, '/' + name)


def html_links(file, match):
    value = match[2]
    if value.startswith('#') or urlsplit(value).scheme:
        return match[0]
    assert not value.startswith('//')
    path = urljoin('/' + file, urlsplit(value).path).lstrip('/')
    assert path in archive, (file, value)
    suffix = value[len(urlsplit(value).path):]
    return match[1] + pages.get(path, '/' + path) + suffix + match[3]


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def migrate(name, raw):
    if name.endswith(('.webp', '.woff2')):
        return raw
    s = absolute.sub(replace_absolute, raw.decode('utf-8'))
    if name in pages:
        s = relative.sub(lambda match: html_links(name, match), s)
    if name == 'assets/app.js':
        s = once(s, """href="stations/'+item.id+'.html">""", """href="/stations/'+item.id+'">""")
    if name == 'assets/trip.js':
        s = once(s, "location.origin==='https://blackline13.github.io'&&location.pathname.startsWith('/rv-dump-stations/')",
                 "location.origin==='" + origin + "'")
    if name == 'privacy.html':
        s = once(s, 'GitHub Pages and Supabase', 'Cloudflare Pages and Supabase')
        s = once(s, '<a href="https://supabase.com/privacy"', '<a href="https://www.cloudflare.com/privacypolicy/" rel="noreferrer">Cloudflare privacy</a> · <a href="https://supabase.com/privacy"')
    assert 'blackline13.github.io' not in s.lower() and 'GitHub Pages' not in s
    assert not re.search(re.escape(base) + r'[\w./-]*\.html', s), name
    return s.encode('utf-8')


files = {name: migrate(name, raw) for name, raw in archive.items()}
files['robots.txt'] = ('User-agent: *\nAllow: /\n\nSitemap: ' + base + 'sitemap.xml\n').encode()
# Pages redirects .html normally. Only Google's verification file must keep its exact path.
# Serve a byte-identical non-HTML asset with an internal 200 proxy rule.
proof = google.removesuffix('.html') + '.txt'
assert proof not in files
files[proof] = archive[google]
files['_redirects'] = f'/{google} /{proof} 200\n'.encode()
files['404.html'] = b"""<!doctype html>
<html lang="en-US"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,follow">
<title>Page not found | RV Dump Stations</title>
<link rel="icon" href="/assets/rv.svg">
<style>
body{margin:0;background:#f9f8ef;color:#163e32;font:1rem/1.55 system-ui,sans-serif}
header{background:#123c31;padding:1.4rem 6vw}header a{color:white;font-weight:650;text-decoration:none}
main{margin:10vh auto;padding:0 6vw;max-width:38rem}h1{font-size:clamp(2rem,6vw,3.5rem);line-height:1.12;margin:.4em 0}
a{color:#115340;font-weight:650;text-underline-offset:.22em}nav{display:flex;gap:1.5rem;flex-wrap:wrap;align-items:center;margin-top:1.8rem}
nav a:first-child{background:#155442;color:white;padding:.7rem 1rem;text-decoration:none;border-radius:.6rem}
</style></head>
<body><header><a href="/">RV Dump Stations</a></header><main><strong>404</strong>
<h1>Page not found</h1><p>Find a dump station in Washington, Oregon or California by city or highway.</p>
<nav><a href="/">Search the map</a><a href="/guides">Browse trip guides</a></nav></main></body></html>
"""


class Page(HTMLParser):
    def __init__(self, name):
        super().__init__()
        self.ids, self.refs, self.canon, self.og, self.robots = set(), [], [], [], []
        self.feed(files[name].decode())

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'):
            assert a['id'] not in self.ids
            self.ids.add(a['id'])
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canon.append(a['href'])
        if tag == 'meta' and a.get('property') == 'og:url':
            self.og.append(a['content'])
        if tag == 'meta' and a.get('name') == 'robots':
            self.robots.append(a['content'])
        for k in ('href', 'src'):
            if k in a:
                self.refs.append(a[k])


def sitemap(name):
    return [x.text for x in ET.fromstring(files[name]).iter(NS + 'loc')]


assert files['sitemap.txt'].decode().splitlines() == sitemap('sitemap.xml') == urls
sections = sitemap('sitemap-index.xml')
assert len(sections) == 4 and set(sections) == {base + 'sitemap-' + s + '.xml' for s in ['pages','wa','or','ca']}
assert sorted(url for section in sections for url in sitemap(section[len(base):])) == sorted(urls)
assert all(archive[f] == files[f] for f in (key, google, 'BingSiteAuth.xml'))
by_url = {origin + path: name for name, path in pages.items()}
targets = set(by_url) | {base + f for f in files if not f.endswith('.html')}
anchors, hubs, ids = set(), set(), {}
link_count = 0
for u, name in by_url.items():
    doc = Page(name)
    assert doc.canon == doc.og == [u] and doc.robots[0].startswith('index,follow'), name
    ids[u] = doc.ids
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', files[name].decode(), re.S)[1])
    for link in doc.refs:
        if urlsplit(link).scheme and not link.startswith(base):
            continue
        x = urlsplit(urljoin(u, link))
        target = origin + x.path
        assert target in targets, (name, link)
        link_count += 1
        if x.fragment:
            anchors.add((target, x.fragment))
        if name in {'index.html', 'guides.html'}:
            hubs.add(target)
    for item in re.findall(re.escape(base) + r'[\w./-]*', json.dumps(ld)):
        assert item in targets, (name, item)
for target, fragment in anchors:
    assert fragment in ids[target], (target, fragment)
assert set(urls) <= hubs
assert Page('404.html').robots == ['noindex,follow']
llms = set(re.findall(re.escape(base) + r'[\w./-]*', files['llms.txt'].decode()))
assert llms <= targets
station_urls = {url for url in urls if url.startswith(base + 'stations/')}
assert station_urls and station_urls <= llms
for stem in ['stations','california','oregon','washington']:
    prefix = 'data/' + stem
    rows = json.loads(files[prefix + '.json'])
    assert rows == [item['properties'] for item in json.loads(files[prefix + '.geojson'])['features']]
    assert list(csv.DictReader(io.StringIO(files[prefix + '.csv'].decode('utf-8-sig')))) == [
        {k:'' if v is None else str(v) for k,v in row.items()} for row in rows]
    assert {row['url'] for row in rows} <= station_urls
    assert all(row['url'] == base + 'stations/' + row['id'] for row in rows)
    if stem == 'stations':
        assert station_urls == {row['url'] for row in rows}


def make_redirect(name):
    title = re.search('<title>(.*?)</title>',archive[name].decode())[1]
    assert '<' not in title and html.unescape(title)
    target = origin + pages[name]
    data = f"""<!doctype html>
<html lang="en-US"><head><meta charset="utf-8">
<title>{title}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<link rel="canonical" href="{target}">
<script>if(location.protocol==='https:'&&(location.search||location.hash))location.replace('{target}'+location.search+location.hash)</script>
<meta http-equiv="refresh" content="0;url={target}">
<style>body{{max-width:40em;margin:15vh auto;padding:1em;color:#123f36;background:#fafaf4;font:18px/1.6 system-ui,sans-serif}}a{{color:#135f49}}</style></head>
<body><main><h1>RV Dump Stations has moved</h1><p><a href="{target}">{title}</a></p><p>If this page does not redirect you, follow the link above to update your bookmark.</p></main></body></html>
"""
    assert data.count(target) == 4 and target in by_url and OLD not in data and 'noindex' not in data
    return normalize(name, data.encode())


def validate_output(folder, content):
    assert folder.resolve() == folder
    existing = {p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file()}
    assert not existing - set(content), f'Unexpected files under {folder}, use a fresh --out folder'
    assert all((folder / name).resolve() == folder / name for name in content)


def write_tree(folder, content):
    for name, data in content.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists() or path.read_bytes() != data:
            path.write_bytes(data)


missing = set(legacy_names) - set(pages)
assert not missing, f'Missing historical URLs, review before publishing: {sorted(missing)}'
legacy = {name:make_redirect(name) for name in legacy_names}
# Exclude public verification files from the Function to preserve the internal 200 rewrite.
headers={
 'Content-Security-Policy':"default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'self'; object-src 'none'; frame-ancestors 'none'",
 'X-Content-Type-Options':'nosniff',
 'X-Frame-Options':'DENY',
 'Referrer-Policy':'strict-origin-when-cross-origin',
 'Permissions-Policy':'camera=(), microphone=(), payment=(), geolocation=(self)',
 'Strict-Transport-Security':'max-age=31536000',
 'X-RV-Release':'8',
}
files['_headers']=('/*\n'+''.join('  '+k+': '+v+'\n' for k,v in headers.items())).encode()
files['_routes.json']=json.dumps(dict(version=1,include=['/*'],exclude=['/assets/*','/'+google,'/'+proof,'/'+key,'/BingSiteAuth.xml','/favicon.ico'])).encode()
routes=sorted(set(pages.values())|{'/'+k for k in files if k.startswith(('sitemap','data/')) or k in ['robots.txt','llms.txt']})
assert len(allowed_targets['station'])==len(station_urls)
worker=(root/'edge'/'worker.js').read_text('utf8')
for keyname,value in [('ROUTES',routes),('TARGETS',allowed_targets),('HEADERS',headers)]:
    worker=once(worker,'__RV_'+keyname+'__',json.dumps(value,ensure_ascii=True,separators=(',',':')))
assert '__RV_' not in worker and 'env.RV_WRITE_V8' in worker and 'rv_owner' not in worker
files['_worker.js']=worker.encode('utf8')
assert len(files) <= 1000 and max(map(len,files.values())) < 25 * 1024**2
out, redirects = stage / 'dist', stage / 'legacy-docs'
validate_output(out, files)
validate_output(redirects, legacy)
dest = stage / 'cloudflare-pages.zip'
mapping = stage / 'mapping.csv'
assert dest.resolve() == dest and mapping.resolve() == mapping
write_tree(out, files)
write_tree(redirects, legacy)
with mapping.open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['GitHub Pages','Cloudflare Pages'])
    writer.writerows((previous, origin + pages[name]) for name, previous in legacy_names.items())
with zipfile.ZipFile(dest, 'w') as z:
    for name in sorted(files):
        info = zipfile.ZipInfo(name, date_time=(2026,12,19,0,0,0))
        info.create_system = 0  # stable ZIP metadata across platforms
        z.writestr(info, files[name], compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
with zipfile.ZipFile(dest) as z:
    assert set(z.namelist()) == set(files) and all(z.read(k) == (out / k).read_bytes() for k in files)
if args.write_docs:
    # Do not copy generated sitemaps, assets or datasets onto the original host.
    write_tree(docs, legacy)
    assert all((docs / name).read_bytes() == data for name, data in legacy.items())
print(f'{origin} | {len(urls)} URLs | {len(station_urls)} stations | {link_count} internal links | {len(anchors)} anchor targets')
print(f'{len(files)} files | {dest} | {dest.stat().st_size} bytes')
print(f'{len(legacy)} historical pages staged. GitHub Pages docs ' + ('updated.' if args.write_docs else 'unchanged.'))
