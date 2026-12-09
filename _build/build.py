# Builds the content pages of rootsquitbadhabits.com from content_*.py.
# Run from the repo root:  python _build/build.py
# Writes: <lang>/<slug>/index.html pages, de|fr|es home pages, alternatives,
# the content block of the English home (index.html), sitemap.xml, llms.txt,
# assets/shots/*.webp. The English home keeps its own store-jump script.
import html, json, os, re, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from content_en import EN
from content_de import DE
from content_fr import FR
from content_es import ES
from content_ro import RO
from content_topics import TOPICS as TOPIC_TEXT
from content_lists import LISTS, LIST_ORDER, DISCLOSURE
from content_lists_i18n import LISTS_I18N, UI as LIST_UI

SITE = 'https://rootsquitbadhabits.com'
LANGS = [EN, DE, FR, ES, RO]
INTENTS = ['smoking', 'vaping', 'drinking', 'porn', 'social', 'gambling', 'food', 'gaming']
TOPICS = ['multi', 'grow']
APPLE_ID, PKG = '6808912952', 'com.fineasbn.roots'
IOS_URL = f'https://apps.apple.com/app/id{APPLE_ID}'
PLAY_URL = f'https://play.google.com/store/apps/details?id={PKG}'
TODAY = date.today().isoformat()
SHOTS_SRC = 'D:/aplicatie Roots/store-assets/v4/out_v2'
SAME_AS = [IOS_URL, PLAY_URL, 'https://www.tiktok.com/@roots__app', 'https://www.instagram.com/roots__app/']
LEGAL = 'https://fineasbene.github.io/roots-legal'
HELPLINE = 'https://findahelpline.com'

e = lambda s: html.escape(s, quote=True)


def home_path(L):
    return '/' if L['lang'] == 'en' else f"/{L['lang']}/"


def intent_path(L, key):
    base = '' if L['lang'] == 'en' else f"/{L['lang']}"
    return f"{base}/{L['intents'][key]['slug']}/"


def topic_path(L, key):
    base = '' if L['lang'] == 'en' else f"/{L['lang']}"
    return f"{base}/{TOPIC_TEXT[L['lang']][key]['slug']}/"


def section_topics(L, exclude=None):
    T = TOPIC_TEXT[L['lang']]
    links = ''.join(f'<li><a href="{topic_path(L, k)}">{e(T[k]["short"])}</a></li>' for k in TOPICS if k != exclude)
    return f'<section><h2>{e(T["more"])}</h2><ul class="habits">{links}</ul></section>'


LIST_SHORT = {
 'en': {'vaping': 'Best apps to quit vaping', 'smoking': 'Best apps to quit smoking', 'porn': 'Best apps to quit porn', 'drinking': 'Best apps to stop drinking', 'multi': 'Apps for several habits at once', 'grow': 'Gamified quit apps'},
 'de': {'vaping': 'Apps zum Vapen aufhören', 'smoking': 'Apps zum Rauchen aufhören', 'porn': 'Apps gegen Pornos', 'drinking': 'Apps gegen Alkohol', 'multi': 'Apps für mehrere Gewohnheiten', 'grow': 'Gamification-Apps'},
 'fr': {'vaping': 'Apps pour arrêter de vapoter', 'smoking': 'Apps pour arrêter de fumer', 'porn': 'Apps pour arrêter le porno', 'drinking': "Apps pour arrêter l'alcool", 'multi': 'Apps pour plusieurs habitudes', 'grow': 'Apps ludiques'},
 'ro': {'vaping': 'Aplicații ca să te lași de vape', 'smoking': 'Aplicații ca să te lași de fumat', 'porn': 'Aplicații ca să te lași de porno', 'drinking': 'Aplicații ca să te lași de alcool', 'multi': 'Aplicații pentru mai multe vicii', 'grow': 'Aplicații gamificate'},
 'es': {'vaping': 'Apps para dejar de vapear', 'smoking': 'Apps para dejar de fumar', 'porn': 'Apps para dejar el porno', 'drinking': 'Apps para dejar el alcohol', 'multi': 'Apps para varios hábitos', 'grow': 'Apps gamificadas'},
}


