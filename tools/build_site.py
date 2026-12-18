#!/usr/bin/env python3
"""Generator strony Firewisp Studio (statyczny, bez zależności poza PIL).

Źródła:  src/products.json  JEDYNE źródło danych o produktach (statusy, linki, opisy, grafiki)
         src/site.json      adres strony, GoatCounter, publiczny klucz Supabase
         src/index.html, src/beta.html, src/privacy.html, src/feedback.html
                            szablony dwujęzyczne (data-l) ze znacznikami <!--@nazwa-->
         tools/parts.py     części składane z katalogu (karty, przyciski, formularz, nagłówek, stopka)
         tools/core.py      wycinanie języka, ścieżki, obrazki OG, press kity
Wyniki:  index.html · pl/index.html · beta/ · pl/beta/ · <slug>/ · pl/<slug>/ · privacy/ · pl/prywatnosc/
         feedback/ · pl/opinia/ (noindex) · 404.html · sitemap.xml · robots.txt · assets/og/*.jpg · press/*.zip

Uruchomienie: python3 tools/build_site.py   (z katalogu repo)
Budowanie zatrzymuje się na błędzie katalogu albo złym linku. Opis pól: docs/STRONA-OBSLUGA.md
"""
from __future__ import annotations
import json, re, sys, html as H
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import ROOT, LANGS, strip_lang, rebase, build_og, build_press
import parts as P

CFG = json.loads((ROOT / 'src/site.json').read_text(encoding='utf-8'))
SITE_URL = CFG['site_url']
ANALYTICS_JS = '<script data-goatcounter="%s" async src="https://gc.zgo.at/count.js"></script>' % CFG['goatcounter']
# na "/" pierwsza wizyta z polską przeglądarką idzie do /pl/ (z zachowaniem parametrów kampanii)
REDIRECT_JS = ("<script>(function(){try{if(location.search.indexOf('lang=')>=0||sessionStorage.getItem('fw-lang-chosen'))return;"
               "var s=localStorage.getItem('fw-lang');var pl=s?s==='pl':(navigator.language||'').toLowerCase().indexOf('pl')===0;"
               "if(pl)location.replace('pl/'+location.search+location.hash);}catch(e){}})();</script>")
t = P.t

# ───────────────────────── head, wspólne ─────────────────────────
def head(lang, root, title, desc, path_en, path_pl, og_image, icon='assets/icon-firewisp.webp', css=('site.css',), extra='', noindex=False, redirect=False):
    me = path_en if lang == 'en' else path_pl
    seo = [] if noindex else [
        f'<link rel="canonical" href="{SITE_URL}/{me}">',
        f'<link rel="alternate" hreflang="en" href="{SITE_URL}/{path_en}">',
        f'<link rel="alternate" hreflang="pl" href="{SITE_URL}/{path_pl}">',
        f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}/{path_en}">']
    lines = [
        '<meta charset="utf-8">',
        (REDIRECT_JS if redirect else '') + "<script>try{localStorage.setItem('fw-lang','%s');}catch(e){}</script>" % lang,
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f'<title>{H.escape(title)}</title>',
        f'<meta name="description" content="{H.escape(desc)}">',
        '<meta name="robots" content="noindex">' if noindex else '',
        *seo,
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="Firewisp Studio">',
        f'<meta property="og:title" content="{H.escape(title)}">',
        f'<meta property="og:description" content="{H.escape(desc)}">',
        f'<meta property="og:url" content="{SITE_URL}/{me}">',
        f'<meta property="og:image" content="{SITE_URL}/{og_image}">',
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{H.escape(title)}">',
        '<meta property="og:locale" content="%s"><meta property="og:locale:alternate" content="%s">' % (('en_US', 'pl_PL') if lang == 'en' else ('pl_PL', 'en_US')),
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{H.escape(title)}">',
        f'<meta name="twitter:description" content="{H.escape(desc)}">',
        f'<meta name="twitter:image" content="{SITE_URL}/{og_image}">',
        '<meta name="theme-color" content="#07131B">',
        f'<link rel="icon" href="{root}{icon}" type="image/webp">',
        f'<link rel="apple-touch-icon" href="{root}assets/apple-touch-icon.png">',
        f'<link rel="preload" href="{root}assets/fonts/manrope-latin.woff2" as="font" type="font/woff2" crossorigin>',
        f'<link rel="preload" href="{root}assets/fonts/fraunces-latin.woff2" as="font" type="font/woff2" crossorigin>',
        extra,
        *[f'<link rel="stylesheet" href="{root}assets/{c}">' for c in css],
        ANALYTICS_JS,
    ]
    return '\n'.join(x for x in lines if x)

