"""The site switcher in the header: the logo goes to this site's main page, and the arrow beside it opens a
"Choose Option" menu with all three sites. The menu's width, wording and order are the same everywhere.
This file is identical in 10boot-website, bootcamp-website and guides-website. Change all three together."""

# Set to True, in all three repositories, when the guides are ready to be linked from 10boot.com and Bootcamp.
GUIDES_OPEN = False
# name, address, line underneath
SITES = [('10Boot', 'https://10boot.com/', 'Videos and streams'),
         ('Bootcamp', 'https://bootcamp.10boot.com/', 'Clan and events'),
         ('Guides', 'https://guides.10boot.com/', 'Boss guides')]
ARROW = '<svg viewBox="0 0 9 5" width="18" height="10" aria-hidden="true"><path d="M0 0h9v1H8v1H7v1H6v1H5v1H4V4H3V3H2V2H1V1H0z"/></svg>'

def html(here, logo):
    """here: this site's name in SITES. logo: the picture and name that link to its main page."""
    rows = ''
    for name, url, line in SITES:
        if name == here: rows += f'<li><a class="row here" href="/" aria-current="true">Visit <span>{name}</span><small>You’re here</small></a></li>'
        elif name == 'Guides' and not GUIDES_OPEN: rows += f'<li><div class="row off">Visit <span>{name}</span><small>Coming soon</small></div></li>'
        else: rows += f'<li><a class="row" href="{url}">Visit <span>{name}</span><small>{line}</small></a></li>'
    return (f'<div class="brand"><a class="name" href="/">{logo}</a>'
            f'<button class="swap" type="button" aria-label="Switch site" title="Switch site" aria-expanded="false" aria-controls="sites">{ARROW}</button>'
            f'<div class="sites" id="sites" hidden><p>Choose Option</p><ul>{rows}<li><button class="row cancel" type="button">Cancel</button></li></ul></div></div>')

CSS = '''
/* site switcher, from switcher.py */
.bar .brand{position:relative;display:flex;align-items:center;flex:none}
.brand button{font:inherit;color:inherit;border:0;background:none;padding:0;margin:0;cursor:pointer}
.brand .name{gap:12px;min-height:44px}.brand .name b{white-space:nowrap}.brand .name:hover b{color:#fff}
.brand .swap{flex:none;display:grid;place-items:center;width:44px;height:44px;margin-left:2px}
.swap svg{display:block;fill:var(--orange);filter:drop-shadow(2px 2px 0 var(--ink));shape-rendering:crispEdges}.swap:hover svg{fill:#fff}
.swap[aria-expanded=true] svg{transform:scaleY(-1);filter:drop-shadow(2px -2px 0 var(--ink))}
.brand button:focus-visible{outline:2px solid var(--yellow);outline-offset:2px}
.sites{position:absolute;left:0;top:calc(100% - 2px);z-index:9;width:340px;background:#5d5447;border:2px solid var(--ink);outline:2px solid #5d5447;padding:2px;box-shadow:6px 6px 0 rgba(0,0,0,.35)}
.sites[hidden]{display:none}
.sites p{margin:0;background:var(--ink);color:#c6b89d;font:400 32px/1 "RS Bold",sans-serif;padding:2px 8px 4px}
.bar .sites ul,.bar .sites li{display:block;height:auto;padding:0;border:0}
.bar .sites .row{display:block;width:100%;min-height:44px;padding:7px 8px 8px;color:#fff;font:400 32px/1 "RS Plain",sans-serif;text-shadow:2px 2px 0 var(--ink);text-align:left}
.bar .sites .row::after{display:none}.bar .sites .row span{color:var(--yellow)}
.bar .sites .row small{display:block;margin-top:3px;font:15px/1.3 system-ui,-apple-system,"Segoe UI",sans-serif;color:#eee5d0;text-shadow:none}
.bar .sites .here{background:#3a3329}.bar .sites .off,.bar .sites .off span{color:#aa9f8b}.bar .sites .off small{color:#c6bba6}
.bar .sites a.row:hover,.bar .sites a.row:focus-visible,.bar .sites button.row:hover{background:#756a5a}
@media(max-width:700px){.bar .sites p,.bar .sites .row{font-size:24px}.sites{width:min(300px,calc(100vw - 32px))}}
@media(max-width:430px){.bar .brand b{font-size:24px}.bar .in{gap:6px}.brand .name{gap:8px}.brand .swap{width:40px}}
@media(max-width:400px){.brand .name img{display:none}}
@media(max-width:359px){.bar .in{gap:4px}.brand .swap{width:36px;margin:0}.bar .watch a{width:34px}}
'''

JS = '''
// Site switcher, from switcher.py: the arrow opens it; a click elsewhere, Cancel or Escape closes it.
{
  const swap = document.querySelector('.swap'), sites = document.getElementById('sites');
  const show = o => { sites.hidden = !o; swap.setAttribute('aria-expanded', o); };
  document.addEventListener('click', e => {
    if (swap.contains(e.target)) show(sites.hidden);
    else if (!sites.contains(e.target) || e.target.closest('.cancel')) show(false);
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !sites.hidden) { show(false); swap.focus(); } });
}
'''