def list_data(L, key):
    """The comparison page for one language: English facts, local wording."""
    en = LISTS[key]
    if L['lang'] == 'en':
        return en, [dict(a) for a in en['apps']], DISCLOSURE
    tr = LISTS_I18N[L['lang']][key]
    apps = []
    for a, (best, text, stores, price) in zip(en['apps'], tr['apps']):
        x = dict(a, best=best, text=text, stores=stores, price=price)
        if a.get('roots'):
            x['name'] = f"{L['name']} ({LIST_UI[L['lang']]['ours']})"
        apps.append(x)
    assert len(apps) == len(en['apps']) == len(tr['apps']), (L['lang'], key)
    return tr, apps, LIST_UI[L['lang']]['disclosure']


def list_path(L, key):
    base = '' if L['lang'] == 'en' else f"/{L['lang']}"
    slug = LISTS[key]['slug'] if L['lang'] == 'en' else LISTS_I18N[L['lang']][key]['slug']
    return f"{base}/{slug}/"


def section_lists(L, exclude=None):
    links = ''.join(f'<li><a href="{list_path(L, k)}">{e(LIST_SHORT[L["lang"]][k])}</a></li>' for k in LIST_ORDER if k != exclude)
    return f'<section><h2>{e(LIST_UI[L["lang"]]["compared"])}</h2><ul class="habits">{links}</ul></section>'


def abs_url(p):
    return SITE + p


def app_jsonld(L, page_url):
    return {
        '@context': 'https://schema.org', '@type': 'MobileApplication',
        'name': 'Roots: Quit Bad Habits & Grow', 'alternateName': ['Roots', L['name']],
        'description': L['home']['meta'], 'url': abs_url(home_path(L)), 'image': SITE + '/icon.png',
        'operatingSystem': 'iOS, iPadOS, Android', 'applicationCategory': 'HealthApplication',
        'inLanguage': ['en', 'de', 'fr', 'es'],
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD', 'category': 'free'},
        'downloadUrl': [IOS_URL, PLAY_URL], 'installUrl': [IOS_URL, PLAY_URL], 'sameAs': SAME_AS,
    }


def faq_jsonld(faqs):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faqs]}


def alternates(paths):
    """paths: {lang: path}. hreflang links incl. x-default (English)."""
    out = [f'<link rel="alternate" hreflang="{l}" href="{abs_url(p)}" />' for l, p in paths.items()]
    if 'en' in paths:
        out.append(f'<link rel="alternate" hreflang="x-default" href="{abs_url(paths["en"])}" />')
    return '\n'.join(out)


def store_buttons(L, extra_class=''):
    u = L['ui']
    return f'''<div class="btns {extra_class}">
  <a class="btn" data-store="ios" href="{IOS_URL}"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M16.365 1.43c0 1.14-.42 2.2-1.24 3.12-.99 1.1-2.19 1.73-3.48 1.63a3.6 3.6 0 0 1-.03-.44c0-1.1.47-2.27 1.31-3.22.42-.48.95-.88 1.6-1.2.64-.32 1.25-.5 1.82-.53.02.21.02.42.02.64zM20.9 17.4c-.53 1.2-.78 1.74-1.46 2.8-.95 1.48-2.29 3.32-3.95 3.34-1.47.01-1.85-.96-3.85-.95-2 .01-2.42.97-3.9.95-1.66-.02-2.93-1.68-3.88-3.16C1.2 16.23.93 11.4 2.7 8.83c1.26-1.83 3.24-2.9 5.1-2.9 1.9 0 3.09 1.04 4.66 1.04 1.52 0 2.45-1.05 4.65-1.05 1.66 0 3.42.9 4.67 2.47-4.1 2.25-3.44 8.1-.88 9.01z"/></svg><span class="t"><span class="s">{e(u["store_ios_small"])}</span><span class="b">App Store</span></span></a>
  <a class="btn" data-store="android" href="{PLAY_URL}"><svg viewBox="0 0 100 100" aria-hidden="true"><polygon fill="#00a0ff" points="10,5 60,50 10,95"/><polygon fill="#00e28c" points="10,5 60,50 76,40"/><polygon fill="#ff3a44" points="10,95 60,50 76,60"/><polygon fill="#ffce00" points="76,40 60,50 76,60 90,50"/></svg><span class="t"><span class="s">{e(u["store_play_small"])}</span><span class="b">Google Play</span></span></a>
</div>
<p class="freenote">{e(u["free_note"])}</p>'''


