"""Build the Flowrate site pages into the repo.

Shared pieces (top bar + header, reviews, call-to-action band, footer) are taken from the homepage
(index.html) so every page matches it; links inside them are rewritten for each page's folder depth.
Run:  python3 build.py /path/to/repo
"""
import html.parser
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content_services import SERVICES, BY_SLUG, HEATING, PLUMBING  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/flowrate-plumbing'
HOME = open(os.path.join(REPO, 'index.html')).read()

PHONE_DISPLAY, PHONE_TEL, WA = '07982 303749', 'tel:+447982303749', 'https://wa.me/447982303749'
GOOGLE = 'https://maps.google.com/?cid=4164767496502440447'
AREAS = ['Telford', 'Wellington', 'Shifnal', 'Bridgnorth', 'Much Wenlock', 'Shrewsbury']

# Pages that exist (path relative to site root, '' = home). Links to anything else fall back.
BUILT = {'', 'services/'} | {f'services/{s["slug"]}/' for s in SERVICES}
OTHER_PAGES = {'About': 'about/', 'FAQs': 'faqs/', 'Privacy policy': 'privacy-policy/', 'Cookie policy': 'cookie-policy/',
               'Terms': 'terms/', 'Sitemap': 'sitemap/', 'Reviews': 'reviews/', 'Contact': 'contact/'}

H = "font-family: 'Inter Tight', Inter, sans-serif"
NAVY, TEAL, ORANGE, MUTED, BORDER = '#0F1B2D', '#08708A', '#E8731A', '#475467', '#E7E5E0'
P_PHONE = '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"></path>'
P_WA = '<path d="M21 11.5a8.4 8.4 0 0 1-12.4 7.4L3 21l2.1-5.4A8.5 8.5 0 1 1 21 11.5z"></path>'
P_CHECK = '<path d="M20 6 9 17l-5-5"></path>'
P_CHEV = '<path d="M9 6l6 6-6 6"></path>'
P_PLUS = '<path d="M12 5v14M5 12h14"></path>'
P_FLAME = '<path d="M12 2c1 3.5 5 5.5 5 10a5 5 0 0 1-10 0c0-2 1-3.5 2-4.5 0 2 1 3 2 3 0-3-1-5.5 1-8.5z"></path>'
P_DROP = '<path d="M12 2.7s6 6.5 6 11.3a6 6 0 0 1-12 0c0-4.8 6-11.3 6-11.3z"></path>'
P_ALERT = '<path d="M12 3 2 20h20L12 3z"></path><path d="M12 10v4M12 17h.01"></path>'
P_INFO = '<circle cx="12" cy="12" r="9"></circle><path d="M12 11v5M12 8h.01"></path>'
STAR = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="#F5A524"><path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"></path></svg>'


