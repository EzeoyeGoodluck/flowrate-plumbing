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
from content_areas import AREA_PAGES, ALSO_COVERED  # noqa: E402
from content_faqs import FAQ_GROUPS  # noqa: E402
from content_photos import (PHOTOS, HOME_HERO, PAIRS, MEET_ENGINEER, HOME_GALLERY, SERVICE_PHOTOS,  # noqa: E402
                            SERVICE_PAIRS, ABOUT_PHOTOS, GALLERY)
PHOTO_SIZES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'photo_sizes.json')))

REPO = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/flowrate-plumbing'
HOME = open(os.path.join(REPO, 'index.html')).read()

PHONE_DISPLAY, PHONE_TEL, WA = '07982 303749', 'tel:+447982303749', 'https://wa.me/447982303749'
GOOGLE = 'https://maps.google.com/?cid=4164767496502440447'
AREAS = ['Telford', 'Wellington', 'Shifnal', 'Bridgnorth', 'Much Wenlock', 'Shrewsbury']

# Pages that exist (path relative to site root, '' = home). Links to anything else fall back.
BUILT = ({'', 'services/', 'areas/', 'about/', 'reviews/', 'faqs/', 'contact/', 'our-work/'}
         | {f'services/{s["slug"]}/' for s in SERVICES} | {f'areas/{a["slug"]}/' for a in AREA_PAGES})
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


def init_chunks():
    global TOP, REVIEWS, CTA, FOOTER, HOME_STYLE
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
    if href.startswith('services/') or (not href.startswith('#') and href in BUILT):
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
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600;700&amp;family=Inter:wght@400;500;600&amp;family=Orbitron:wght@500;800&amp;display=swap">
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
    text = re.sub(r'\{link:([a-z0-9-]+):([^}]+)\}',
                  lambda m: f'<a href="{prefix}services/{m.group(1)}/" style="color: {TEAL}; font-weight: 600">{m.group(2)}</a>', text)
    return re.sub(r'\{page:([a-z0-9/-]*):([^}]+)\}',
                  lambda m: f'<a href="{prefix}{m.group(1)}" style="color: {TEAL}; font-weight: 600">{m.group(2)}</a>', text)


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


def faq_block(faqs, heading, open_first=True):
    items = ''.join(
        f'''            <details style="border-top: 1px solid {BORDER}; padding: 4px 0"{' open' if (i == 0 and open_first) else ''}>
              <summary style="cursor: pointer; display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 18px 0; {H}; font-weight: 600; font-size: 18px; color: {NAVY}">{q}<span class="faq-plus" style="flex-shrink: 0; width: 28px; height: 28px; border-radius: 50%; border: 1px solid {BORDER}; display: flex; align-items: center; justify-content: center">{icon(P_PLUS, NAVY, 14, 2.4)}</span></summary>
              <p style="margin: 0 0 18px; font-size: 16px; line-height: 1.7; color: {MUTED}; max-width: 680px">{a}</p>
            </details>\n''' for i, (q, a) in enumerate(faqs))
    return section(h2(heading) + f'\n          <div style="border-bottom: 1px solid {BORDER}">\n{items}          </div>', 8)


def section(inner, gap=20):
    return f'''        <section style="display: flex; flex-direction: column; gap: {gap}px">
          {inner}
        </section>
'''


def video_frame(src, poster, label, max_w=320):
    return (f'<div style="width: 100%; max-width: {max_w}px; border-radius: 20px; overflow: hidden; background: {NAVY}; '
            f'box-shadow: 0 20px 48px rgba(15,27,45,0.18)">'
            f'<video src="{src}" poster="{poster}" autoplay muted loop playsinline controls preload="metadata" aria-label="{label}" '
            f'style="display: block; width: 100%; height: auto; aspect-ratio: 9 / 16; object-fit: cover"></video></div>')




def video_photo(n, src, poster, label, prefix, ratio='4 / 5'):
    return (f'<button type="button" data-video-open="vm-{n}" aria-label="Play the video: {label}" '
             f'style="position: relative; display: block; width: 100%; padding: 0; border: 0; cursor: pointer; border-radius: 16px; overflow: hidden; background: {NAVY}">'
             + photo_img(n, prefix, f'display: block; width: 100%; height: auto; aspect-ratio: {ratio}; object-fit: cover')
             + f'<span style="position: absolute; left: 14px; bottom: 14px; display: inline-flex; align-items: center; gap: 10px; background: rgba(15,27,45,0.88); color: #FFFFFF; font: 600 14px Inter, sans-serif; padding: 9px 14px 9px 10px; border-radius: 999px">'
             f'<span style="width: 26px; height: 26px; border-radius: 50%; background: {ORANGE}; display: inline-flex; align-items: center; justify-content: center">'
             f'<svg aria-hidden="true" width="12" height="12" viewBox="0 0 24 24" fill="#FFFFFF"><path d="M7 4v16l13-8z"></path></svg></span>Watch the video</span></button>'
             f'<div id="vm-{n}" class="video-modal" role="dialog" aria-modal="true" aria-label="{label}" '
             f'style="display: none; position: fixed; inset: 0; z-index: 1000; background: rgba(15,27,45,0.88); align-items: center; justify-content: center; padding: 20px">'
             f'<div style="position: relative; width: min(360px, 100%)">'
             f'<button type="button" data-video-close aria-label="Close video" style="position: absolute; top: -48px; right: 0; width: 40px; height: 40px; border-radius: 50%; border: 0; background: #FFFFFF; color: {NAVY}; font: 600 22px Inter, sans-serif; cursor: pointer">&#215;</button>'
             f'<video src="{src}" poster="{poster}" controls playsinline preload="none" '
             f'style="display: block; width: 100%; max-height: 80vh; aspect-ratio: 9 / 16; border-radius: 16px; background: #000"></video></div></div>')


def photo_src(n, prefix):
    return f'{prefix}assets/work/photos/{PHOTOS[n][0]}.jpg'


def photo_img(n, prefix, style='', eager=False):
    w, h = PHOTO_SIZES[PHOTOS[n][0]]
    return (f'<img src="{photo_src(n, prefix)}" alt="{PHOTOS[n][1]}" width="{w}" height="{h}"'
            f'{"" if eager else " loading=\"lazy\""} style="{style}">')


def photo_grid(nums, prefix, min_w=210, captions=True, ratio='3 / 4', cls='pgrid4'):
    items = ''
    for n in nums:
        cap = (f'<figcaption style="font-size: 14px; line-height: 1.45; color: {MUTED}; padding: 10px 2px 0">{PHOTOS[n][1]}</figcaption>'
               if captions else '')
        items += (f'            <figure style="margin: 0"><a href="{photo_src(n, prefix)}" target="_blank" rel="noopener" '
                  f'style="display: block; border-radius: 12px; overflow: hidden; background: #E7E5E0">'
                  + photo_img(n, prefix, f'display: block; width: 100%; height: auto; aspect-ratio: {ratio}; object-fit: cover')
                  + f'</a>{cap}</figure>\n')
    return (f'<div class="{cls}" style="display: grid; grid-template-columns: repeat(auto-fill, minmax({min_w}px, 1fr)); gap: 18px">\n'
            f'{items}          </div>')