def section_how(L):
    items = ''.join(f'<li><h3>{e(t)}</h3><p>{e(d)}</p></li>' for t, d in L['how']['items'])
    return f'<section><h2>{e(L["ui"]["how"])}</h2><ul class="cards">{items}</ul></section>'


def section_plans(L):
    p = L['plans']
    pro = ''.join(f'<li>{e(x)}</li>' for x in p['pro'])
    return f'''<section><h2>{e(L["ui"]["plans"])}</h2><div class="plans">
<div class="plan"><h3>{e(p["free_title"])}</h3><p>{e(p["free"])}</p></div>
<div class="plan pro"><h3>{e(p["pro_title"])}</h3><ul>{pro}</ul><p class="muted">{e(p["note"])}</p></div>
</div></section>'''


def section_faq(L, faqs):
    qs = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faqs)
    return f'<section><h2>{e(L["ui"]["faq"])}</h2><div class="faq">{qs}</div></section>'


def section_habits(L, heading, exclude=None):
    links = ''.join(f'<li><a href="{intent_path(L, k)}">{e(L["intents"][k]["short"])}</a></li>'
                    for k in INTENTS if k != exclude)
    return f'<section><h2>{e(heading)}</h2><ul class="habits">{links}</ul></section>'


def section_help(L):
    return f'<p class="help">{e(L["ui"]["help"])} <a href="{HELPLINE}" rel="noopener">findahelpline.com</a>.</p>'


def section_smoking_facts(L):
    f = L['smoking_facts']
    rows = ''.join(f'<li><b>{e(t)}</b><span>{e(d)}</span></li>' for t, d in f['items'])
    return f'''<section><h2>{e(f["heading"])}</h2><ul class="timeline">{rows}</ul>
<p class="muted small"><a href="https://www.who.int/news-room/questions-and-answers/item/tobacco-health-benefits-of-smoking-cessation" rel="noopener">{e(f["source"])}</a></p></section>'''


def shot(L, name):
    return (f'<figure class="shot"><img src="/assets/shots/{L["lang"]}-{name}.webp" width="560" height="1214" '
            f'loading="lazy" alt="{e(L["ui"]["shot_alt"])}" /></figure>')


def lang_switch(paths, current):
    names = {x['lang']: x['lang_name'] for x in LANGS}
    return ' · '.join(
        f'<a href="{p}" hreflang="{l}" lang="{l}"{" aria-current=\"page\"" if l == current else ""}>{e(names[l])}</a>'
        for l, p in paths.items())


def page(L, path, title, meta, h1, lead, blocks, alt_paths, jsonld, page_key):
    u = L['ui']
    ld = '\n'.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in jsonld)
    return f'''<!doctype html>
<html lang="{L["lang"]}">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{e(title)}</title>
<meta name="description" content="{e(meta)}" />
<link rel="canonical" href="{abs_url(path)}" />
{alternates(alt_paths)}
<meta property="og:type" content="website" />
<meta property="og:site_name" content="Roots" />
<meta property="og:locale" content="{L["locale"]}" />
<meta property="og:title" content="{e(title)}" />
<meta property="og:description" content="{e(meta)}" />
<meta property="og:url" content="{abs_url(path)}" />
<meta property="og:image" content="{SITE}/icon.png" />
<meta name="twitter:card" content="summary" />
<link rel="icon" href="/icon.png" />
<link rel="stylesheet" href="/assets/site.css" />
{ld}
</head>
<body data-page="{page_key}" data-lang="{L["lang"]}">
<header class="top"><a class="brand" href="{home_path(L)}"><img src="/icon.png" alt="" width="32" height="32" /><span>ROOTS</span></a>
<nav class="langs">{lang_switch(alt_paths, L["lang"])}</nav></header>
<main class="page">
<h1>{e(h1)}</h1>
<p class="lead">{e(lead)}</p>
{store_buttons(L)}
{"".join(blocks)}
{store_buttons(L, "end")}
{section_help(L)}
</main>
<footer class="foot"><p>{e(L["name"])} · {e(u["updated"])}</p>
<p><a href="{LEGAL}/privacy-policy.html">{e(u["privacy"])}</a> · <a href="{LEGAL}/terms.html">{e(u["terms"])}</a> · <a href="{LEGAL}/support.html">{e(u["support"])}</a></p></footer>
<script src="/assets/site.js" defer></script>
</body>
</html>
'''