def jsonld(obj): return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '</script>'
ORG = {'@type': 'Organization', 'name': 'Firewisp Studio', 'url': SITE_URL + '/', 'logo': SITE_URL + '/assets/icon-firewisp-512.webp', 'email': CFG['contact']}

def fill(doc: str, parts: dict) -> str:
    for k, v in parts.items():
        tag = f'<!--@{k}-->'
        if tag not in doc: raise SystemExit(f'brak znacznika {tag} w szablonie')
        doc = doc.replace(tag, v)
    left = re.findall(r'<!--@[\w-]+-->', doc)
    if left: raise SystemExit(f'niewypełnione znaczniki: {left}')
    return doc

def page(master: str, lang: str, root: str, home: str, parts: dict) -> str:
    """Szablon dwujęzyczny → strona w jednym języku: wycina drugi język, poprawia ścieżki, wstawia części.
    W szablonie `~/coś/` znaczy „strona główna w bieżącym języku + coś/”."""
    doc = rebase(strip_lang(master, lang), root)
    doc = doc.replace('<html lang="en">', f'<html lang="{lang}">')
    doc = doc.replace('href="~/privacy/"', 'href="%s%s"' % (home, 'privacy/' if lang == 'en' else 'prywatnosc/'))
    doc = re.sub(r'href="~/([^"]*)"', lambda m: 'href="%s"' % P.href(home, m.group(1)), doc)
    return fill(doc, parts)

def write(rel: str, doc: str):
    out = ROOT / rel; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(doc, encoding='utf-8')

def open_count_text(products, lang):
    """Tekst nad nagłówkiem: liczba wynika z katalogu, nie jest wpisana ręcznie."""
    n = P.count_open(products)
    if lang == 'en':
        return ('Testing is open · %d open beta%s' % (n, '' if n == 1 else 's')) if n else 'Sign up for upcoming tests'
    if not n: return 'Trwają zapisy na kolejne testy'
    word = 'otwarta beta' if n == 1 else ('otwarte bety' if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else 'otwartych bet')
    return 'Trwają zapisy do testów · %d %s' % (n, word)

# ───────────────────────── strona główna ─────────────────────────
def build_index(master: str, products):
    for lang in LANGS:
        root = '' if lang == 'en' else '../'; home = ''
        title = 'Firewisp Studio — indie games and apps, open beta tests' if lang == 'en' else 'Firewisp Studio — niezależne gry i aplikacje, otwarte testy beta'
        names = ', '.join(p['name'].split(':')[0] for p in products if P.open_betas(p))
        desc = (f'Small indie games and useful apps from Poland. Play before launch: open iPhone betas of {names}. Or play in your browser with no install and no ads.' if lang == 'en'
                else f'Małe niezależne gry i przydatne aplikacje z Polski. Zagraj przed premierą: otwarte bety na iPhone’a ({names}). Albo graj w przeglądarce, bez instalacji i bez reklam.')
        ld = jsonld({'@context': 'https://schema.org', '@graph': [ORG, {'@type': 'WebSite', 'name': 'Firewisp Studio', 'url': SITE_URL + '/', 'inLanguage': ['en', 'pl']}]})
        extra = f'<link rel="preload" href="{root}assets/hero-bg-dim-1280.webp" as="image" fetchpriority="high" imagesrcset="{root}assets/hero-bg-dim-768.webp 768w, {root}assets/hero-bg-dim-1280.webp 1280w, {root}assets/hero-bg-dim-1920.webp 1920w" imagesizes="100vw">\n' + ld
        parts = {
            'head': head(lang, root, title, desc, '', 'pl/', 'assets/og.jpg', extra=extra, redirect=(lang == 'en')),
            'sprite': P.SPRITE,
            'header': P.header(lang, home, root, '../' if lang == 'pl' else 'pl/', on_home=True, cta_href='beta/#join'),
            'open-count': open_count_text(products, lang),
            'carousel': P.carousel(products, lang, home, root),
            'testing': P.testing_cards(products, lang, home, root, 'home_testing'),
            'web': P.web_cards(products, lang, home, root),
            'store': P.store_cards(products, lang, home, root),
            'catalog': P.catalog(products, lang, home, root),
            'upcoming': P.upcoming_cards(products, lang, home, root),
            'form': P.form(products, lang, home, root, 'home'),
            'footer': P.footer(products, lang, home, root, CFG['contact']),
            'sticky': P.sticky(P.NAV[lang][4], 'beta/#join', P.ev('hero_beta_click', '', '', 'sticky')),
            'scripts': P.scripts(CFG, lang, home, root, products),
        }
        write('index.html' if lang == 'en' else 'pl/index.html', page(master, lang, root, home, parts))
        print('index', lang)