def pair_slider(before, after, prefix, max_w=560):
    return before_after(photo_src(before, prefix), photo_src(after, prefix),
                        'Before: ' + PHOTOS[before][1][0].lower() + PHOTOS[before][1][1:],
                        'After: ' + PHOTOS[after][1][0].lower() + PHOTOS[after][1][1:], max_w)


P_SWAP = '<path d="M8 7l-4 5 4 5M16 7l4 5-4 5"></path>'


def before_after(before, after, alt_before, alt_after, max_w=560):
    img = 'position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover'
    pill = 'position: absolute; top: 14px; padding: 6px 12px; border-radius: 999px; font-size: 13px; font-weight: 600; color: #FFFFFF; pointer-events: none'
    return (f'<div class="ba-slider" style="--pos: 50%; position: relative; width: 100%; max-width: {max_w}px; aspect-ratio: 1 / 1; '
            f'border-radius: 16px; overflow: hidden; background: {NAVY}; box-shadow: 0 20px 48px rgba(15,27,45,0.14)">'
            f'<img src="{after}" alt="{alt_after}" loading="lazy" style="{img}">'
            f'<img src="{before}" alt="{alt_before}" loading="lazy" style="{img}; clip-path: inset(0 calc(100% - var(--pos)) 0 0)">'
            f'<span aria-hidden="true" style="position: absolute; top: 0; bottom: 0; left: var(--pos); width: 3px; margin-left: -1.5px; background: #FFFFFF; pointer-events: none"></span>'
            f'<span aria-hidden="true" style="position: absolute; top: 50%; left: var(--pos); width: 44px; height: 44px; margin: -22px 0 0 -22px; border-radius: 50%; '
            f'background: #FFFFFF; box-shadow: 0 4px 14px rgba(15,27,45,0.3); display: flex; align-items: center; justify-content: center; pointer-events: none">{icon(P_SWAP, NAVY, 20, 2.4)}</span>'
            f'<span aria-hidden="true" style="{pill}; left: 14px; background: rgba(15,27,45,0.85)">Before</span>'
            f'<span aria-hidden="true" style="{pill}; right: 14px; background: {ORANGE}">After</span>'
            f'<input type="range" min="0" max="100" value="50" aria-label="Drag to compare before and after" '
            f'style="position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: ew-resize; touch-action: pan-y">'
            f'</div>')


def render_section(sec, prefix):
    t = sec['type']
    if t == 'beforeafter':
        slider = before_after(prefix + sec['before'], prefix + sec['after'], sec['alt_before'], sec['alt_after'], 520)
        return section(h2(sec['h2']) + '\n          ' + slider + '\n          ' + para(with_links(sec['text'], prefix)))
    if t == 'video':
        if sec.get('photo'):
            frame = video_photo(sec['photo'], prefix + sec['src'], prefix + sec['poster'], sec['label'], prefix)
        else:
            frame = video_frame(prefix + sec['src'], prefix + sec['poster'], sec['label'], 280)
        seen = checklist(sec['seen']) if sec.get('seen') else ''
        btn = 'display: inline-flex; align-items: center; gap: 8px; text-decoration: none; font-weight: 600; font-size: 15px; padding: 12px 18px; border-radius: 8px'
        return section(h2(sec['h2']) + f"""
          <div style="display: flex; flex-wrap: wrap; align-items: flex-start; gap: clamp(24px, 3vw, 40px); background: #FFFFFF; border: 1px solid {BORDER}; border-radius: 20px; padding: clamp(18px, 2.4vw, 28px)">
            <div style="flex: 0 1 300px; margin: 0 auto; width: 100%; max-width: 300px">{frame}</div>
            <div style="flex: 1 1 280px; min-width: 0; display: flex; flex-direction: column; gap: 18px; padding-top: 6px">
              <span style="font-size: 13px; font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; color: {TEAL}">{sec.get('eyebrow', 'Recent job')}</span>
              {para(with_links(sec['text'], prefix))}
              {seen}
              <div style="display: flex; flex-wrap: wrap; gap: 10px; padding-top: 6px">
                <a href="{PHONE_TEL}" style="{btn}; background: {ORANGE}; color: #FFFFFF">{icon(P_PHONE, '#FFFFFF', 16)}Call {PHONE_DISPLAY}</a>
                <a href="{WA}" target="_blank" rel="noopener" style="{btn}; background: #FFFFFF; border: 1px solid #D0D5DD; color: #101828">{icon(P_WA, TEAL, 16)}WhatsApp a photo of your boiler</a>
              </div>
            </div>
          </div>""")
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


def add_slider_script(content, path):
    tag = f'<script src="{"../" * path.count("/")}assets/before-after.js" defer></script>'
    if 'class="ba-slider"' in content and 'before-after.js' not in content:
        content = content.replace('</body>', tag + '\n</body>', 1)
    vtag = f'<script src="{"../" * path.count("/")}assets/video-modal.js" defer></script>'
    if 'data-video-open=' in content and 'video-modal.js' not in content:
        content = content.replace('</body>', vtag + '\n</body>', 1)
    return content