def write(rel, text):
    p = os.path.join(ROOT, rel.lstrip('/'))
    if p.endswith('/') or p.endswith(os.sep):
        p = os.path.join(p, 'index.html')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    return p


def build_intents():
    urls = []
    for key in INTENTS:
        alt = {L['lang']: intent_path(L, key) for L in LANGS}
        for L in LANGS:
            I = L['intents'][key]
            blocks = [f'<section class="split">{shot(L, I["shot"])}<div>' +
                      ''.join(f'<p>{e(p)}</p>' for p in I['body']) + '</div></section>']
            if key == 'smoking':
                blocks.append(section_smoking_facts(L))
            blocks += [section_how(L), section_plans(L)]
            faqs = I['faq'] + L['faq_shared'][:3]
            blocks.append(section_faq(L, faqs))
            blocks.append(section_habits(L, L['ui']['other'], exclude=key))
            blocks.append(section_topics(L))
            blocks.append(section_lists(L))
            path = alt[L['lang']]
            write(path, page(L, path, I['title'], I['meta'], I['h1'], I['lead'], blocks, alt,
                             [app_jsonld(L, path), faq_jsonld(faqs)], f'{L["lang"]}-{I["slug"]}'))
            urls.append((path, alt))
    return urls


def home_blocks(L):
    H = L['home']
    return [f'<section class="split">{shot(L, "3-garden-grows")}<div>' + ''.join(f'<p>{e(p)}</p>' for p in H['body']) + '</div></section>',
            section_habits(L, L['ui']['all_habits']), section_topics(L), section_lists(L), section_how(L), section_plans(L), section_faq(L, L['faq_shared'])]


def build_topics():
    urls = []
    for key in TOPICS:
        alt = {L['lang']: topic_path(L, key) for L in LANGS}
        for L in LANGS:
            I = TOPIC_TEXT[L['lang']][key]
            blocks = [f'<section class="split">{shot(L, I["shot"])}<div>' +
                      ''.join(f'<p>{e(p)}</p>' for p in I['body']) + '</div></section>']
            blocks += [section_how(L), section_plans(L)]
            faqs = I['faq'] + L['faq_shared'][:3]
            blocks.append(section_faq(L, faqs))
            blocks.append(section_habits(L, L['ui']['all_habits']))
            blocks.append(section_topics(L, exclude=key))
            blocks.append(section_lists(L))
            path = alt[L['lang']]
            write(path, page(L, path, I['title'], I['meta'], I['h1'], I['lead'], blocks, alt,
                             [app_jsonld(L, path), faq_jsonld(faqs)], f'{L["lang"]}-{I["slug"]}'))
            urls.append((path, alt))
    return urls


def build_homes():
    alt = {L['lang']: home_path(L) for L in LANGS}
    urls = []
    for L in LANGS[1:]:
        H = L['home']
        path = alt[L['lang']]
        write(path, page(L, path, H['title'], H['meta'], H['h1'], H['lead'], home_blocks(L), alt,
                         [app_jsonld(L, path), faq_jsonld(L['faq_shared'])], f'{L["lang"]}-home'))
        urls.append((path, alt))
    urls.append(('/', alt))
    return urls, alt


def build_en_home(alt):
    """Fills the marked blocks of the hand-made English home, keeping its store-jump script."""
    p = os.path.join(ROOT, 'index.html')
    s = open(p, encoding='utf-8').read()
    L = EN
    head = '\n'.join([
        f'<link rel="canonical" href="{SITE}/" />', alternates(alt),
        f'<meta name="twitter:card" content="summary" />',
        f'<script type="application/ld+json">{json.dumps(app_jsonld(L, "/"), ensure_ascii=False)}</script>',
        f'<script type="application/ld+json">{json.dumps(faq_jsonld(L["faq_shared"]), ensure_ascii=False)}</script>'])
    # The stylesheet sits here, not in <head>, so the store jump never waits for it.
    body = (f'<link rel="stylesheet" href="/assets/site.css" /><div class="more" id="about"><div class="page">'
            f'<h2>What is Roots?</h2><p class="lead">{e(L["home"]["lead"])}</p>' + ''.join(home_blocks(L)) +
            section_help(L) + f'<p class="muted small langline">{lang_switch(alt, "en")}</p></div></div>')
    for tag, content in (('HEAD', head), ('CONTENT', body)):
        s, n = re.subn(rf'<!--{tag}-START-->.*?<!--{tag}-END-->', f'<!--{tag}-START-->\n{content}\n<!--{tag}-END-->', s, flags=re.S)
        assert n == 1, tag
    open(p, 'w', encoding='utf-8', newline='\n').write(s)