def icon(path, color, size=18, sw=2.2, extra=''):
    return (f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{extra}>{path}</svg>')


def strip_tags(s):
    return re.sub(r'<[^>]+>', '', s).replace('&amp;', '&').strip()


# ---------------------------------------------------------------- shared chunks from the homepage
def home_chunk(a, b, inclusive=False):
    i = HOME.index(a)
    j = HOME.index(b, i)
    return HOME[i:j + (len(b) if inclusive else 0)]


TOP = home_chunk('<!-- Utility bar -->', '<!-- Hero -->')
REVIEWS = home_chunk('<!-- Reviews -->', '<!-- Areas + hours -->')
CTA = home_chunk('<!-- CTA band -->', '<!-- Footer: full site map -->')
FOOTER = home_chunk('<!-- Footer: full site map -->', '</footer>', True)
HOME_STYLE = HOME.split('<style>', 1)[1].split('</style>', 1)[0]


def target_for(href, text, prefix):
    """Where a link in a shared chunk should point from a page at `prefix` depth."""
    if re.match(r'^(https?:|tel:|mailto:)', href):
        return href
    def page(path, fallback):
        if path in BUILT:
            return prefix + path
        return '#' if fallback == '#' else prefix + fallback
    if href.startswith('services/'):
        return prefix + href
    if href == '#top':
        return prefix or '#top'
    if href == '#services':
        return page('services/', '#services')
    if href == '#areas':
        slug = text.lower().replace(' ', '-')
        if text in AREAS:
            return page(f'areas/{slug}/', '#areas')
        return page('areas/', '#areas')
    if href in ('#reviews', '#contact'):
        return page(href[1:] + '/', href)
    if href == '#':
        path = OTHER_PAGES.get(text)
        return page(path, '#') if path else '#'
    return href


def localise(chunk, prefix):
    def fix_a(m):
        attrs, inner = m.group(1), m.group(2)
        href = re.search(r'href="([^"]*)"', attrs).group(1)
        new = target_for(href, strip_tags(inner), prefix)
        return '<a' + attrs.replace(f'href="{href}"', f'href="{new}"', 1) + '>' + inner + '</a>'
    out = re.sub(r'<a(\s[^>]*)>(.*?)</a>', fix_a, chunk, flags=re.S)
    out = out.replace('src="assets/', f'src="{prefix}assets/')
    return out


# ---------------------------------------------------------------- building blocks
def head(title, description, prefix, jsonld):
    ld = ''.join(f'<script type="application/ld+json">\n{json.dumps(d, indent=2, ensure_ascii=False)}\n</script>\n' for d in jsonld)
    extra_css = '''
summary{list-style:none}summary::-webkit-details-marker{display:none}
details[open] .faq-plus{transform:rotate(45deg)}
.faq-plus{transition:transform .15s ease}
.side-link:hover{color:#08708A!important}
.callout a{color:inherit;font-weight:600}
'''
    return f'''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="theme-color" content="#0F1B2D">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:image" content="{prefix}assets/logo.png">
<link rel="icon" type="image/png" href="{prefix}assets/favicon.png">
<link rel="apple-touch-icon" href="{prefix}assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600;700&amp;family=Inter:wght@400;500;600&amp;display=swap">
{ld}<style>{HOME_STYLE}{extra_css}</style>
</head>
<body>
'''


def h2(text):
    return (f'<h2 style="margin: 0; {H}; font-weight: 600; font-size: clamp(26px, 2.6vw, 32px); line-height: 1.2; '
            f'letter-spacing: -0.02em; color: {NAVY}">{text}</h2>')


def para(text):
    return f'<p style="margin: 0; font-size: 16.5px; line-height: 1.7; color: {MUTED}">{text}</p>'


def with_links(text, prefix):
    return re.sub(r'\{link:([a-z0-9-]+):([^}]+)\}',
                  lambda m: f'<a href="{prefix}services/{m.group(1)}/" style="color: {TEAL}; font-weight: 600">{m.group(2)}</a>', text)


def checklist(items, tone='cool', cols=1):
    color, bg = (TEAL, '#E6F4F7') if tone == 'cool' else ('#C85F12', '#FDF0E6')
    lis = ''.join(
        f'''            <li style="display: flex; align-items: flex-start; gap: 12px; font-size: 16px; line-height: 1.55; color: #344054"><span style="flex-shrink: 0; width: 24px; height: 24px; border-radius: 50%; background: {bg}; display: flex; align-items: center; justify-content: center; margin-top: 1px">{icon(P_CHECK, color, 14, 2.8)}</span><span>{t}</span></li>\n'''
        for t in items)
    layout = ('display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 14px 28px' if cols == 2
              else 'display: flex; flex-direction: column; gap: 14px')
    return f'<ul style="margin: 0; padding: 0; list-style: none; {layout}">\n{lis}          </ul>'


def cards(items):
    body = ''.join(
        f'''            <div style="background: #FFFFFF; border: 1px solid {BORDER}; border-radius: 12px; padding: 24px; display: flex; flex-direction: column; gap: 10px">
              <h3 style="margin: 0; {H}; font-weight: 600; font-size: 19px; color: {NAVY}">{t}</h3>
              <span style="font-size: 13px; font-weight: 600; letter-spacing: 0.04em; text-transform: uppercase; color: {TEAL}">{tag}</span>
              <p style="margin: 0; font-size: 15px; line-height: 1.6; color: {MUTED}">{d}</p>
            </div>\n''' for t, tag, d in items)
    return f'<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; padding-top: 4px">\n{body}          </div>'


def steps(items):
    body = ''.join(
        f'''            <div style="background: #FFFFFF; border: 1px solid {BORDER}; border-radius: 12px; padding: 24px; display: flex; flex-direction: column; gap: 10px">
              <span style="width: 36px; height: 36px; border-radius: 50%; background: {NAVY}; color: #FFFFFF; {H}; font-weight: 600; font-size: 16px; display: flex; align-items: center; justify-content: center">{i}</span>
              <h3 style="margin: 0; {H}; font-weight: 600; font-size: 18px; color: {NAVY}">{t}</h3>
              <p style="margin: 0; font-size: 15px; line-height: 1.6; color: {MUTED}">{d}</p>
            </div>\n''' for i, (t, d) in enumerate(items, 1))
    return f'<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px">\n{body}          </div>'


def callout(text, tone):
    if tone == 'warning':
        bg, border, color, ic, ic_color = '#FFF7ED', '#F5C08A', '#7A3A06', P_ALERT, '#C85F12'
    else:
        bg, border, color, ic, ic_color = '#EEF6F8', '#BFE0E8', '#0B4A5C', P_INFO, TEAL
    return (f'''        <div class="callout" role="note" style="display: flex; gap: 14px; align-items: flex-start; background: {bg}; border: 1px solid {border}; border-radius: 12px; padding: 18px 20px; color: {color}; font-size: 16px; line-height: 1.6">
          {icon(ic, ic_color, 22, 2, ' style="flex-shrink: 0; margin-top: 1px"')}
          <p style="margin: 0">{text}</p>
        </div>
''')


def faq_block(faqs, heading):
    items = ''.join(
        f'''            <details style="border-top: 1px solid {BORDER}; padding: 4px 0"{' open' if i == 0 else ''}>
              <summary style="cursor: pointer; display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 18px 0; {H}; font-weight: 600; font-size: 18px; color: {NAVY}">{q}<span class="faq-plus" style="flex-shrink: 0; width: 28px; height: 28px; border-radius: 50%; border: 1px solid {BORDER}; display: flex; align-items: center; justify-content: center">{icon(P_PLUS, NAVY, 14, 2.4)}</span></summary>
              <p style="margin: 0 0 18px; font-size: 16px; line-height: 1.7; color: {MUTED}; max-width: 680px">{a}</p>
            </details>\n''' for i, (q, a) in enumerate(faqs))
    return section(h2(heading) + f'\n          <div style="border-bottom: 1px solid {BORDER}">\n{items}          </div>', 8)


def section(inner, gap=20):
    return f'''        <section style="display: flex; flex-direction: column; gap: {gap}px">
          {inner}
        </section>
'''


def render_section(sec, prefix):
    t = sec['type']
    if t == 'callout':
        return callout(with_links(sec['text'], prefix), sec.get('tone', 'info'))
    parts = [h2(sec['h2'])] if sec.get('h2') else []
    if sec.get('intro'):
        parts.append(para(with_links(sec['intro'], prefix)))
    if t == 'text':
        parts += [para(with_links(x, prefix)) for x in sec['paras']]
    elif t == 'check':
        parts.append(checklist([with_links(x, prefix) for x in sec['items']], sec.get('tone', 'cool'), sec.get('cols', 1)))
    elif t == 'cards':
        parts.append(cards(sec['cards']))
    elif t == 'steps':
        parts.append(steps(sec['steps']))
    if sec.get('after'):
        parts.append(para(with_links(sec['after'], prefix)))
    return section('\n          '.join(parts))


def fact(path, label, value):
    return f'''            <div style="display: flex; align-items: flex-start; gap: 14px; padding: 14px 0; border-top: 1px solid #22344D">
              {icon(path, '#1FB5D8', 20, 2, ' style="flex-shrink: 0; margin-top: 2px"')}
              <span style="display: flex; flex-direction: column; gap: 2px"><span style="font-size: 13px; color: #8E9BAD">{label}</span><span style="font-size: 15px; color: #FFFFFF; font-weight: 500">{value}</span></span>
            </div>
'''


FACT_CARD = f'''        <div style="flex: 1 1 340px; min-width: 0; max-width: 420px; background: {NAVY}; color: #FFFFFF; border-radius: 16px; overflow: hidden">
          <div aria-hidden="true" style="display: flex; height: 4px"><span style="flex: 1; background: {ORANGE}"></span><span style="flex: 1; background: #1FB5D8"></span></div>
          <div style="padding: 26px 28px 10px">
            <span style="font-size: 13px; font-weight: 600; letter-spacing: 0.1em; text-transform: uppercase; color: #8E9BAD">Why Flowrate</span>
          </div>
          <div style="padding: 0 28px 20px">
{fact('<path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z"></path><path d="M9 12l2 2 4-4"></path>', 'Registered &amp; insured', 'Gas Safe registered · £1m insured')}{fact('<path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"></path>', 'Customer rating', '5.0 on Google from 10 reviews')}{fact('<circle cx="12" cy="12" r="9"></circle><path d="M12 7v5l3 2"></path>', 'Opening hours', 'Monday – Friday, 9am – 5pm')}{fact('<path d="M12 22s7-6.1 7-12a7 7 0 0 0-14 0c0 5.9 7 12 7 12z"></path><circle cx="12" cy="10" r="2.5"></circle>', 'Areas covered', 'Telford &amp; 20 miles around')}          </div>
        </div>
'''


def breadcrumb(crumbs):
    """crumbs: list of (label, href or None for current)."""
    parts = []
    for i, (label, href) in enumerate(crumbs):
        if i:
            parts.append('          <li aria-hidden="true">/</li>')
        if href is None:
            parts.append(f'          <li aria-current="page" style="color: {NAVY}; font-weight: 500">{label}</li>')
        else:
            parts.append(f'          <li><a href="{href}" style="color: #5B6472; text-decoration: none">{label}</a></li>')
    joined = '\n'.join(parts)
    return f'''      <nav aria-label="Breadcrumb" style="font-size: 14px; color: #5B6472">
        <ol style="margin: 0; padding: 0; list-style: none; display: flex; flex-wrap: wrap; gap: 8px">
{joined}
        </ol>
      </nav>
'''


def page_hero(crumbs, eyebrow, h1, lead, whatsapp_label, aside=FACT_CARD):
    return f'''  <!-- Page hero -->
  <section style="background: #FFFFFF; border-bottom: 1px solid {BORDER}; padding: clamp(28px, 4vw, 40px) clamp(20px, 4vw, 64px) clamp(48px, 6vw, 72px)">
    <div style="max-width: 1240px; margin: 0 auto; display: flex; flex-direction: column; gap: clamp(28px, 4vw, 44px)">
{breadcrumb(crumbs)}      <div style="display: flex; flex-wrap: wrap; align-items: center; gap: clamp(36px, 5vw, 72px)">
        <div style="flex: 999 1 520px; min-width: 0; display: flex; flex-direction: column; gap: 22px">
          <span style="font-size: 13px; font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; color: {TEAL}">{eyebrow}</span>
          <h1 style="margin: 0; {H}; font-weight: 600; font-size: clamp(36px, 4.4vw, 56px); line-height: 1.08; letter-spacing: -0.025em; color: {NAVY}">{h1}</h1>
          <p style="margin: 0; font-size: 18px; line-height: 1.65; color: {MUTED}; max-width: 600px">{lead}</p>
          <div style="display: flex; flex-wrap: wrap; gap: 12px; padding-top: 4px">
            <a href="{PHONE_TEL}" style="display: inline-flex; align-items: center; gap: 10px; background: {ORANGE}; color: #FFFFFF; text-decoration: none; font-weight: 600; font-size: 16px; padding: 16px 24px; border-radius: 8px">{icon(P_PHONE, '#FFFFFF')}Call {PHONE_DISPLAY}</a>
            <a href="{WA}" target="_blank" rel="noopener" style="display: inline-flex; align-items: center; gap: 10px; background: #FFFFFF; border: 1px solid #D0D5DD; color: #101828; text-decoration: none; font-weight: 600; font-size: 16px; padding: 15px 24px; border-radius: 8px">{icon(P_WA, TEAL)}{whatsapp_label}</a>
          </div>
          <a href="{GOOGLE}" target="_blank" rel="noopener" style="align-self: flex-start; display: inline-flex; align-items: center; gap: 10px; text-decoration: none; color: #344054; font-size: 15px">
            <span role="img" aria-label="Rated 5 out of 5" style="display: inline-flex; gap: 2px">{STAR * 5}</span>
            <span><strong style="color: #101828">5.0</strong> on Google · 10 reviews</span>
          </a>
        </div>
{aside}      </div>
    </div>
  </section>
'''


def side_card(title, rows):
    body = ''.join(
        f'''            <li style="border-top: 1px solid #EFEDE8"><a href="{href}" class="side-link" style="display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 13px 0; text-decoration: none; font-size: 15px; font-weight: 500; color: #344054">{label}{icon(P_CHEV, color, 16, 2.2)}</a></li>\n'''
        for label, href, color in rows)
    return f'''        <div style="background: #FFFFFF; border: 1px solid {BORDER}; border-radius: 14px; padding: 24px 24px 10px">
          <h2 style="margin: 0 0 12px; font-size: 13px; font-weight: 600; letter-spacing: 0.1em; text-transform: uppercase; color: #5B6472">{title}</h2>
          <ul style="margin: 0; padding: 0; list-style: none">
{body}          </ul>
        </div>
'''


def service_sidebar(prefix, current=None):
    heat = [(s['name'], f'{prefix}services/{s["slug"]}/', '#C85F12') for s in SERVICES if s['group'] == HEATING and s['slug'] != current]
    plumb = [(s['name'], f'{prefix}services/{s["slug"]}/', TEAL) for s in SERVICES if s['group'] == PLUMBING and s['slug'] != current]
    areas = [(a, target_for('#areas', a, prefix), NAVY) for a in AREAS]
    return side_card('Heating &amp; gas', heat) + side_card('Plumbing', plumb) + side_card('Areas covered', areas)


def wrap_page(head_html, prefix, hero, main):
    return (head_html
            + '<div style="font-family: Inter, system-ui, sans-serif; color: #101828; background: #F8F7F4; width: 100%">\n\n  '
            + localise(TOP, prefix) + hero + '\n' + main + '  '
            + localise(REVIEWS, prefix) + localise(CTA, prefix) + localise(FOOTER, prefix)
            + '\n\n</div>\n</body>\n</html>\n')


def provider():
    return {'@type': ['Plumber', 'HVACBusiness'], 'name': 'Flowrate Plumbing & Heating Solutions', 'telephone': '+447982303749',
            'address': {'@type': 'PostalAddress', 'addressLocality': 'Telford', 'addressRegion': 'Shropshire', 'addressCountry': 'GB'}}


def faq_ld(faqs):
    return {'@context': 'https://schema.org', '@type': 'FAQPage',
            'mainEntity': [{'@type': 'Question', 'name': strip_tags(q).replace('&#39;', "'"),
                            'acceptedAnswer': {'@type': 'Answer', 'text': strip_tags(a).replace('&#39;', "'")}} for q, a in faqs]}


def write(path, content):
    full = os.path.join(REPO, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w').write(content)
    WRITTEN.append(path)


WRITTEN = []


# ---------------------------------------------------------------- pages
def build_service(s):
    prefix = '../../'
    group_label = 'Heating &amp; gas' if s['group'] == HEATING else 'Plumbing'
    hero = page_hero([('Home', prefix), ('Services', prefix + 'services/'), (s['name'], None)],
                     f'{group_label} · Telford &amp; Shropshire', s['h1'], s['lead'], s['whatsapp'])
    article = ''.join(render_section(sec, prefix) for sec in s['sections'])
    article += faq_block(s['faqs'], 'Common questions')
    main = f'''  <!-- Main content + sidebar -->
  <section style="padding: clamp(56px, 7vw, 96px) clamp(20px, 4vw, 64px)">
    <div style="max-width: 1240px; margin: 0 auto; display: flex; flex-wrap: wrap; align-items: flex-start; gap: 56px">
      <article style="flex: 999 1 620px; min-width: 0; display: flex; flex-direction: column; gap: 64px">
{article}      </article>
      <aside aria-label="More services" style="flex: 1 1 300px; min-width: 0; max-width: 380px; display: flex; flex-direction: column; gap: 20px">
{service_sidebar(prefix, s['slug'])}      </aside>
    </div>
  </section>

'''
    ld = [{'@context': 'https://schema.org', '@type': 'Service', 'serviceType': strip_tags(s['name']),
           'name': strip_tags(s['h1']), 'description': strip_tags(s['lead']).replace('&#39;', "'"),
           'provider': provider(), 'areaServed': AREAS},
          faq_ld(s['faqs'])]
    write(f'services/{s["slug"]}/index.html', wrap_page(head(s['title'], s['description'], prefix, ld), prefix, hero, main))


def build_services_hub():
    prefix = '../'
    def panel(title, color, bg, ic, group):
        rows = ''
        for s in SERVICES:
            if s['group'] != group:
                continue
            short = strip_tags(s['lead']).split('. ')[0].rstrip('.') + '.'
            rows += f'''            <li style="border-top: 1px solid #EFEDE8">
              <a href="{prefix}services/{s['slug']}/" class="svc-link" style="display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 18px 0; text-decoration: none">
                <span style="display: flex; flex-direction: column; gap: 4px">
                  <span class="svc-title" style="{H}; font-weight: 600; font-size: 17px; color: {NAVY}">{s['name']}</span>
                  <span style="font-size: 15px; line-height: 1.55; color: {MUTED}">{short.replace("'", '&#39;')}</span>
                </span>
                <span class="svc-chev" style="width: 32px; height: 32px; flex-shrink: 0; border-radius: 50%; border: 1px solid #E4E2DC; display: flex; align-items: center; justify-content: center">{icon(P_CHEV, color, 16, 2.2)}</span>
              </a>
            </li>
'''
        return f'''        <div style="flex: 1 1 440px; min-width: 0; background: #FFFFFF; border: 1px solid {BORDER}; border-top: 3px solid {color}; border-radius: 14px; padding: 32px 32px 12px; display: flex; flex-direction: column; gap: 16px">
          <div style="display: flex; align-items: center; gap: 14px">
            <span style="width: 48px; height: 48px; border-radius: 12px; background: {bg}; display: flex; align-items: center; justify-content: center">{icon(ic, color, 24, 2)}</span>
            <h2 style="margin: 0; {H}; font-weight: 600; font-size: 22px; color: {NAVY}">{title}</h2>
          </div>
          <ul style="margin: 0; padding: 0; list-style: none">
{rows}          </ul>
        </div>
'''
    hero = page_hero([('Home', prefix), ('Services', None)], 'Services · Telford &amp; Shropshire',
                     'Gas, heating &amp; plumbing services in Telford',
                     'Everything from annual boiler services and landlord certificates to new boilers, leak repairs and bathroom plumbing, for homes across Telford and Shropshire.',
                     'WhatsApp us')
    main = f'''  <!-- Services -->
  <section style="padding: clamp(56px, 7vw, 96px) clamp(20px, 4vw, 64px)">
    <div style="max-width: 1240px; margin: 0 auto; display: flex; flex-direction: column; gap: 56px">
      <div style="display: flex; flex-wrap: wrap; gap: 20px; align-items: stretch">
{panel('Heating &amp; gas', '#C85F12', '#FDF0E6', P_FLAME, HEATING)}{panel('Plumbing', TEAL, '#E6F4F7', P_DROP, PLUMBING)}      </div>
{callout('Not sure which service you need? Send a photo of the problem on <a href="' + WA + '" target="_blank" rel="noopener">WhatsApp</a> or call <a href="' + PHONE_TEL + '">' + PHONE_DISPLAY + '</a> and we&#39;ll point you in the right direction.', 'info')}{section(h2('How it works') + chr(10) + '          ' + steps([('Get in touch', 'Call or WhatsApp us with a short description and a photo if you can.'), ('Clear price', 'We look at the job and agree a price with you before any work starts.'), ('Job done properly', 'Tidy, tested work, with everything explained before we leave.')]))}    </div>
  </section>

'''
    ld = [{'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Flowrate services',
           'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': strip_tags(s['name'])} for i, s in enumerate(SERVICES, 1)]}]
    write('services/index.html', wrap_page(head('Gas, Heating &amp; Plumbing Services in Telford | Flowrate',
                                                'Boiler installation, servicing and repairs, central heating, landlord gas safety certificates and plumbing in Telford and Shropshire. Gas Safe registered. Call 07982 303749.',
                                                prefix, ld), prefix, hero, main))