def write(path, content):
    content = add_slider_script(content, path)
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
    for b, a, text in SERVICE_PAIRS.get(s['slug'], []):
        article += section(h2('Before and after') + '\n          ' + pair_slider(b, a, prefix, 520) + '\n          ' + para(text + ' Drag the slider to compare.'))
    if s['slug'] in SERVICE_PHOTOS:
        article += section(h2('Recent work') + '\n          ' + photo_grid(SERVICE_PHOTOS[s['slug']], prefix, 150)
                           + '\n          ' + para(f'See more on our <a href="{prefix}our-work/" style="color: {TEAL}; font-weight: 600">Our work</a> page.'))
    article += faq_block(s['faqs'], 'Common questions')
    main = f'''  <!-- Main content + sidebar -->
  <section style="padding: clamp(56px, 7vw, 96px) clamp(20px, 4vw, 64px)">
    <div style="max-width: 1240px; margin: 0 auto; display: flex; flex-wrap: wrap; align-items: flex-start; gap: 56px">
      <article style="flex: 999 1 620px; min-width: 0; display: flex; flex-direction: column; gap: 64px">
{article}      </article>
      <aside aria-label="More services" style="flex: 1 1 300px; min-width: 0; max-width: 380px; align-self: stretch; display: flex; flex-direction: column; gap: 20px">
{service_sidebar(prefix, s['slug'])}{sticky_contact()}      </aside>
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



# ---------------------------------------------------------------- more pages
AREA_DISTANCE = {'telford': 'Our home base', 'wellington': 'Part of Telford &amp; Wrekin', 'shifnal': 'About 5 miles east',
                 'bridgnorth': 'About 12 miles south', 'much-wenlock': 'About 8 miles south', 'shrewsbury': 'About 14 miles west'}


def main_with_sidebar(article, aside, label='More from Flowrate'):
    return f"""  <!-- Main content + sidebar -->
  <section style="padding: clamp(56px, 7vw, 96px) clamp(20px, 4vw, 64px)">
    <div style="max-width: 1240px; margin: 0 auto; display: flex; flex-wrap: wrap; align-items: flex-start; gap: 56px">
      <article style="flex: 999 1 620px; min-width: 0; display: flex; flex-direction: column; gap: 64px">
{article}      </article>
      <aside aria-label="{label}" style="flex: 1 1 300px; min-width: 0; max-width: 380px; align-self: stretch; display: flex; flex-direction: column; gap: 20px">
{aside}{sticky_contact()}      </aside>
    </div>
  </section>

"""


def sticky_contact():
    # stays in view while scrolling, so the right-hand column never sits empty
    return '        <div style="position: sticky; top: 24px">\n' + contact_mini_card() + '        </div>\n'


def contact_mini_card():
    return f"""        <div style="background: {NAVY}; color: #FFFFFF; border-radius: 14px; padding: 26px; display: flex; flex-direction: column; gap: 12px">
          <h2 style="margin: 0; {H}; font-weight: 600; font-size: 20px">Need a hand?</h2>
          <p style="margin: 0; font-size: 15px; line-height: 1.6; color: #AEB9C7">Call or send a photo on WhatsApp for clear advice and a price.</p>
          <a href="{PHONE_TEL}" style="display: inline-flex; align-items: center; justify-content: center; gap: 8px; background: {ORANGE}; color: #FFFFFF; text-decoration: none; font-weight: 600; font-size: 15px; padding: 13px 16px; border-radius: 8px">{icon(P_PHONE, '#FFFFFF', 16)}{PHONE_DISPLAY}</a>
          <a href="{WA}" target="_blank" rel="noopener" style="display: inline-flex; align-items: center; justify-content: center; gap: 8px; border: 1px solid #34465E; color: #FFFFFF; text-decoration: none; font-weight: 600; font-size: 15px; padding: 12px 16px; border-radius: 8px">{icon(P_WA, '#1FB5D8', 16)}WhatsApp</a>
        </div>
"""


def link_rows(rows, cols=2):
    """rows: (label, href, sub-label or '')"""
    items = ''.join(
        f"""            <li style="border-top: 1px solid #EFEDE8"><a href="{href}" class="svc-link" style="display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 14px 0; text-decoration: none"><span style="display: flex; flex-direction: column; gap: 2px"><span class="svc-title" style="{H}; font-weight: 600; font-size: 16.5px; color: {NAVY}">{label}</span>{f'<span style="font-size: 14px; color: {MUTED}">{sub}</span>' if sub else ''}</span>{icon(P_CHEV, TEAL, 16, 2.2)}</a></li>
""" for label, href, sub in rows)
    layout = 'display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); column-gap: 32px' if cols == 2 else ''
    return f'<ul style="margin: 0; padding: 0; list-style: none; {layout}">\n{items}          </ul>'


def chips(rows):
    items = ''.join(
        (f'<li><a href="{href}" style="display: block; background: #FFFFFF; border: 1px solid {BORDER}; border-radius: 8px; padding: 9px 14px; font-size: 15px; color: #344054; text-decoration: none">{label}</a></li>'
         if href else f'<li style="background: #FFFFFF; border: 1px solid {BORDER}; border-radius: 8px; padding: 9px 14px; font-size: 15px; color: #344054">{label}</li>')
        for label, href in rows)
    return f'<ul style="margin: 0; padding: 0; list-style: none; display: flex; flex-wrap: wrap; gap: 10px">{items}</ul>'


def build_area(a):
    prefix = '../../'
    hero = page_hero([('Home', prefix), ('Areas', prefix + 'areas/'), (a['name'], None)],
                     f'Areas covered · {a["name"]}', a['h1'], a['lead'], 'WhatsApp us')
    services = [(s['name'], f'{prefix}services/{s["slug"]}/', '') for s in SERVICES]
    others = [(o['name'], f'{prefix}areas/{o["slug"]}/') for o in AREA_PAGES if o['slug'] != a['slug']]
    article = (section('\n          '.join([h2(f'Plumbing and heating in {a["name"]}')] + [para(x) for x in a['paras']]))
               + section(h2(f'Services in {a["name"]}') + '\n          ' + link_rows(services))
               + section(h2('Nearby areas we cover') + '\n          ' + chips(others + [('All areas', f'{prefix}areas/')]))
               + faq_block(a['faqs'], 'Common questions'))
    aside = side_card('Areas covered', [(o['name'], f'{prefix}areas/{o["slug"]}/', NAVY) for o in AREA_PAGES if o['slug'] != a['slug']])
    ld = [{'@context': 'https://schema.org', **provider(), 'areaServed': a['name'].replace('&amp;', '&')}, faq_ld(a['faqs'])]
    write(f'areas/{a["slug"]}/index.html', wrap_page(head(a['title'], a['description'], prefix, ld), prefix, hero, main_with_sidebar(article, aside, 'More areas')))


def build_areas_hub():
    prefix = '../'
    hero = page_hero([('Home', prefix), ('Areas', None)], 'Areas covered', 'Areas we cover around Telford',
                     'We&#39;re based in Telford and cover homes within about 20 miles, across Telford &amp; Wrekin and the surrounding Shropshire towns and villages.',
                     'WhatsApp us')
    cards_html = ''.join(
        f"""            <a href="{prefix}areas/{a['slug']}/" class="svc-link" style="background: #FFFFFF; border: 1px solid {BORDER}; border-radius: 12px; padding: 24px; text-decoration: none; display: flex; align-items: center; justify-content: space-between; gap: 12px">
              <span style="display: flex; flex-direction: column; gap: 4px"><span class="svc-title" style="{H}; font-weight: 600; font-size: 20px; color: {NAVY}">{a['name']}</span><span style="font-size: 14.5px; color: {MUTED}">{AREA_DISTANCE[a['slug']]}</span></span>
              {icon(P_CHEV, TEAL, 18, 2.2)}
            </a>
""" for a in AREA_PAGES)
    main = f"""  <!-- Areas -->
  <section style="padding: clamp(56px, 7vw, 96px) clamp(20px, 4vw, 64px)">
    <div style="max-width: 1240px; margin: 0 auto; display: flex; flex-direction: column; gap: 56px">
{section(h2('Main areas') + chr(10) + '          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px">' + chr(10) + cards_html + '          </div>')}{section(h2('We also cover') + chr(10) + '          ' + chips([(t, None) for t in ALSO_COVERED]) + chr(10) + '          ' + para('And the towns and villages in between. If you&#39;re within about 20 miles of Telford, we can usually help.'))}{callout('Not sure if we cover you? Call <a href="' + PHONE_TEL + '">' + PHONE_DISPLAY + '</a> or send your postcode on <a href="' + WA + '" target="_blank" rel="noopener">WhatsApp</a>.', 'info')}    </div>
  </section>

"""
    write('areas/index.html', wrap_page(head('Areas We Cover | Plumber &amp; Heating Engineer near Telford | Flowrate',
                                             'Flowrate covers Telford and around 20 miles, including Wellington, Shifnal, Bridgnorth, Much Wenlock and Shrewsbury. Call 07982 303749.',
                                             prefix, [{'@context': 'https://schema.org', **provider(), 'areaServed': [a['name'] for a in AREA_PAGES] + ALSO_COVERED}]),
                                        prefix, hero, main))


def build_about():
    prefix = '../'
    hero = page_hero([('Home', prefix), ('About', None)], 'About Flowrate', 'Local, honest gas, heating &amp; plumbing',
                     'Flowrate Plumbing &amp; Heating Solutions is a Gas Safe registered heating engineer and plumber based in Telford, looking after homes and landlords across Telford and Shropshire.',
                     'WhatsApp us')
    article = (section('\n          '.join([h2('Who we are'),
                                             para('We&#39;re a local business based in Telford, covering homes within about 20 miles. We install, service and repair boilers, sort out heating problems, carry out landlord gas safety checks and take on plumbing jobs of all sizes.'),
                                             para('Most of our work comes from word of mouth and repeat customers, and our Google reviews say the same things again and again: punctual, professional and clear about what&#39;s being done.')]))
               + section(h2('How we work') + '\n          ' + checklist([
                   'A clear price agreed before any work starts',
                   'Everything explained in plain English, with photos or videos of the work where helpful',
                   'Honest advice, including when a repair makes more sense than a replacement',
                   'Turning up when we say we will, and leaving your home tidy',
                   'No extra work without your go-ahead',
               ]))
               + section('\n          '.join([h2('Registered and insured'),
                                             para('All our gas work is carried out by a Gas Safe registered engineer, and we hold £1 million public liability insurance. You can check any gas engineer on the <a href="https://www.gassaferegister.co.uk" target="_blank" rel="noopener" style="color: ' + TEAL + '; font-weight: 600">Gas Safe Register</a>.')]))
               + section(h2('At work') + '\n          ' + photo_grid(ABOUT_PHOTOS, prefix, 150))
               + section('\n          '.join([h2('Opening hours'),
                                             para('Monday to Friday, 9am to 5pm. Send a WhatsApp message at any time and we&#39;ll reply during working hours.')])))
    aside = service_sidebar(prefix)
    write('about/index.html', wrap_page(head('About Flowrate | Gas Safe Plumber &amp; Heating Engineer in Telford',
                                             'Flowrate Plumbing &amp; Heating Solutions: a Gas Safe registered, fully insured heating engineer and plumber based in Telford, rated 5.0 on Google.',
                                             prefix, [{'@context': 'https://schema.org', **provider(), 'areaServed': AREAS}]),
                                        prefix, hero, main_with_sidebar(article, aside)))


def build_reviews():
    prefix = '../'
    hero = page_hero([('Home', prefix), ('Reviews', None)], 'Reviews', 'Customer reviews',
                     'Flowrate is rated 5.0 out of 5 on Google from 10 reviews. Here&#39;s what local customers say, and where to read the rest.',
                     'WhatsApp us')
    topics = ['Honest pricing', 'Thoroughness', 'Clear explanations', 'Quick response', 'Efficiency', 'Reliability']
    main = f"""  <!-- Rating summary -->
  <section style="padding: clamp(56px, 7vw, 96px) clamp(20px, 4vw, 64px)">
    <div style="max-width: 1240px; margin: 0 auto; display: flex; flex-wrap: wrap; gap: 20px">
      <div style="flex: 1 1 340px; min-width: 0; background: #FFFFFF; border: 1px solid {BORDER}; border-radius: 16px; padding: 32px; display: flex; flex-direction: column; gap: 16px">
        <div style="display: flex; align-items: center; gap: 20px">
          <span style="{H}; font-weight: 600; font-size: 64px; line-height: 1; letter-spacing: -0.03em; color: {NAVY}">5.0</span>
          <span style="display: flex; flex-direction: column; gap: 6px"><span role="img" aria-label="Rated 5 out of 5" style="display: inline-flex; gap: 3px">{STAR * 5}</span><span style="font-size: 15px; color: {MUTED}">Based on 10 Google reviews</span></span>
        </div>
        <div style="display: flex; flex-wrap: wrap; gap: 10px; padding-top: 8px">
          <a href="{GOOGLE}" target="_blank" rel="noopener" style="display: inline-flex; align-items: center; gap: 8px; background: {NAVY}; color: #FFFFFF; text-decoration: none; font-weight: 600; font-size: 15px; padding: 13px 18px; border-radius: 8px">Read all reviews on Google</a>
          <a href="{GOOGLE}" target="_blank" rel="noopener" style="display: inline-flex; align-items: center; gap: 8px; border: 1px solid #D0D5DD; color: #101828; text-decoration: none; font-weight: 600; font-size: 15px; padding: 12px 18px; border-radius: 8px">Leave a review</a>
        </div>
      </div>
      <div style="flex: 1.4 1 420px; min-width: 0; background: #FFFFFF; border: 1px solid {BORDER}; border-radius: 16px; padding: 32px; display: flex; flex-direction: column; gap: 16px">
        <h2 style="margin: 0; {H}; font-weight: 600; font-size: 22px; color: {NAVY}">What customers mention most</h2>
        {chips([(t, None) for t in topics])}
        <p style="margin: 0; font-size: 15px; line-height: 1.6; color: {MUTED}">Themes Google picks out from our reviews. Had work done by us? A review on Google helps other local customers find us.</p>
      </div>
    </div>
  </section>

"""
    reviews = localise(REVIEWS, prefix)
    page_html = wrap_page(head('Customer Reviews | Rated 5.0 on Google | Flowrate Plumbing &amp; Heating',
                               'Flowrate Plumbing &amp; Heating Solutions is rated 5.0 on Google from 10 reviews. Read what customers in Telford and Shropshire say.',
                               prefix, [{'@context': 'https://schema.org', **provider(), 'sameAs': [GOOGLE]}]),
                          prefix, hero, main)
    # Use the reviews section as the page's main list; drop its duplicate heading link styling only.
    write('reviews/index.html', page_html.replace('Rated 5.0 by local customers', 'What customers say', 1))


def build_faqs():
    prefix = '../'
    hero = page_hero([('Home', prefix), ('FAQs', None)], 'FAQs', 'Frequently asked questions',
                     'Quick answers about booking, gas safety, boilers, landlord certificates and plumbing. Can&#39;t find what you need? Just ask.',
                     'Ask on WhatsApp')
    article = ''.join(faq_block([(q, with_links(a, prefix)) for q, a in qs], title, i == 0) for i, (title, qs) in enumerate(FAQ_GROUPS))
    aside = service_sidebar(prefix)
    all_q = [(q, a) for _, qs in FAQ_GROUPS for q, a in qs]
    write('faqs/index.html', wrap_page(head('FAQs | Boilers, Gas Safety &amp; Plumbing Questions | Flowrate Telford',
                                            'Answers to common questions about boiler servicing, repairs, gas safety, landlord certificates and plumbing in Telford and Shropshire.',
                                            prefix, [faq_ld(all_q)]),
                                       prefix, hero, main_with_sidebar(article, aside)))


FORM_EMAIL = 'rishipatel1283@gmail.com'
FORM_ENDPOINT = 'https://formsubmit.co/' + FORM_EMAIL
FORM_AJAX = 'https://formsubmit.co/ajax/' + FORM_EMAIL

CONTACT_JS = """<script>
(function () {
  var form = document.getElementById('cb-form');
  var done = document.getElementById('cb-done');
  var err = document.getElementById('cb-error');
  var btn = document.getElementById('cb-send');
  function waText(d) {
    var lines = ["Hi, I'd like a call back from Flowrate.",
      'Job: ' + d.get('job'), 'Name: ' + d.get('name'), 'Phone: ' + d.get('phone')];
    if (d.get('postcode')) lines.push('Postcode: ' + d.get('postcode'));
    if (d.get('message')) lines.push('Details: ' + d.get('message'));
    return 'https://wa.me/447982303749?text=' + encodeURIComponent(lines.join('\\n'));
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!form.reportValidity()) return;
    var d = new FormData(form);
    if (d.get('_honey')) return;
    var data = {};
    d.forEach(function (v, k) { data[k] = v; });
    err.hidden = true; btn.disabled = true; btn.textContent = 'Sending...';
    fetch('""" + FORM_AJAX + """', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify(data)
    }).then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
      .then(function (res) {
        if (!res.ok || String(res.j.success) !== 'true') throw new Error(res.j.message || 'failed');
        form.hidden = true; done.hidden = false;
      })
      .catch(function (e) {
        if (window.console) console.warn('Form send failed:', e);
        document.getElementById('cb-wa-fallback').href = waText(d);
        err.hidden = false;
      })
      .then(function () { btn.disabled = false; btn.textContent = 'Send request'; });
  });
  document.getElementById('cb-wa').addEventListener('click', function (e) {
    e.preventDefault();
    if (!form.reportValidity()) return;
    window.open(waText(new FormData(form)), '_blank');
  });
  document.getElementById('cb-again').addEventListener('click', function () {
    form.reset(); done.hidden = true; form.hidden = false;
  });
})();
</script>
"""


def build_contact():
    prefix = '../'
    hero = page_hero([('Home', prefix), ('Contact', None)], 'Contact', 'Get in touch',
                     'Call or send a WhatsApp message for advice or a price. Photos of the problem help us give you a quicker, clearer answer.',
                     'WhatsApp us')
    field = 'font: inherit; font-size: 16px; color: #101828; background: #FFFFFF; border: 1px solid #D0D5DD; border-radius: 8px; padding: 12px 14px; width: 100%; box-sizing: border-box'
    label = f'font-size: 14px; font-weight: 500; color: #344054'
    opts = ''.join(f'<option>{o}</option>' for o in ['Boiler service', 'Boiler repair', 'New boiler', 'Central heating', 'Landlord gas safety certificate', 'Leak', 'Other plumbing'])
    def ways(ic, title, value, href=None, ext=False):
        val = f'<a href="{href}"{" target=\"_blank\" rel=\"noopener\"" if ext else ""} style="color: {NAVY}; text-decoration: none; font-weight: 600; font-size: 17px">{value}</a>' if href else f'<span style="color: {NAVY}; font-weight: 600; font-size: 17px">{value}</span>'
        return f"""            <div style="display: flex; gap: 14px; align-items: flex-start; padding: 18px 0; border-top: 1px solid #EFEDE8">
              <span style="width: 40px; height: 40px; flex-shrink: 0; border-radius: 10px; background: #E6F4F7; display: flex; align-items: center; justify-content: center">{icon(ic, TEAL, 20, 2)}</span>
              <span style="display: flex; flex-direction: column; gap: 2px"><span style="font-size: 13px; color: #5B6472">{title}</span>{val}</span>
            </div>
"""
    main = f"""  <!-- Contact -->
  <section style="padding: clamp(56px, 7vw, 96px) clamp(20px, 4vw, 64px)">
    <div style="max-width: 1240px; margin: 0 auto; display: flex; flex-wrap: wrap; align-items: flex-start; gap: 32px">
      <div style="flex: 1 1 360px; min-width: 0; background: #FFFFFF; border: 1px solid {BORDER}; border-radius: 16px; padding: 28px 32px 14px">
        <h2 style="margin: 0 0 6px; {H}; font-weight: 600; font-size: 24px; color: {NAVY}">Contact details</h2>
{ways(P_PHONE, 'Call', PHONE_DISPLAY, PHONE_TEL)}{ways(P_WA, 'WhatsApp', 'Send a message or photos', WA, True)}{ways('<circle cx="12" cy="12" r="9"></circle><path d="M12 7v5l3 2"></path>', 'Opening hours', 'Monday – Friday, 9am – 5pm')}{ways('<path d="M12 22s7-6.1 7-12a7 7 0 0 0-14 0c0 5.9 7 12 7 12z"></path><circle cx="12" cy="10" r="2.5"></circle>', 'Based in', 'Telford, Shropshire · covering 20 miles')}{ways('<path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"></path>', 'Google Business profile', 'Flowrate on Google Maps', GOOGLE, True)}      </div>
      <div style="flex: 1.3 1 440px; min-width: 0; background: #FFFFFF; border: 1px solid {BORDER}; border-top: 3px solid {ORANGE}; border-radius: 16px; padding: 28px 32px 32px">
        <form id="cb-form" action="{FORM_ENDPOINT}" method="POST" style="display: flex; flex-direction: column; gap: 16px; margin: 0">
          <input type="hidden" name="_subject" value="New call-back request from the Flowrate website">
          <input type="hidden" name="_template" value="table">
          <input type="hidden" name="_next" value="https://www.flowrateplumbingheating.co.uk/contact/">
          <input type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true" style="position: absolute; left: -9999px; width: 1px; height: 1px; opacity: 0">
          <div style="display: flex; flex-direction: column; gap: 6px">
            <h2 style="margin: 0; {H}; font-weight: 600; font-size: 24px; color: {NAVY}">Request a call back</h2>
            <p style="margin: 0; font-size: 15px; line-height: 1.55; color: {MUTED}">Fill this in and we&#39;ll call you back during working hours, usually the same day.</p>
          </div>
          <div style="display: flex; flex-direction: column; gap: 6px"><label for="cb-job" style="{label}">What do you need?</label><select id="cb-job" name="job" style="{field}">{opts}</select></div>
          <div style="display: flex; flex-wrap: wrap; gap: 14px">
            <div style="flex: 1 1 180px; display: flex; flex-direction: column; gap: 6px"><label for="cb-name" style="{label}">Name</label><input id="cb-name" name="name" type="text" autocomplete="name" required style="{field}"></div>
            <div style="flex: 1 1 180px; display: flex; flex-direction: column; gap: 6px"><label for="cb-phone" style="{label}">Phone</label><input id="cb-phone" name="phone" type="tel" autocomplete="tel" required style="{field}"></div>
          </div>
          <div style="display: flex; flex-direction: column; gap: 6px"><label for="cb-email" style="{label}">Email <span style="font-weight: 400; color: #6B7280">(optional)</span></label><input id="cb-email" name="email" type="email" autocomplete="email" style="{field}"></div>
          <div style="display: flex; flex-direction: column; gap: 6px"><label for="cb-postcode" style="{label}">Postcode</label><input id="cb-postcode" name="postcode" type="text" autocomplete="postal-code" style="{field}"></div>
          <div style="display: flex; flex-direction: column; gap: 6px"><label for="cb-msg" style="{label}">Details <span style="font-weight: 400; color: #6B7280">(optional)</span></label><textarea id="cb-msg" name="message" rows="4" style="{field}; resize: vertical"></textarea></div>
          <button type="submit" id="cb-send" class="btn" style="font: inherit; font-size: 16px; font-weight: 600; color: #FFFFFF; background: {ORANGE}; border: 0; border-radius: 8px; padding: 16px 24px; cursor: pointer">Send request</button>
          <p style="margin: 0; font-size: 14px; color: {MUTED}; text-align: center">Prefer WhatsApp? <a href="{WA}" id="cb-wa" target="_blank" rel="noopener" style="color: {TEAL}; font-weight: 600">Send these details on WhatsApp instead</a></p>
          <p id="cb-error" hidden role="alert" style="margin: 0; font-size: 15px; line-height: 1.55; color: #B42318; background: #FEF3F2; border: 1px solid #FECDCA; border-radius: 8px; padding: 12px 14px">Sorry, that didn&#39;t send. Please call <a href="{PHONE_TEL}" style="color: #B42318; font-weight: 600">{PHONE_DISPLAY}</a> or <a href="{WA}" id="cb-wa-fallback" target="_blank" rel="noopener" style="color: #B42318; font-weight: 600">send it on WhatsApp</a>.</p>
        </form>
        <div id="cb-done" hidden style="display: flex; flex-direction: column; align-items: flex-start; gap: 12px; padding: 24px 0">
          <h2 style="margin: 0; {H}; font-weight: 600; font-size: 24px; color: {NAVY}">Thank you</h2>
          <p style="margin: 0; font-size: 16px; line-height: 1.6; color: {MUTED}">We&#39;ve got your details and will call you back during working hours. For anything urgent, call <a href="{PHONE_TEL}" style="color: {NAVY}; font-weight: 600">{PHONE_DISPLAY}</a>.</p>
          <button type="button" id="cb-again" style="font: inherit; font-size: 15px; font-weight: 600; color: {NAVY}; background: #FFFFFF; border: 1px solid #D0D5DD; border-radius: 8px; padding: 11px 18px; cursor: pointer">Start again</button>
        </div>
      </div>
    </div>
  </section>

"""
    page_html = wrap_page(head('Contact Flowrate | Plumber &amp; Heating Engineer in Telford | 07982 303749',
                               'Call 07982 303749 or send a WhatsApp message to Flowrate Plumbing &amp; Heating Solutions, Telford. Open Monday to Friday, 9am to 5pm.',
                               prefix, [{'@context': 'https://schema.org', **provider(), 'openingHours': 'Mo-Fr 09:00-17:00'}]),
                          prefix, hero, main)
    write('contact/index.html', page_html.replace('</body>', CONTACT_JS + '</body>', 1))


BATH_BEFORE_ALT = 'Before: water-damaged wood-effect vanity unit with a stained, swollen front'
BATH_AFTER_ALT = 'After: new gloss grey vanity unit with a square basin, chrome tap and back-to-wall toilet'


def work_card(media, title, text, link_href, link_text):
    return f"""        <div style="flex: FLEX; min-width: 0; background: #F8F7F4; border: 1px solid {BORDER}; border-radius: 16px; padding: 24px; display: flex; flex-direction: column; align-items: center; gap: 20px">
          {media}
          <div style="align-self: stretch; display: flex; flex-direction: column; gap: 8px">
            <h3 style="margin: 0; {H}; font-weight: 600; font-size: 20px; color: {NAVY}">{title}</h3>
            <p style="margin: 0; font-size: 15.5px; line-height: 1.6; color: {MUTED}">{text}</p>
            <a href="{link_href}" style="display: inline-flex; align-items: center; gap: 6px; font-size: 15px; font-weight: 600; color: {TEAL}; text-decoration: none; padding-top: 4px">{link_text} {icon('<path d="M5 12h14M13 6l6 6-6 6"></path>', TEAL, 16, 2.2)}</a>
          </div>
        </div>
"""


def home_work_block():
    bath = work_card(before_after('assets/work/bathroom-before.jpg', 'assets/work/bathroom-after.jpg', BATH_BEFORE_ALT, BATH_AFTER_ALT, 2000),
                     'Bathroom refit', 'A water-damaged vanity unit swapped for a new gloss grey unit, with a new basin, tap and back-to-wall toilet. Drag the slider to compare.',
                     'services/bathroom-renovations/', 'About bathroom renovations').replace('FLEX', '1 1 380px')
    boiler = work_card(video_photo(87, 'assets/work/boiler-install.mp4', 'assets/work/boiler-install-poster.jpg',
                                   'Video of a recent Baxi boiler installation by Flowrate', '', '1 / 1'),
                       'New Baxi boiler', 'Neat copper pipework and a magnetic filter to keep the system free of sludge. Tap the photo to watch the video.',
                       'services/boiler-installation/', 'About boiler installation').replace('FLEX', '1 1 380px')
    links = {53: 'services/bathroom-renovations/', 64: 'services/general-plumbing/', 39: 'services/boiler-servicing/'}
    pairs = ''.join(work_card(pair_slider(b, a, '', 420), title, text + ' Drag to compare.', links[a], 'See this service')
                    .replace('FLEX', '1 1 280px') for b, a, title, text in PAIRS)
    gallery = photo_grid(HOME_GALLERY, '', 140, captions=False, ratio='1 / 1', cls='pgrid6')
    meet = photo_grid(MEET_ENGINEER, '', 150, captions=False)
    return f"""  <!-- Recent work -->
  <section id="work" style="background: #FFFFFF; border-top: 1px solid {BORDER}; padding: clamp(64px, 8vw, 104px) clamp(20px, 4vw, 64px)">
    <div style="max-width: 1240px; margin: 0 auto; display: flex; flex-direction: column; gap: 40px">
      <div style="display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 16px 48px">
        <div style="display: flex; flex-direction: column; gap: 12px">
          <span style="font-size: 13px; font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; color: {TEAL}">Recent work</span>
          <h2 style="margin: 0; {H}; font-weight: 600; font-size: clamp(30px, 3.2vw, 42px); line-height: 1.15; letter-spacing: -0.02em; color: {NAVY}">Recent jobs</h2>
        </div>
        <a href="tel:+447982303749" style="display: inline-flex; align-items: center; gap: 8px; border: 1px solid #D0D5DD; color: #101828; text-decoration: none; font-weight: 600; font-size: 15px; padding: 13px 20px; border-radius: 8px">Get a quote: 07982 303749</a>
      </div>
      <div style="display: flex; flex-wrap: wrap; align-items: stretch; gap: 20px">
{bath}{boiler}      </div>
      <div style="display: flex; flex-wrap: wrap; align-items: stretch; gap: 20px">
{pairs}      </div>
      <div style="display: flex; flex-direction: column; gap: 18px">
        <div style="display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 8px 24px">
          <h3 style="margin: 0; {H}; font-weight: 600; font-size: 22px; color: {NAVY}">Bathrooms, kitchens, boilers and heating</h3>
          <a href="our-work/" style="display: inline-flex; align-items: center; gap: 6px; font-size: 15px; font-weight: 600; color: {TEAL}; text-decoration: none">See all our work {icon('<path d="M5 12h14M13 6l6 6-6 6"></path>', TEAL, 16, 2.2)}</a>
        </div>
        {gallery}
      </div>
    </div>
  </section>

  <!-- Meet your engineer -->
  <section style="padding: clamp(64px, 8vw, 104px) clamp(20px, 4vw, 64px)">
    <div style="max-width: 1240px; margin: 0 auto; display: flex; flex-wrap: wrap; align-items: center; gap: 48px">
      <div style="flex: 1 1 340px; min-width: 0; display: flex; flex-direction: column; gap: 18px; max-width: 460px">
        <span style="font-size: 13px; font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; color: {TEAL}">Meet your engineer</span>
        <h2 style="margin: 0; {H}; font-weight: 600; font-size: clamp(30px, 3.2vw, 42px); line-height: 1.15; letter-spacing: -0.02em; color: {NAVY}">The person you speak to is the person who turns up</h2>
        <p style="margin: 0; font-size: 16.5px; line-height: 1.7; color: {MUTED}">No call centre and no subcontractors you&#39;ve never met. Every job is quoted, carried out and explained by the same Gas Safe registered engineer.</p>
        <a href="about/" style="align-self: flex-start; display: inline-flex; align-items: center; gap: 6px; font-size: 15px; font-weight: 600; color: {TEAL}; text-decoration: none">About Flowrate {icon('<path d="M5 12h14M13 6l6 6-6 6"></path>', TEAL, 16, 2.2)}</a>
      </div>
      <div style="flex: 2 1 520px; min-width: 0">
        {meet}
      </div>
    </div>
  </section>

"""


HERO_START = ('      <!-- Right: home heating illustration -->', '      <!-- Right: hero photo -->')
HERO_END = '    </div>\n  </section>\n\n  <!-- Trust strip -->'


def hero_photo_block():
    stars = ''.join('<svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="#F5A524"><path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"></path></svg>' for _ in range(5))
    chip = 'position: absolute; background: #FFFFFF; border-radius: 12px; padding: 12px 16px; box-shadow: 0 10px 28px rgba(15,27,45,0.16); color: #0F1B2D'
    img = photo_img(HOME_HERO, '', 'display: block; width: 100%; height: 100%; object-fit: cover; object-position: center 30%', eager=True)
    return f"""      <!-- Right: hero photo -->
      <div style="flex: 1 1 420px; min-width: 0; display: flex; justify-content: center">
        <div style="position: relative; width: 100%; max-width: 500px; aspect-ratio: 4 / 5">
          <div style="position: absolute; inset: 0; border-radius: 20px; overflow: hidden; background: #E7E5E0; box-shadow: 0 24px 56px rgba(15,27,45,0.18)">{img}</div>
          <div style="{chip}; left: -14px; top: 28px; display: flex; align-items: center; gap: 10px; font-size: 14px; font-weight: 600">
            <span style="width: 28px; height: 28px; border-radius: 50%; background: #E6F4F7; display: flex; align-items: center; justify-content: center">{icon('<path d="M20 6 9 17l-5-5"></path>', TEAL, 16, 2.6)}</span>
            Gas Safe registered
          </div>
          <a href="{GOOGLE}" target="_blank" rel="noopener" style="{chip}; right: -14px; bottom: 28px; display: flex; flex-direction: column; gap: 4px; text-decoration: none">
            <span role="img" aria-label="Rated 5 out of 5" style="display: inline-flex; gap: 2px">{stars}</span>
            <span style="font-size: 14px; font-weight: 600">5.0 on Google · 10 reviews</span>
          </a>
        </div>
      </div>
"""


def add_home_hero(h):
    start = next(m for m in HERO_START if m in h)
    i = h.index(start)
    j = h.index(HERO_END, i)
    return h[:i] + hero_photo_block() + h[j:]


def add_our_work_links(h):
    nav_old = '<a href="reviews/" style="color: #344054; text-decoration: none; padding: 12px 0">Reviews</a>'
    nav_new = nav_old + '\n        <a href="our-work/" style="color: #344054; text-decoration: none; padding: 12px 0">Our work</a>'
    if 'href="our-work/" style="color: #344054' not in h:
        assert h.count(nav_old) == 1
        h = h.replace(nav_old, nav_new)
    foot_old = '<a href="reviews/" style="color: #AEB9C7; text-decoration: none; font-size: 14.5px">Reviews</a>'
    foot_new = foot_old + '\n          <a href="our-work/" style="color: #AEB9C7; text-decoration: none; font-size: 14.5px">Our work</a>'
    if 'href="our-work/" style="color: #AEB9C7' not in h:
        assert h.count(foot_old) == 1, h.count(foot_old)
        h = h.replace(foot_old, foot_new)
    return h


def add_home_work(h):
    block = home_work_block()
    if '<!-- Recent work -->' in h:
        i = h.index('  <!-- Recent work -->')
        j = h.index('  <!-- Reviews -->', i)
        h = h[:i] + block + h[j:]
    else:
        h = h.replace('  <!-- Reviews -->', block + '  <!-- Reviews -->', 1)
    return h


def build_our_work():
    prefix = '../'
    hero = page_hero([('Home', prefix), ('Our work', None)], 'Our work', 'Our work around Telford &amp; Shropshire',
                     'Photos from recent jobs: bathrooms, kitchens and gas hobs, boilers, radiators and everyday plumbing. Every job here was carried out by Flowrate.',
                     'WhatsApp us')
    pairs = ''.join(f"""        <div style="min-width: 0; display: flex; flex-direction: column; gap: 12px">
          {pair_slider(b, a, prefix, 600)}
          <h3 style="margin: 4px 0 0; {H}; font-weight: 600; font-size: 19px; color: {NAVY}">{title}</h3>
          <p style="margin: 0; font-size: 15px; line-height: 1.6; color: {MUTED}">{text}</p>
        </div>
""" for b, a, title, text in PAIRS)
    bath_pair = f"""        <div style="min-width: 0; display: flex; flex-direction: column; gap: 12px">
          {before_after(prefix + 'assets/work/bathroom-before.jpg', prefix + 'assets/work/bathroom-after.jpg', BATH_BEFORE_ALT, BATH_AFTER_ALT, 600)}
          <h3 style="margin: 4px 0 0; {H}; font-weight: 600; font-size: 19px; color: {NAVY}">Bathroom refit</h3>
          <p style="margin: 0; font-size: 15px; line-height: 1.6; color: {MUTED}">A water-damaged vanity unit replaced with a new gloss grey unit, basin, tap and toilet.</p>
        </div>
"""
    groups = ''.join(section(h2(title) + '\n          ' + photo_grid(nums, prefix, 160)) for title, nums in GALLERY)
    main = f"""  <!-- Gallery -->
  <section style="padding: clamp(56px, 7vw, 96px) clamp(20px, 4vw, 64px)">
    <div style="max-width: 1240px; margin: 0 auto; display: flex; flex-direction: column; gap: 72px">
{section(h2('Before and after') + chr(10) + '          ' + para('Drag the sliders to compare.') + chr(10) + '      <div class="pgridba" style="display: grid; gap: 28px">' + chr(10) + bath_pair + pairs + '      </div>')}{groups}    </div>
  </section>

"""
    write('our-work/index.html', wrap_page(head('Our Work | Bathrooms, Boilers &amp; Plumbing Photos | Flowrate Telford',
                                                'Photos of recent Flowrate jobs around Telford and Shropshire: bathroom refits, gas hobs, boiler installations, radiators and plumbing.',
                                                prefix, [{'@context': 'https://schema.org', **provider()}]),
                                           prefix, hero, main))


GRID_CSS = ('.pgrid4{grid-template-columns:repeat(4,minmax(0,1fr))!important}'
            '.pgrid6{grid-template-columns:repeat(6,minmax(0,1fr))!important}'
            '@media (max-width:900px){.pgrid6{grid-template-columns:repeat(3,minmax(0,1fr))!important}'
            '.pgrid4{grid-template-columns:repeat(3,minmax(0,1fr))!important}}'
            '.pgridba{grid-template-columns:repeat(4,minmax(0,1fr))!important}'
            '@media (max-width:1100px){.pgridba{grid-template-columns:repeat(2,minmax(0,1fr))!important}}'
            '@media (max-width:600px){.pgrid4,.pgrid6{grid-template-columns:repeat(2,minmax(0,1fr))!important}'
            '.pgridba{grid-template-columns:minmax(0,1fr)!important}}\n')


def patch_home():
    """Point the homepage's menu, footer and area list at the real pages and drop the legal links."""
    global HOME
    h = HOME
    h = re.sub(r'\s*<span style="display: flex; flex-wrap: wrap; gap: 8px 24px">\s*<a href="#"[^>]*>Privacy policy</a>.*?</span>', '', h, flags=re.S)
    top = home_chunk_from(h, '<!-- Utility bar -->', '<!-- Hero -->')
    h = h.replace(top, localise(top, ''), 1)
    foot = home_chunk_from(h, '<!-- Footer: full site map -->', '</footer>', True)
    h = h.replace(foot, localise(foot, ''), 1)
    chip = '<li style="background: #FFFFFF; border: 1px solid #E7E5E0; border-radius: 8px; padding: 9px 14px; font-size: 15px; color: #344054">{t}</li>'
    linked = '<li><a href="areas/{s}/" style="display: block; background: #FFFFFF; border: 1px solid #E7E5E0; border-radius: 8px; padding: 9px 14px; font-size: 15px; color: #344054; text-decoration: none">{t}</a></li>'
    for a in AREA_PAGES:
        h = h.replace(chip.format(t=a['name']), linked.format(s=a['slug'], t=a['name']))
    marker = "Not sure if you're covered? Just ask.</p>"
    if marker in h and 'href="areas/" style="align-self' not in h:
        h = h.replace(marker, marker + f'\n        <a href="areas/" style="align-self: flex-start; display: inline-flex; align-items: center; gap: 6px; font-size: 15px; font-weight: 600; color: {TEAL}; text-decoration: none">See all areas we cover {icon("<path d=\"M5 12h14M13 6l6 6-6 6\"></path>", TEAL, 16, 2.2)}</a>', 1)
    h = re.sub(r'\.pgrid4\{[^\n]*\n', '', h)  # drop an older copy of the grid rules
    h = h.replace('</style>', GRID_CSS + '</style>', 1)
    h = add_slider_script(add_home_work(add_home_hero(add_our_work_links(h))), 'index.html')
    HOME = h
    open(os.path.join(REPO, 'index.html'), 'w').write(h)
    WRITTEN.append('index.html')


def home_chunk_from(h, a, b, inclusive=False):
    i = h.index(a)
    j = h.index(b, i)
    return h[i:j + (len(b) if inclusive else 0)]


if __name__ == '__main__':
    patch_home()
    init_chunks()
    for s in SERVICES:
        build_service(s)
    build_services_hub()
    for a in AREA_PAGES:
        build_area(a)
    build_areas_hub()
    build_about()
    build_reviews()
    build_faqs()
    build_contact()
    build_our_work()
    probs = check_all()
    print('pages written:', len(WRITTEN))
    for w in WRITTEN:
        print('  ', w)
    print('problems:', len(probs))
    for p in probs:
        print('  ', p)