def build_alternatives():
    L, A = EN, EN['alternatives']
    path = f'/{A["slug"]}/'
    pts = ''.join(f'<li><h3>{e(t)}</h3><p>{e(d)}</p></li>' for t, d in A['points'])
    blocks = [f'<section><ul class="cards">{pts}</ul></section>', section_lists(L), section_plans(L),
              section_faq(L, L['faq_shared']), section_habits(L, L['ui']['all_habits'])]
    write(path, page(L, path, A['title'], A['meta'], A['h1'], A['lead'], blocks, {'en': path},
                     [app_jsonld(L, path), faq_jsonld(L['faq_shared'])], 'en-alternatives'))
    return [(path, {'en': path})]


def build_lists():
    urls = []
    for key in LIST_ORDER:
        alt = {L['lang']: list_path(L, key) for L in LANGS}
        for L in LANGS:
            D, apps, disclosure = list_data(L, key)
            U = LIST_UI[L['lang']]
            path = alt[L['lang']]
            rows = ''.join(f'<tr><td><a href="#app-{i + 1}">{e(a["name"])}</a></td><td>{e(a["best"])}</td><td>{e(a["stores"])}</td><td>{e(a["price"])}</td></tr>'
                           for i, a in enumerate(apps))
            table = (f'<section><h2>{e(U["glance"])}</h2><div class="tablewrap"><table class="picks"><thead><tr><th>{e(U["app"])}</th><th>{e(U["best"])}</th>'
                     f'<th>{e(U["runs"])}</th><th>{e(U["price"])}</th></tr></thead><tbody>{rows}</tbody></table></div></section>')
            cards = ''
            for i, a in enumerate(apps):
                links = ' · '.join(f'<a href="{e(u)}" rel="noopener">{e(t)}</a>' for t, u in a['links'])
                cards += (f'<section class="app{" ours" if a.get("roots") else ""}" id="app-{i + 1}"><h2>{i + 1}. {e(a["name"])}</h2>'
                          f'<p class="best"><b>{e(U["best"])}:</b> {e(a["best"])}</p><p>{e(a["text"])}</p>'
                          f'<p class="muted small"><b>{e(U["runs"])}:</b> {e(a["stores"])} · <b>{e(U["price"])}:</b> {e(a["price"])}</p>'
                          f'<p class="small">{links}</p></section>')
            choose = ''.join(f'<li>{e(x)}</li>' for x in D['choose'])
            blocks = [f'<p class="muted small disclose">{e(disclosure)}</p>', table, cards,
                      f'<section><h2>{e(U["choose"])}</h2><ul class="bullets">{choose}</ul></section>',
                      section_faq(L, D['faq']), section_lists(L, exclude=key), section_habits(L, L['ui']['all_habits'])]
            item_list = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': D['h1'],
                         'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': a['name'], 'url': a['links'][0][1]}
                                             for i, a in enumerate(apps)]}
            write(path, page(L, path, D['title'], D['meta'], D['h1'], D['lead'], blocks, alt,
                             [app_jsonld(L, path), item_list, faq_jsonld(D['faq'])], f'{L["lang"]}-{D["slug"]}'))
            urls.append((path, alt))
    return urls


def build_sitemap(urls):
    seen, items = set(), []
    for path, alt in urls:
        if path in seen:
            continue
        seen.add(path)
        links = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{abs_url(p)}"/>' for l, p in alt.items())
        if len(alt) > 1:
            links += f'<xhtml:link rel="alternate" hreflang="x-default" href="{abs_url(alt["en"])}"/>'
        items.append(f'<url><loc>{abs_url(path)}</loc><lastmod>{TODAY}</lastmod>{links}</url>')
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + '\n'.join(items) + '\n</urlset>\n')
    write('/sitemap.xml', xml)
    return [abs_url(p) for p in seen]


