"""Hand-authored, stroke-based controls and navigation. No CDN requests."""
import html
def esc(s):
    return html.escape(str(s), quote=True)

paths={
 'private':'M4 11v9h16v-9M2 9l2-6h16l2 6v1a2.5 2.5 0 0 1-5 0 2.5 2.5 0 0 1-5 0 2.5 2.5 0 0 1-5 0 2.5 2.5 0 0 1-5 0zM10 20v-5h4v5',
 'info':'M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20M12 11v6m0-10v.3',
 'travel':'M3 21h11M5 21V4q0-1 1-1h6q1 0 1 1v17M5 10h8M13 13h2q2 0 2 2v2a2 2 0 0 0 4 0V8l-4-4M18 5v4q0 1 1 1h2',
 'federal':'M2 20l8-16 5 10 3-6 5 12H2m5-10 3 2 3-2',
 'map':'M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2zM9 3v16m6-14v16',
 'book':'M6 4q0-1 1-1h10q1 0 1 1v17l-6-4-6 4z',
 'data':'M4 6a8 3 0 1 0 16 0a8 3 0 1 0 -16 0M4 6v12a8 3 0 1 0 16 0V6M4 12a8 3 0 1 0 16 0',
 'locate':'M12 2v4m0 12v4M2 12h4m12 0h4M4 12a8 8 0 1 0 16 0a8 8 0 1 0-16 0M9.5 12a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0-5 0',
 'search':'M3 10.5a7.5 7.5 0 1 0 15 0a7.5 7.5 0 1 0-15 0M16 16l5 5',
 'filters':'M3 7h3m4 0h11M3 17h11m4 0h3M6 7a2 2 0 1 0 4 0a2 2 0 1 0-4 0M14 17a2 2 0 1 0 4 0a2 2 0 1 0-4 0',
 'money':'M16 7q-1-2-4-2c-5 0-6 6 0 7s5 7 0 7q-3 0-5-2m5-15v20',
 'clock':'M3 12a9 9 0 1 0 18 0a9 9 0 1 0-18 0M12 7v5l3 2',
 'pin':'M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0M9 10a3 3 0 1 0 6 0a3 3 0 1 0-6 0',
 'down':'M6 9l6 6 6-6',
 'right':'M9 6l6 6-6 6',
 'back':'M21 12H3m7-7-7 7 7 7',
 'go':'M3 10 21 3l-7 18-3-8z',
 'cancel':'M6 6l12 12M6 18 18 6',
 'plus':'M5 12h14m-7-7v14',
 'minus':'M5 12h14',
 'fit':'M3 9V4h5m8 0h5v5M3 15v5h5m8 0h5v-5',
 'park':'M12 2 5.5 11H9l-5 7h16l-5-7h3.5zM12 18v4',
 'rest':'M7 3 3 21M17 3l4 18M12 3v3m0 4v4m0 4v3',
 'local':'M2 9l10-6 10 6zM5 12v6m5-6v6m4-6v6m5-6v6M3 21h18',
 'open':'M3 12a9 9 0 1 0 18 0a9 9 0 1 0-18 0M8 12l3 3 5-6',
 'closed':'M3 12a9 9 0 1 0 18 0a9 9 0 1 0-18 0M6 18 18 6',
 'unknown':'M3 12a9 9 0 1 0 18 0a9 9 0 1 0-18 0M12 11v5M12 7.5v.3',
 'seasonal':'M4 5h16v16H4zM4 10h16M8 3v4m8-4v4m-8 7h.5m3.5 0h.5',
 'list':'M8 6h13M8 12h13M8 18h13M3 6h.3M3 12h.3M3 18h.3',
 'sort':'M8 20V4L4 8M16 4v16l4-4',
 'external':'M14 4h6v6m-9 3 9-9M9 5H4v15h15v-5',
 'download':'M5 15v5h14v-5M12 3v12l-5-5m5 5 5-5',
 'layers':'M2 8l10-5 10 5-10 5zM2 12l10 5 10-5M2 16l10 5 10-5',
 'guides':'M12 6Q8 3 2 4v15q6-1 10 2 4-3 10-2V4q-6-1-10 2v15M5 9h4M5 13h4M15 9h4M15 13h4',
 'sun':'M12 3v2M12 19v2M3 12h2M19 12h2M5.5 5.5L7 7M17 17l1.5 1.5M5.5 18.5L7 17M17 7l1.5-1.5M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0',
 'phone':'M5 3h4l2 5-2.5 2a12 12 0 0 0 5.5 5.5l2-2.5 5 2v4q0 2-2 2C10 21 3 14 3 5Q3 3 5 3z',
 'tag':'M3 3h9l10 10-9 9L3 12zM7.5 7.5h.2',
 'tick':'M5 12l5 5L20 6'
}
def icon(k):
    return f'<svg aria-hidden="true" class="ico i-{k}" viewBox="0 0 24 24"><path d="{paths[k]}"/></svg>'

def brand():
    return '''<svg viewBox="0 0 56 38" aria-hidden="true" class="rv"><path fill="currentColor" fill-rule="evenodd" d="M2 7Q2 3 6 3H37Q44 3 48 10L49 13H44L49 20H52Q55 20 55 24V30H49A7 7 0 0 0 35 30H21A7 7 0 0 0 7 30H2ZM8 10V18H21V10ZM26 10V26H33V10ZM37 14V20H45L41 14Z"/><g stroke="currentColor" stroke-width="3.8" fill="none"><circle cx="14" cy="30" r="3.6"/><circle cx="42" cy="30" r="3.6"/></g></svg>'''

def header(root='',mode='home'):
    home=root+'index.html'
    about=root+'data.html'
    find=f'<button type="button" id="near" class="primary" aria-label="Find stations near me">{icon("locate")}<span>Near me</span></button>' if mode=='home' else f'<a class="primary" href="{home}?near=1" aria-label="Find stations near me">{icon("locate")}<span>Near me</span></a>'
    return f'''<header><div class="top">
      <a href="{home}" class="brand" aria-label="RV Dump Stations home">{brand()}RV Dump Stations</a>
      <nav aria-label="Main">
      <a href="{home}" id="explore" class="{'active' if mode=='home' else ''}" aria-label="Explore">{icon("map")}<span>Explore</span></a>
      <a href="{home}?saved=1" id="saved" aria-label="Saved stations">{icon("book")}<span>Saved</span><b hidden></b></a>
      <a href="{root}guides.html" id="guides" class="{'active' if mode=='guides' else ''}" aria-label="Trip guides" title="Trip guides">{icon('guides')}<span>Guides</span></a>
      <a href="{about}" class="{'active' if mode=='data' else ''}" aria-label="Data and sources">{icon("data")}<span>Data &amp; sources</span></a>
      </nav>{find}
    </div></header>'''

