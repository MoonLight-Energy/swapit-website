#!/usr/bin/env python3
"""Build the ready-made page copies, sharing cards, company details and sitemap
for myswapit.com.

Run from the site folder after any change to index.html:   python3 tools/build_pages.py

index.html is the master page. This script writes riders.html, hosts.html,
investors.html, environment.html, markets.html, team.html, privacy.html and
sitemap.xml, and refreshes the search and sharing tags at the top of index.html.
"""
import datetime, html, json, os, re

SITE = 'https://www.myswapit.com'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
esc = lambda s: html.escape(str(s), quote=True)

src = open('index.html', encoding='utf-8').read()
src = re.sub(r'<!--seo-->.*?<!--/seo-->', '<!--seo--><!--/seo-->', src, flags=re.S)
src = src.replace(' class="on" data-ssr', '')
if '<!--seo-->' not in src:
    src = re.sub(r'<link rel="canonical" id="canon" href="[^"]*">', '<!--seo--><!--/seo-->', src, count=1)
assert '<!--seo--><!--/seo-->' in src, 'head marker missing'
HOME_DESC = re.search(r'<meta name="description" content="([^"]*)">', src).group(1)

TITLES = {'home': 'Swap It: battery swapping in London', 'riders': 'For riders | Swap It',
          'hosts': 'Host an Energy Hub | Swap It', 'investors': 'For investors | Swap It',
          'environment': 'Environment | Swap It', 'markets': 'Our markets | Swap It',
          'team': 'Our team | Swap It', 'privacy': 'Privacy notice | Swap It'}
PRIORITY = {'home': '1.0', 'privacy': '0.3'}

ORG = {
    '@type': 'Organization', '@id': SITE + '/#org', 'name': 'Swap It', 'url': SITE + '/',
    'logo': SITE + '/img/swapit-logo-large.png', 'email': 'steven@myswapit.com',
    'telephone': '+44 7577 083 300', 'areaServed': 'London', 'description': HOME_DESC,
    'parentOrganization': {'@type': 'Organization', 'name': 'Moonlight Energy Ltd',
                           'url': 'https://www.moonlightenergy.co.uk/'},
}
WEBSITE = {'@type': 'WebSite', '@id': SITE + '/#site', 'url': SITE + '/', 'name': 'Swap It',
           'publisher': {'@id': SITE + '/#org'}}
LD = json.dumps({'@context': 'https://schema.org', '@graph': [ORG, WEBSITE]}, ensure_ascii=False).replace('</', '<\\/')


def first_paragraph(view):
    m = re.search(rf'<main data-view="{view}">(.*?)</main>', src, re.S)
    p = m and re.search(r'<p[^>]*>(.*?)</p>', m.group(1), re.S)
    text = re.sub(r'<[^>]+>', '', p.group(1)) if p else ''
    return html.unescape(' '.join(text.split()))[:300] or HOME_DESC


def head(path, title, desc):
    url = SITE + path
    return ('<!--seo-->\n'
            f'<link rel="canonical" id="canon" href="{esc(url)}">\n'
            '<meta property="og:site_name" content="Swap It">\n<meta property="og:type" content="website">\n'
            f'<meta property="og:title" content="{esc(title)}">\n'
            f'<meta property="og:description" content="{esc(desc)}">\n'
            f'<meta property="og:url" content="{esc(url)}">\n'
            f'<meta property="og:image" content="{SITE}/img/share/swapit.jpg">\n'
            '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
            '<meta property="og:image:alt" content="Swap It">\n<meta property="og:locale" content="en_GB">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            f'<meta name="twitter:title" content="{esc(title)}">\n'
            f'<meta name="twitter:description" content="{esc(desc)}">\n'
            f'<meta name="twitter:image" content="{SITE}/img/share/swapit.jpg">\n'
            f'<script type="application/ld+json">{LD}</script>\n'
            '<script defer src="/_vercel/insights/script.js"></script>\n'
            '<!--/seo-->')


urls = []
for view, title in TITLES.items():
    path = '/' if view == 'home' else '/' + view
    desc = HOME_DESC if view == 'home' else first_paragraph(view)
    s = src.replace('<!--seo--><!--/seo-->', head(path, title, desc), 1)
    s = re.sub(r'<title>[^<]*</title>', f'<title>{esc(title)}</title>', s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">', s, count=1)
    s = s.replace(f'<main data-view="{view}">', f'<main data-view="{view}" class="on" data-ssr>', 1)
    open('index.html' if view == 'home' else view + '.html', 'w', encoding='utf-8').write(s)
    urls.append((path, PRIORITY.get(view, '0.8')))

today = datetime.date.today().isoformat()
open('sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>\n' for u, pr in urls)
    + '</urlset>\n')
print(f'{len(urls)} pages and sitemap written')