def build_llms():
    L = EN
    lines = ['# Roots: Quit Bad Habits & Grow', '',
             '> ' + L['home']['lead'], '',
             'Roots is a free mobile app (iPhone, iPad, Android) for quitting a habit. Each habit is a plant that grows from a seed (day 0) to a sprout (1 day), a sapling (7 days), a tree (30 days) and an ancient tree (90 days); a slip sends it back to a seed. All clean days together grow a garden with ten stages that are never lost.',
             '', '## Facts', '',
             '- Free forever for one habit, no ads. Roots Pro (optional monthly or yearly subscription): up to four habits, every daily card including missed days, trigger insights, unlimited duels up to 30 days, custom emoji, pine, cherry and bonsai trees. Every account gets 7 days of Pro as a gift, once, with nothing to buy or cancel.',
             '- Features: live streak timer per habit, money saved, a new card for every clean day, milestones at 1, 3, 7, 14, 30, 90, 180 and 365 days, four badges, 90-second guided breathing for cravings ("I\'m resisting"), trigger question after a slip with a top-trigger insight, friends, duels on the same habit (3, 7, 14 or 30 days), a small daily challenge in the garden, reminders that never arrive at night.',
             '- Habits built in: smoking, vaping, alcohol, porn, social media, junk food, gambling, gaming; any other habit can be named by the user.',
             '- Languages: English, German, French, Spanish.',
             '- Not a blocker, not a calorie counter, not a medical treatment.',
             f'- App Store: {IOS_URL}', f'- Google Play: {PLAY_URL}',
             '', '## Pages', '',
             f'- [Roots home]({SITE}/)']
    for k in INTENTS:
        I = L['intents'][k]
        lines.append(f'- [{I["short"]} with Roots]({abs_url(intent_path(L, k))}): {I["meta"]}')
    for k in TOPICS:
        T = TOPIC_TEXT['en'][k]
        lines.append(f'- [{T["short"]}]({abs_url(topic_path(L, k))}): {T["meta"]}')
    lines.append(f'- [Roots compared with other quit apps]({SITE}/alternatives/)')
    for k in LIST_ORDER:
        lines.append(f'- [{LISTS[k]["h1"]}]({abs_url(list_path(L, k))}): {LISTS[k]["meta"]}')
    for X in LANGS[1:]:
        lines.append(f'- [{X["lang_name"]}]({abs_url(home_path(X))})')
    write('/llms.txt', '\n'.join(lines) + '\n')


def build_shots():
    from PIL import Image
    out = os.path.join(ROOT, 'assets', 'shots')
    os.makedirs(out, exist_ok=True)
    names = {I['shot'] for L in LANGS for I in L['intents'].values()} | {'3-garden-grows'} | {TOPIC_TEXT['en'][k]['shot'] for k in TOPICS}
    for L in LANGS:
        # The app has no Romanian screenshots (nor a Romanian UI): Romanian pages show the English ones.
        src_dir = os.path.join(SHOTS_SRC, 'ios67') if L['lang'] in ('en', 'ro') else os.path.join(SHOTS_SRC, L['lang'], 'ios67')
        for n in sorted(names):
            dst = os.path.join(out, f'{L["lang"]}-{n}.webp')
            if os.path.exists(dst):
                continue
            im = Image.open(os.path.join(src_dir, n + '.png')).convert('RGB')
            im = im.resize((560, round(im.height * 560 / im.width)), Image.LANCZOS)
            im.save(dst, 'WEBP', quality=78, method=6)


if __name__ == '__main__':
    build_shots()
    urls = build_intents() + build_topics()
    hurls, alt = build_homes()
    build_en_home(alt)
    urls += hurls + build_alternatives() + build_lists()
    all_urls = build_sitemap(urls)
    build_llms()
    open(os.path.join(HERE, 'urls.txt'), 'w').write('\n'.join(sorted(all_urls)) + '\n')
    # Plain-text sitemap too: Search Console accepts it, and it is a fallback when the XML one is slow to fetch.
    write('/sitemap.txt', '\n'.join(sorted(all_urls)) + '\n')
    print(len(all_urls), 'urls')