# ───────────────────────── strona testerów ─────────────────────────
def build_beta(master: str, products):
    for lang in LANGS:
        root = '../' if lang == 'en' else '../../'; home = '../'
        title = 'Join the Firewisp crew — test games and apps before launch' if lang == 'en' else 'Dołącz do ekipy Firewisp — testuj gry i aplikacje przed premierą'
        desc = ('Test new indie games and apps before launch. Free, no experience needed: open TestFlight betas on iPhone and Google Play tests on Android.' if lang == 'en'
                else 'Testuj nowe gry i aplikacje przed premierą. Bezpłatnie i bez doświadczenia: otwarte bety w TestFlight na iPhone’a i testy w Google Play na Androida.')
        faq = re.findall(r'<summary>(.*?)</summary>\s*<div class="a">(.*?)</div>', strip_lang(master, lang), flags=re.S)
        clean = lambda x: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', x)).strip()
        ld = jsonld({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': clean(q), 'acceptedAnswer': {'@type': 'Answer', 'text': clean(a)}} for q, a in faq]})
        parts = {
            'head': head(lang, root, title, desc, 'beta/', 'pl/beta/', 'assets/og-beta.jpg' if lang == 'en' else 'assets/og-beta-pl.jpg', extra=ld),
            'sprite': P.SPRITE,
            'header': P.header(lang, home, root, '../pl/beta/' if lang == 'en' else '../../beta/', cta_href='#join'),
            'open-count': open_count_text(products, lang),
            'testing': P.testing_cards(products, lang, home, root, 'beta_page', video=False),
            'form': P.form(products, lang, home, root, 'beta_page'),
            'footer': P.footer(products, lang, home, root, CFG['contact']),
            'sticky': P.sticky(P.NAV[lang][4], '#join', P.ev('hero_beta_click', '', '', 'sticky')),
            'scripts': P.scripts(CFG, lang, home, root, products),
        }
        write('beta/index.html' if lang == 'en' else 'pl/beta/index.html', page(master, lang, root, home, parts))
        print('beta', lang)

# ───────────────────────── prywatność, ankieta ─────────────────────────
def build_doc(master: str, products, kind: str):
    paths = {'privacy': ('privacy/', 'pl/prywatnosc/'), 'feedback': ('feedback/', 'pl/opinia/')}[kind]
    titles = {'privacy': ('Privacy — Firewisp Studio', 'Prywatność — Firewisp Studio'), 'feedback': ('Beta feedback — Firewisp Studio', 'Opinia o becie — Firewisp Studio')}[kind]
    descs = {'privacy': ('What the Firewisp Studio website and its tester list store, why, and how to have it deleted.', 'Co zapisuje strona Firewisp Studio i lista testerów, po co, i jak to usunąć.'),
             'feedback': ('A short survey for Firewisp Studio beta testers.', 'Krótka ankieta dla testerów bety Firewisp Studio.')}[kind]
    for i, lang in enumerate(LANGS):
        root = '../' if lang == 'en' else '../../'; home = '../'
        other = ('../' + paths[1]) if lang == 'en' else ('../../' + paths[0])
        parts = {
            'head': head(lang, root, titles[i], descs[i], paths[0], paths[1], 'assets/og.jpg', noindex=(kind == 'feedback')),
            'sprite': P.SPRITE,
            'header': P.header(lang, home, root, other),
            'footer': P.footer(products, lang, home, root, CFG['contact']),
            'scripts': P.scripts(CFG, lang, home, root, products if kind == 'feedback' else None),
        }
        write(paths[i] + 'index.html', page(master, lang, root, home, parts))
    if kind == 'privacy':
        write('privacy.html', '<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=privacy/"><link rel="canonical" href="%s/privacy/"><title>Privacy — Firewisp Studio</title><a href="privacy/">Privacy</a>' % SITE_URL)
    print(kind)

# ───────────────────────── strony produktów ─────────────────────────
PX = {
 'en': dict(crumb='← Firewisp Studio', gallery='See it in action', feats='What you do', avail='Platforms and availability', test='Testing', more='More from the studio',
            press='Press kit', press_d='Icon, screenshots and a short description, in one zip.', dl='Download', trailer='Game trailer', all='All beta tests',
            policy='Privacy policy of the app', policy_web='Privacy (browser version)'),
 'pl': dict(crumb='← Firewisp Studio', gallery='Zobacz w akcji', feats='Co tu robisz', avail='Platformy i dostępność', test='Testy', more='Więcej ze studia',
            press='Materiały prasowe', press_d='Ikona, zrzuty i krótki opis w jednym zipie.', dl='Pobierz', trailer='Zwiastun gry', all='Wszystkie testy beta',
            policy='Polityka prywatności aplikacji', policy_web='Prywatność (wersja w przeglądarce)'),
}

def test_block(p, lang, home):
    """Sekcja testów na stronie produktu: tekst wynika ze statusu platformy."""
    L = lang == 'pl'; r = P.recruiting(p); name = H.escape(p['name'].split(':')[0]); T = P.TXT[lang]; out = []; s_ = p['slug']
    for k, s in r:
        pn = P.pname(k, lang); lim = P.plat(p, k).get('limit')
        if s == 'open_beta' and k == 'ios':
            txt = (f'Beta {name} na iPhone’a jest otwarta. Zainstaluj darmową aplikację TestFlight od Apple, otwórz zaproszenie na iPhonie i wybierz „Zainstaluj”. Zakupy w becie są testowe, nic nie płacisz.' if L
                   else f'The {name} beta for iPhone is open. Install Apple’s free TestFlight app, open the invitation on your iPhone and tap “Install”. Purchases in the beta are test transactions; you are not charged.')
            if lim: txt += (f' Limit bety: {lim} testerów.' if L else f' Beta limit: {lim} testers.')
            a = dict(label=T['join'], href=P.join_url(p, k), ev=P.ev('testflight_click', s_, k, 'product_test'), ext=True)
        elif s == 'open_beta':
            txt = f'Test {name} na Androida jest otwarty w Google Play.' if L else f'The {name} Android test is open on Google Play.'
            a = dict(label=T['join'], href=P.join_url(p, k), ev=P.ev('google_play_click', s_, k, 'product_test'), ext=True)
        elif s == 'closed_beta':
            g = k == 'android'
            txt = ((f'{name} na {pn}a jest w teście zamkniętym. Zostaw adres' + (' swojego konta Google' if g else '') + ', a dopiszę Cię do listy testerów i wyślę link.') if L
                   else (f'{name} for {pn} is in a closed test. Leave the e-mail' + (' of your Google account' if g else '') + ' and I’ll add you to the tester list and send the link.'))
            a = dict(label=T['signup'], href=P.signup_href(home, s_, k), ev=P.ev('beta_cta_click', s_, k, 'product_test'))
        else:
            txt = (f'Test {name} na {pn}a ruszy wkrótce. Zostaw adres, a dostaniesz zaproszenie, gdy tylko będzie gotowy.' if L
                   else f'The {name} test for {pn} starts soon. Leave your e-mail and you’ll get an invitation as soon as it’s ready.')
            a = dict(label=T['notify'], href=P.signup_href(home, s_, k), ev=P.ev('beta_cta_click', s_, k, 'product_test'))
        out.append(f'<div class="tblock"><p>{txt}</p>{P.btn(a, primary=(s == "open_beta"), small=True)}</div>')
    if not out: return ''
    if any(k == 'ios' and s == 'open_beta' for k, s in r):
        fb = 'Uwagi wysyłasz prosto z TestFlight (zrzut ekranu → „Wyślij opinię o wersji beta”) albo mailem na ' if L else 'Send feedback straight from TestFlight (take a screenshot → “Share Beta Feedback”) or by e-mail to '
    else:
        fb = 'Uwagi możesz wysłać mailem na ' if L else 'You can send feedback by e-mail to '
    c = CFG['contact']
    out.append(f'<p class="meta-note">{fb}<a class="link" href="mailto:{c}">{c}</a>. <a class="link" href="{home}beta/">{PX[lang]["all"]}</a></p>')
    return ''.join(out)

def avail_rows(p, lang, home, root):
    """Wiersz na każdą platformę: status i właściwy przycisk."""
    T = P.TXT[lang]; rows = []; slug = p['slug']
    for k in P.PLATS:
        s = P.st(p, k)
        if not s: continue
        cls, label = P.status_label(p, k, lang)
        if s == 'open_beta': a = dict(label=T['join'], href=P.join_url(p, k), ev=P.ev('testflight_click' if k == 'ios' else 'google_play_click', slug, k, 'product_avail'), ext=True)
        elif s == 'released': a = dict(label='App Store' if k == 'ios' else 'Google Play', href=P.store_url(p, k), ev=P.ev('app_store_click' if k == 'ios' else 'google_play_click', slug, k, 'product_avail'), ext=True)
        elif k == 'web': a = dict(label=T['proto'] if s == 'prototype' else (T['play_now'] if p['type'] == 'game' else T['open_web']), href=root + P.plat(p, k)['url'], ev=P.ev('web_game_click', slug, 'web', 'product_avail'))
        elif s == 'closed_beta': a = dict(label=T['signup'], href=P.signup_href(home, slug, k), ev=P.ev('beta_cta_click', slug, k, 'product_avail'))
        elif s == 'soon': a = dict(label=T['notify'], href=P.signup_href(home, slug, k), ev=P.ev('beta_cta_click', slug, k, 'product_avail'))
        else: a = dict(label=T['notify'], href=P.signup_href(home, slug, k, 'launch'), ev=P.ev('launch_cta_click', slug, k, 'product_avail'))
        rows.append(f'<div class="fact arow"><dt>{P.pname(k, lang)}</dt><dd><span class="tag {cls}">{label.split(": ")[-1]}</span>{P.link(a)}</dd></div>')
    return ''.join(rows)

def product_html(p: dict, lang: str, products: list) -> str:
    root = '../' if lang == 'en' else '../../'; home = '../'
    slug = p['slug']; name = p['name']; X = PX[lang]
    other = f'../pl/{slug}/' if lang == 'en' else f'../../{slug}/'
    path_en, path_pl = f'{slug}/', f'pl/{slug}/'
    og = 'assets/og/%s%s.jpg' % (slug, '' if lang == 'en' else '-pl')
    title = f'{name} — {t(p["genre"], lang)} · Firewisp Studio'
    desc = t(p['tagline'], lang) + ' ' + P.badge(p, lang)[1] + '.'
    acts = P.actions(p, lang, home, root, 'product_hero'); la = P.launch_action(p, lang, home, 'product_hero')
    hero_btns = ''.join(P.btn(a, primary=(i == 0)) for i, a in enumerate(acts[:2]))
    extra_links = ''.join(P.link(a) for a in acts[2:3]) + (P.link(la) if la and len(acts) < 3 else '')
    note = t(p['note'], lang) if p.get('note') else ''
    shots = ''.join('<figure class="shot"><img src="%s%s" width="%s" height="%s" alt="%s" loading="lazy" decoding="async"></figure>' % (root, s['src'], s['w'], s['h'], H.escape(t(s['alt'], lang))) for s in p['shots'])
    feats = ''.join(f'<li><strong>{t(f["t"], lang)}</strong><span>{t(f["d"], lang)}</span></li>' for f in p['features'])
    facts = ''.join(f'<div class="fact"><dt>{t(f["k"], lang)}</dt><dd>{t(f["v"], lang)}</dd></div>' for f in p['facts'])
    policy = p.get('privacy')
    policy_html = ('<a class="link" href="%s" rel="noopener">%s</a>' % (policy, X['policy']) if policy
                   else '<a class="link" href="%s%s">%s</a>' % (home, 'privacy/' if lang == 'en' else 'prywatnosc/', X['policy_web']))
    others = ''.join('<a class="mini" href="%s%s/" style="--c: %s"><img src="%s%s" width="44" height="44" alt="" loading="lazy" decoding="async"><span><b>%s</b><small>%s</small></span></a>'
                     % (home, q['slug'], q['color'], root, q['icon'], H.escape(q['name']), P.kind(q, lang)) for q in products if q['slug'] != slug)
    hero_art = '<img src="%s%s" width="%s" height="%s" alt="" fetchpriority="high" decoding="async">' % (root, p['hero'], p['hero_w'], p['hero_h'])
    tr = p.get('trailer'); lp = p.get('loop'); gallery_video = ''
    if tr:    # zwiastun w miejscu zrzutu: ładuje się i rusza (wyciszony) dopiero w kadrze, dźwięk z paska odtwarzacza
        hero_art = ('<video class="loop" src="%s%s" poster="%s%s" width="%s" height="%s" muted loop playsinline controls preload="none" aria-label="%s"></video>'
                    % (root, t(tr['src'], lang), root, tr['poster'], tr['w'], tr['h'], X['trailer']))
    elif lp:  # krótka pętla prawdziwej rozgrywki jako pierwszy kafel galerii
        gallery_video = ('<figure class="shot shot-video"><video class="loop" muted loop playsinline preload="none" poster="%s%s" width="%s" height="%s" aria-label="%s">'
                         '<source src="%s%s" type="video/webm"><source src="%s%s" type="video/mp4"></video></figure>'
                         % (root, lp['poster'], lp['w'], lp['h'], H.escape(t(lp['label'], lang)), root, lp['webm'], root, lp['mp4']))
    tb = test_block(p, lang, home)
    os_ = [{'ios': 'iOS', 'android': 'Android', 'web': 'Web'}[k] for k in P.PLATS if P.st(p, k) and P.st(p, k) != 'planned']
    ld = {'@context': 'https://schema.org', '@type': 'VideoGame' if p['type'] == 'game' else 'MobileApplication', 'name': name, 'description': t(p['tagline'], lang),
          'url': '%s/%s' % (SITE_URL, path_en if lang == 'en' else path_pl), 'image': f'{SITE_URL}/{og}',
          'operatingSystem': ', '.join(os_), 'applicationCategory': 'GameApplication' if p['type'] == 'game' else 'UtilitiesApplication', 'inLanguage': lang,
          'author': ORG, 'publisher': ORG}
    if p['type'] == 'game': ld['gamePlatform'] = os_; ld['genre'] = t(p['genre'], 'en')
    urls = [P.store_url(p, k) for k in P.released(p)]
    if urls: ld['installUrl'] = urls[0]
    smart = ('<meta name="apple-itunes-app" content="app-id=%s">\n' % p['app_store_id']) if p.get('app_store_id') else ''
    hd = head(lang, root, title, desc, path_en, path_pl, og, icon=p['icon'], css=('site.css', 'product.css'), extra=smart + jsonld(ld))
    first = acts[0]
    body = [
        '<!doctype html>', f'<html lang="{lang}">', '<head>', hd, '</head>',
        f'<body class="product" style="--c: {p["color"]}">', P.SPRITE, P.header(lang, home, root, other), '<main id="main">',
        '  <section class="p-hero container">', '    <div class="p-copy">',
        f'      <a class="crumb" href="{home}">{X["crumb"]}</a>',
        f'      <div class="status">{P.status_tags(p, lang)}</div>',
        f'      <h1>{H.escape(name)}</h1>',
        f'      <p class="lead">{t(p["tagline"], lang)}</p>',
        f'      <div class="cta" id="p-cta">{hero_btns}</div>',
        f'      <p class="cta-links">{extra_links}</p>' if extra_links else '',
        f'      <p class="desc">{t(p["intro"], lang)}</p>',
        f'      <p class="meta-note">{note}</p>' if note else '',
        '    </div>', f'    <div class="p-art">{hero_art}</div>', '  </section>',
        '  <section class="section container" id="gallery">',
        f'    <div class="section-head"><div class="title"><h2>{X["gallery"]}</h2></div></div>',
        '    <div class="shots%s">%s%s</div>' % (' shots-wide' if p.get('landscape') else '', gallery_video, shots), '  </section>',
        '  <section class="section container p-grid">', '    <div>',
        f'      <div class="section-head"><div class="title"><h2>{X["feats"]}</h2></div></div>',
        f'      <ul class="feats">{feats}</ul>', '    </div>', '    <aside>',
        f'      <div class="section-head"><div class="title"><h2>{X["avail"]}</h2></div></div>',
        f'      <dl class="facts">{avail_rows(p, lang, home, root)}{facts}</dl>',
        f'      <p class="meta-note">{policy_html}</p>',
        f'      <div class="tbox" id="test"><h3>{X["test"]}</h3>{tb}</div>' if tb else '',
        '      <div class="press">', f'        <h3>{X["press"]}</h3>', f'        <p class="desc">{X["press_d"]}</p>',
        '        <a class="btn btn-sm" href="%spress/%s-press-kit.zip" download%s><svg class="ico" aria-hidden="true"><use href="#i-down"/></svg> %s (zip)</a>' % (root, slug, P.ev('press_click', slug), X['dl']),
        '      </div>', '    </aside>', '  </section>',
        '  <section class="section container">',
        '    <div class="section-head"><div class="title"><h2>%s</h2></div><a class="view-all" href="%sbeta/">%s <svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg></a></div>' % (X['more'], home, X['all']),
        f'    <div class="minis">{others}</div>', '  </section>', '</main>',
        P.footer(products, lang, home, root, CFG['contact']),
        P.sticky(first['label'], first['href'], first['ev'].replace('product_hero', 'sticky'), stop='#p-cta'),
        P.scripts(CFG, lang, home, root), '</body>', '</html>', '']
    return '\n'.join(x for x in body if x is not None and x != '') + '\n'

def build_products(products: list):
    for p in products:
        for lang in LANGS:
            write(f'{p["slug"]}/index.html' if lang == 'en' else f'pl/{p["slug"]}/index.html', product_html(p, lang, products))
        print('product', p['slug'])

# ───────────────────────── sitemap, 404 ─────────────────────────
def build_sitemap(products: list):
    pairs = [('', 'pl/'), ('beta/', 'pl/beta/'), ('privacy/', 'pl/prywatnosc/')] + [(f'{p["slug"]}/', f'pl/{p["slug"]}/') for p in products]
    plays = [P.plat(p, 'web')['url'] for p in products if P.web(p)]
    today = __import__('datetime').date.today().isoformat()
    rows = []
    for en, pl in pairs:
        alt = (f'<xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}/{en}"/><xhtml:link rel="alternate" hreflang="pl" href="{SITE_URL}/{pl}"/>'
               f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/{en}"/>')
        for u in (en, pl): rows.append(f'  <url><loc>{SITE_URL}/{u}</loc><lastmod>{today}</lastmod>{alt}</url>')
    rows += [f'  <url><loc>{SITE_URL}/{u}</loc><lastmod>{today}</lastmod></url>' for u in plays]
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + '\n'.join(rows) + '\n</urlset>\n')
    write('robots.txt', f'User-agent: *\nAllow: /\nDisallow: /src/\nDisallow: /tools/\nDisallow: /lab/\nDisallow: /docs/\nDisallow: /feedback/\nDisallow: /pl/opinia/\nSitemap: {SITE_URL}/sitemap.xml\n')
    print('sitemap', len(rows), 'urls')

def build_404():
    doc = '''<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Not found — Firewisp Studio</title><meta name="robots" content="noindex">
<link rel="icon" href="/assets/icon-firewisp.webp" type="image/webp"><link rel="stylesheet" href="/assets/site.css"><link rel="stylesheet" href="/assets/product.css">ANALYTICS</head>
<body class="product">
<main id="main" class="container nf">
  <p class="meta">404</p>
  <h1 data-l="en">That page wandered off into the bog.</h1><h1 data-l="pl">Ta strona odeszła w bagno.</h1>
  <p class="lead" data-l="en">The address doesn't exist, or the game moved. Try one of these.</p><p class="lead" data-l="pl">Taki adres nie istnieje albo gra się przeprowadziła. Spróbuj jednego z tych.</p>
  <div class="cta" data-l="en"><a class="btn btn-primary" href="/">Studio home</a><a class="btn" href="/beta/">Beta tests</a><a class="btn" href="/play/sushi-rush/">Sushi Rush</a><a class="btn" href="/play/bog-night/">Bog Night</a></div>
  <div class="cta" data-l="pl"><a class="btn btn-primary" href="/pl/">Strona studia</a><a class="btn" href="/pl/beta/">Testy beta</a><a class="btn" href="/play/sushi-rush/">Sushi Rush</a><a class="btn" href="/play/bog-night/">Bog Night</a></div>
</main>
<script>var inPl=location.pathname.indexOf('/pl/')===0,pl=inPl||(navigator.language||'').toLowerCase().indexOf('pl')===0;try{var s=localStorage.getItem('fw-lang');if(s&&!inPl)pl=(s==='pl');}catch(e){}document.documentElement.lang=pl?'pl':'en';document.querySelectorAll('[data-l]').forEach(function(el){el.toggleAttribute('data-l-active',el.dataset.l===(pl?'pl':'en'));});</script>
</body></html>'''.replace('ANALYTICS', ANALYTICS_JS)
    write('404.html', doc); print('404')

# ───────────────────────── kontrola katalogu i linków ─────────────────────────
STATUSES = ('released', 'open_beta', 'closed_beta', 'soon', 'dev', 'planned')
def validate(products):
    """Zatrzymuje budowanie, gdy status nie ma wymaganego adresu albo brakuje pliku."""
    errs = []
    for p in products:
        for k in P.PLATS:
            s = P.st(p, k); d = P.plat(p, k)
            if not s: continue
            if k == 'web':
                if s not in ('live', 'prototype'): errs.append(f'{p["slug"]}.web: nieznany status {s}')
                if not (ROOT / d.get('url', '_') / 'index.html').exists(): errs.append(f'{p["slug"]}.web: brak {d.get("url")}')
                continue
            if s not in STATUSES: errs.append(f'{p["slug"]}.{k}: nieznany status {s}')
            if s == 'open_beta' and not P.join_url(p, k): errs.append(f'{p["slug"]}.{k}: open_beta bez adresu testflight/play')
            if s == 'released' and not P.store_url(p, k): errs.append(f'{p["slug"]}.{k}: released bez adresu app_store/play')
        files = [p['icon'], p['thumb']['src'], p['hero'], p['og_art']] + [s['src'] for s in p['shots']] + ([p['card']] if p.get('card') else [])
        for f in files:
            if not (ROOT / f).exists(): errs.append(f'{p["slug"]}: brak pliku {f}')
    if errs: raise SystemExit('Błędy w src/products.json:\n  ' + '\n  '.join(errs))

def check_links(products):
    """Każdy lokalny href/src musi wskazywać istniejący plik; strony PL nie mogą prowadzić do angielskich stron (poza przełącznikiem języka)."""
    pages = ['index.html', 'pl/index.html', 'beta/index.html', 'pl/beta/index.html', 'privacy/index.html', 'pl/prywatnosc/index.html', 'feedback/index.html', 'pl/opinia/index.html']
    pages += [f'{d}{p["slug"]}/index.html' for p in products for d in ('', 'pl/')]
    bad = []; n = 0
    for rel in pages:
        doc = (ROOT / rel).read_text(encoding='utf-8'); base = (ROOT / rel).parent
        for m in re.finditer(r'<(\w+)\b([^>]*?)\b(href|src|poster)="([^"]+)"([^>]*)>', doc):
            tagname, before, attr, u, after = m.groups()
            if u.startswith(('http', 'mailto:', '#', 'data:', '//')): continue
            path = u.split('#')[0].split('?')[0]
            if not path: continue
            n += 1
            target = (base / path).resolve()
            if target.is_dir(): target = target / 'index.html'
            if not target.exists(): bad.append(f'{rel}: nie istnieje {u}'); continue
            if rel.startswith('pl/') and tagname == 'a' and 'data-set-lang' not in before + after:
                relt = target.relative_to(ROOT).as_posix()
                if relt.endswith('.html') and not relt.startswith(('pl/', 'play/')): bad.append(f'{rel}: link do wersji EN → {u}')
    if bad: raise SystemExit('Złe linki:\n  ' + '\n  '.join(bad))
    print('links ok:', n, 'links on', len(pages), 'pages')

def build_play_data(products):
    """assets/products.js: stan testów dla skryptu zaproszenia na stronach gier (assets/play-cta.js)."""
    out = {}
    for p in products:
        if not P.web(p): continue
        d = {'n': p['name'].split(':')[0]}
        for k in ('ios', 'android'):
            s = P.st(p, k)
            if not s: continue
            d[k] = {'s': s}
            u = P.join_url(p, k) if s == 'open_beta' else (P.store_url(p, k) if s == 'released' else None)
            if u: d[k]['url'] = u
        out[p['slug']] = d
    (ROOT / 'assets/products.js').write_text('/* generowane przez tools/build_site.py z src/products.json */\nwindow.FW_PRODUCTS = ' + json.dumps(out, ensure_ascii=False) + ';\n', encoding='utf-8')
    tag = 'assets/play-cta.js'
    for p in products:
        if not P.web(p): continue
        f = ROOT / P.web(p)['url'] / 'index.html'
        if tag not in f.read_text(encoding='utf-8'): sys.exit(f'{f}: brak skryptu {tag} (dodaj znacznik przed </body>)')
    print('play data', len(out))

def main():
    products = json.loads((ROOT / 'src/products.json').read_text(encoding='utf-8'))
    validate(products)
    src = lambda n: (ROOT / 'src' / n).read_text(encoding='utf-8')
    build_index(src('index.html'), products)
    build_beta(src('beta.html'), products)
    build_doc(src('privacy.html'), products, 'privacy')
    build_doc(src('feedback.html'), products, 'feedback')
    build_products(products)
    build_og(products)
    build_press(products)
    build_sitemap(products)
    build_404()
    build_play_data(products)
    check_links(products)

if __name__ == '__main__':
    main()
