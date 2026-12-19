"""Print a JSON allowlist for the optional anonymous trip collector."""
from pathlib import Path
from html.parser import HTMLParser
import json,re
from collections import defaultdict

def clean(t):
    return re.sub('[^a-z0-9]','',t.lower())
class Filters(HTMLParser):
    current=None
    def handle_starttag(self,tag,attrs):
        fields=dict(attrs)
        if tag=='select':self.current=fields.get('name')
        if tag=='option' and self.current and fields.get('value'):
            values['filter'].add(self.current+'-'+clean(fields['value']))
    def handle_endtag(self,tag):
        if tag=='select':self.current=None
if __name__=='__main__':
    values=defaultdict(set)
    values['term'].add('other')
    values['entry'].update('chatgpt perplexity claude gemini copilot google bing other unattributed'.split())
    values['quick-filter'].update(['day','free','open'])
    values['service'].update(['pump','rental','campground'])
    root=Path(__file__).parent
    for s in json.loads((root/'stations.json').read_bytes()):
        values['station'].add(s['id'])
        values['term'].add('station-'+s['id'])
        values['term'].add('city-'+clean(s['city'])+'-'+s['state'])
        for road in (s['road'] or '').split('/'):
            if road:values['term'].add('road-'+clean(road))
    for stem in ['index','california','oregon','washington']:
        Filters().feed((root/'docs'/(stem+'.html')).read_text(encoding='utf8'))
    print(json.dumps({k:sorted(v) for k,v in values.items()},separators=(',',':')))