# ---------------------------------------------------------------- checks
class Checker(html.parser.HTMLParser):
    VOID = {'meta', 'link', 'img', 'input', 'br', 'path', 'rect', 'circle', 'line', 'polyline'}

    def __init__(self):
        super().__init__()
        self.stack, self.errors, self.links, self.srcs = [], 0, [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'a' and 'href' in a:
            self.links.append(a['href'])
        if tag in ('img', 'link') and (a.get('src') or a.get('href')):
            self.srcs.append(a.get('src') or a.get('href'))
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.errors += 1


def check_all():
    problems = []
    for path in WRITTEN:
        doc = open(os.path.join(REPO, path)).read()
        c = Checker()
        c.feed(doc)
        if c.stack or c.errors:
            problems.append(f'{path}: unbalanced tags {c.stack} errors={c.errors}')
        for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', doc, re.S):
            json.loads(blk)
        base = os.path.dirname(os.path.join(REPO, path))
        for href in c.links + c.srcs:
            if re.match(r'^(https?:|tel:|mailto:|#)', href) or href == '':
                continue
            target = os.path.normpath(os.path.join(base, href.split('#')[0]))
            if os.path.isdir(target):
                target = os.path.join(target, 'index.html')
            if not os.path.exists(target):
                problems.append(f'{path}: broken link {href}')
    return problems


if __name__ == '__main__':
    for s in SERVICES:
        build_service(s)
    build_services_hub()
    probs = check_all()
    print('pages written:', len(WRITTEN))
    for w in WRITTEN:
        print('  ', w)
    print('problems:', len(probs))
    for p in probs:
        print('  ', p)
