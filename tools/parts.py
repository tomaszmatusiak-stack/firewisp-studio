"""Części strony Firewisp Studio składane z jednego katalogu (src/products.json).

Wszystko, co zależy od statusu produktu (znaczniki, przyciski, sekcje, liczba otwartych bet),
jest liczone tutaj. Zmiana statusu = zmiana jednego pola `platforms.<platforma>.status` w products.json.

Statusy platformy:
  released     wydane w sklepie (wymaga app_store / play)
  open_beta    otwarta beta z publicznym linkiem (wymaga testflight / play)
  closed_beta  test zamknięty: zapis przez formularz
  soon         test wkrótce: „Powiadom mnie”
  dev          w przygotowaniu: zapis na informację o premierze
  planned      w planie: zapis na informację o premierze
Sieć (web): live | prototype (wymaga url).
"""
from __future__ import annotations
import html as H, json

PLATS = ('ios', 'android', 'web')
RECRUIT = ('open_beta', 'closed_beta', 'soon')
PNAME = {'ios': 'iPhone', 'android': 'Android', 'web': {'en': 'Browser', 'pl': 'Przeglądarka'}}

def t(d, lang):
    if isinstance(d, dict): return d.get(lang) if d.get(lang) is not None else d.get('en', '')
    return d
def esc(s): return H.escape(str(s), quote=True)
def href(home, path=''): return (home + path) or './'
def pname(k, lang): return t(PNAME[k], lang)

# ───────────────────────── stan produktu ─────────────────────────
def plat(p, k): return (p.get('platforms') or {}).get(k) or {}
def st(p, k): return plat(p, k).get('status')
def recruiting(p):
    """[(platforma, status)] w kolejności: otwarta beta, test zamknięty, test wkrótce."""
    out = [(k, st(p, k)) for k in ('ios', 'android') if st(p, k) in RECRUIT]
    return sorted(out, key=lambda x: RECRUIT.index(x[1]))
def open_betas(p): return [k for k, s in recruiting(p) if s == 'open_beta']
def released(p): return [k for k in ('ios', 'android') if st(p, k) == 'released']
def web(p): return plat(p, 'web') if st(p, 'web') in ('live', 'prototype') else None
def in_dev(p): return not recruiting(p) and not released(p) and not web(p)
def join_url(p, k): return plat(p, k).get('testflight' if k == 'ios' else 'play')
def store_url(p, k): return plat(p, k).get('app_store' if k == 'ios' else 'play')
def count_open(products): return sum(1 for p in products if open_betas(p))

def cats(p):
    """Znaczniki do filtrów katalogu."""
    c = [p['type']]
    for k in PLATS:
        if st(p, k) and st(p, k) != 'planned': c.append(k)
    if open_betas(p): c.append('open')
    return c

TXT = {
 'en': {
  'open_beta': 'Open beta', 'looking': 'Looking for testers', 'test_soon': 'Test soon', 'play_now': 'Play now',
  'on_app_store': 'On the App Store', 'on_play': 'On Google Play', 'in_works': 'In the works',
  'join': 'Join the beta', 'join_k': 'Join the {k} beta', 'signup': 'Sign up for the test', 'signup_k': 'Sign up for the {k} test', 'notify': 'Notify me', 'notify_k': '{k}: notify me',
  'launch': 'Tell me when it launches', 'appstore': 'Download on the App Store', 'play_store': 'Get it on Google Play',
  'play_web': 'Play without installing', 'open_web': 'Open in the browser', 'proto': 'Try the web prototype', 'more': 'Learn more',
  's_released_ios': 'on the App Store', 's_released_android': 'on Google Play', 's_open_beta': 'open beta', 's_closed_beta': 'closed test',
  's_soon': 'test soon', 's_dev': 'in development', 's_planned': 'planned', 's_live': 'plays in the browser', 's_prototype': 'web prototype',
  'limit': 'limit: {n} testers', 'tf': 'TestFlight', 'gp_closed': 'closed test on Google Play', 'gp_soon': 'Google Play test soon',
  'game': 'Game', 'app': 'App',
 },
 'pl': {
  'open_beta': 'Otwarta beta', 'looking': 'Szukamy testerów', 'test_soon': 'Test wkrótce', 'play_now': 'Zagraj teraz',
  'on_app_store': 'Dostępne w App Store', 'on_play': 'Dostępne w Google Play', 'in_works': 'W przygotowaniu',
  'join': 'Dołącz do testów', 'join_k': 'Dołącz do testów ({k})', 'signup': 'Zapisz się do testów', 'signup_k': 'Zapisz się do testów ({k})', 'notify': 'Powiadom mnie', 'notify_k': '{k}: powiadom mnie',
  'launch': 'Daj znać o premierze', 'appstore': 'Pobierz z App Store', 'play_store': 'Pobierz z Google Play',
  'play_web': 'Zagraj bez instalacji', 'open_web': 'Otwórz w przeglądarce', 'proto': 'Wypróbuj prototyp web', 'more': 'Dowiedz się więcej',
  's_released_ios': 'w App Store', 's_released_android': 'w Google Play', 's_open_beta': 'otwarta beta', 's_closed_beta': 'test zamknięty',
  's_soon': 'test wkrótce', 's_dev': 'w przygotowaniu', 's_planned': 'w planie', 's_live': 'działa w przeglądarce', 's_prototype': 'prototyp web',
  'limit': 'limit: {n} testerów', 'tf': 'TestFlight', 'gp_closed': 'test zamknięty w Google Play', 'gp_soon': 'test w Google Play wkrótce',
  'game': 'Gra', 'app': 'Aplikacja',
 },
}

def badge(p, lang):
    """Jeden znacznik produktu na karcie: (klasa, tekst)."""
    T = TXT[lang]
    if open_betas(p): return 'live', T['open_beta']
    if released(p): return 'store', T['on_app_store'] if 'ios' in released(p) else T['on_play']
    w = web(p)
    if w and w['status'] == 'live': return 'live', T['play_now']
    r = recruiting(p)
    if r: return 'review', T['looking'] if r[0][1] == 'closed_beta' else T['test_soon']
    return 'soon', T['in_works']

def status_label(p, k, lang):
    """Znacznik statusu jednej platformy: (klasa, tekst)."""
    T = TXT[lang]; s = st(p, k)
    if k == 'web':
        return ('live' if s == 'live' else 'soon'), T['s_' + s].capitalize() if lang == 'en' else T['s_' + s][0].upper() + T['s_' + s][1:]
    key = 's_released_' + k if s == 'released' else 's_' + s
    cls = {'released': 'store', 'open_beta': 'live', 'closed_beta': 'review'}.get(s, 'soon')
    return cls, f'{pname(k, lang)}: {T[key]}'

def status_tags(p, lang):
    order = sorted([k for k in PLATS if st(p, k)], key=lambda k: {'open_beta': 0, 'released': 1, 'live': 2, 'closed_beta': 3, 'soon': 4, 'prototype': 5, 'dev': 6, 'planned': 7}[st(p, k)])
    if in_dev(p): return f'<span class="tag soon">{TXT[lang]["in_works"]}</span>' + ''.join(f'<span class="tag">{pname(k, lang)}</span>' for k in order)
    return ''.join('<span class="tag %s">%s</span>' % status_label(p, k, lang) for k in order)

def kind(p, lang):
    """Krótki opis pod nazwą w małych kartach: gatunek · gdzie dostępne."""
    b = badge(p, lang)[1]
    return f'{t(p["genre"], lang)} · {b[0].lower() + b[1:]}'

def signup_href(home, slug, platform=None, intent=None):
    q = f'app={slug}' + (f'&platform={platform}' if platform else '') + (f'&intent={intent}' if intent else '')
    return f'{home}beta/?{q}#join'

def ev(name, app='', plat_='', place=''):
    return f' data-ev="{name}"' + (f' data-app="{app}"' if app else '') + (f' data-plat="{plat_}"' if plat_ else '') + (f' data-place="{place}"' if place else '')

def actions(p, lang, home, root, place):
    """Lista działań dla produktu w kolejności ważności. Każde: dict(label, href, ev, kind, plat)."""
    T = TXT[lang]; s = p['slug']; out = []; multi = len(open_betas(p)) > 1
    for k in open_betas(p):
        out.append(dict(kind='join', plat=k, label=T['join_k'].format(k=pname(k, lang)) if multi else T['join'], href=join_url(p, k), ev=ev('testflight_click' if k == 'ios' else 'google_play_click', s, k, place), ext=True))
    for k in released(p):
        out.append(dict(kind='store', plat=k, label=T['appstore'] if k == 'ios' else T['play_store'], href=store_url(p, k), ev=ev('app_store_click' if k == 'ios' else 'google_play_click', s, k, place), ext=True))
    w = web(p)
    if w:
        lab = T['proto'] if w['status'] == 'prototype' else (T['play_web'] if p['type'] == 'game' else T['open_web'])
        out.append(dict(kind='web', plat='web', label=lab, href=root + w['url'], ev=ev('web_game_click', s, 'web', place)))
    for k, status in recruiting(p):
        if status == 'closed_beta': out.append(dict(kind='signup', plat=k, label=T['signup_k'].format(k=pname(k, lang)), href=signup_href(home, s, k), ev=ev('beta_cta_click', s, k, place)))
        if status == 'soon': out.append(dict(kind='notify', plat=k, label=T['notify_k'].format(k=pname(k, lang)), href=signup_href(home, s, k), ev=ev('beta_cta_click', s, k, place)))
    if in_dev(p):
        out.append(dict(kind='launch', plat='', label=T['notify'], href=signup_href(home, s, None, 'launch'), ev=ev('launch_cta_click', s, '', place)))
    return out

def launch_action(p, lang, home, place):
    """Zapis na informację o premierze: dla produktów, które jeszcze nie są w sklepie."""
    if released(p) or in_dev(p): return None
    return dict(kind='launch', plat='', label=TXT[lang]['launch'], href=signup_href(home, p['slug'], None, 'launch'), ev=ev('launch_cta_click', p['slug'], '', place))

ARROW = ' <svg class="ico arrow" aria-hidden="true"><use href="#i-arrow"/></svg>'
def btn(a, primary=False, small=False):
    cls = 'btn' + (' btn-primary' if primary else '') + (' btn-sm' if small else '')
    rel = ' rel="noopener"' if a.get('ext') else ''
    return f'<a class="{cls}" href="{esc(a["href"])}"{rel}{a["ev"]}>{a["label"]}{ARROW}</a>'
def link(a):
    rel = ' rel="noopener"' if a.get('ext') else ''
    return f'<a class="link" href="{esc(a["href"])}"{rel}{a["ev"]}>{a["label"]}</a>'

# ───────────────────────── miniatura karty ─────────────────────────
def thumb(p, lang, root, video=True, eager=False):
    th = p['thumb']; lp = p.get('loop') if video else None
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    def vid(l):
        return (f'<video class="loop" muted loop playsinline preload="none" poster="{root}{l["poster"]}" width="{l["w"]}" height="{l["h"]}" aria-label="{esc(t(l["label"], lang))}">'
                f'<source src="{root}{l["webm"]}" type="video/webm"><source src="{root}{l["mp4"]}" type="video/mp4"></video>')
    if th.get('kind') == 'sushi':
        inner = (f'<img src="{root}{th["src"]}" width="{th["w"]}" height="{th["h"]}" alt="" {load} decoding="async">'
                 f'<img class="logo" src="{root}assets/sushi-logo.webp" width="1200" height="800" alt="" loading="lazy" decoding="async">'
                 f'<div class="phone">{vid(lp) if lp else f"""<img src="{root}assets/shot-sushi-play.webp" width="720" height="1360" alt="" loading="lazy" decoding="async">"""}</div>')
        return 'thumb thumb-sushi', inner
    if lp: return 'thumb', vid(lp)
    return 'thumb', f'<img src="{root}{th["src"]}" width="{th["w"]}" height="{th["h"]}" alt="" {load} decoding="async">'

def dots(p, lang): return '<div class="dots">' + ''.join(f'<span>{t(x, lang)}</span>' for x in p['tags']) + '</div>'

# ───────────────────────── karuzela w hero ─────────────────────────
def carousel(products, lang, home, root):
    feat = [p for p in products if p.get('featured') and p.get('card')]
    cards, dots_ = [], []
    lab = {'en': ('Featured products', 'Previous product', 'Next product', 'Choose product'), 'pl': ('Wyróżnione produkty', 'Poprzedni produkt', 'Następny produkt', 'Wybierz produkt')}[lang]
    n = len(feat)
    for i, p in enumerate(feat):
        pos = 0 if i == 0 else (1 if i == 1 else (-1 if i == n - 1 else 2))
        cls, text = badge(p, lang); url = f'{home}{p["slug"]}/'
        cards.append(f'''<figure class="ccard" data-i="{i}" data-pos="{pos}" data-href="{url}">
            <img src="{root}{p["card"]}" width="720" height="960" alt="" {'fetchpriority="high"' if i == 0 else 'loading="lazy"'} decoding="async">
            <span class="tag {cls}">{text}</span>
            <figcaption class="cap">
              <div><h2>{esc(p["name"].split(":")[0])}</h2><p>{t(p["card_sub"], lang)}</p></div>
              <a class="go" href="{url}" aria-label="{esc(p["name"])}"{ev("carousel_click", p["slug"], "", "hero")}><svg aria-hidden="true"><use href="#i-arrow"/></svg></a>
            </figcaption>
          </figure>''')
        dots_.append(f'<button type="button" data-cdot="{i}" aria-current="{"true" if i == 0 else "false"}" aria-label="{esc(p["name"])}"></button>')
    return f'''<div class="showcase">
        <div class="carousel" id="carousel" role="region" aria-roledescription="carousel" aria-label="{lab[0]}" tabindex="0">
          {"".join(cards)}
        </div>
        <div class="cnav">
          <button class="cbtn" type="button" data-cprev aria-label="{lab[1]}"><svg aria-hidden="true"><use href="#i-left"/></svg></button>
          <div class="cdots" role="group" aria-label="{lab[3]}">{"".join(dots_)}</div>
          <button class="cbtn" type="button" data-cnext aria-label="{lab[2]}"><svg aria-hidden="true"><use href="#i-right"/></svg></button>
        </div>
      </div>'''

# ───────────────────────── karty „szukamy testerów” ─────────────────────────
def testing_cards(products, lang, home, root, place, video=True):
    T = TXT[lang]; items = []
    for p in products:
        r = recruiting(p)
        if r: items.append((RECRUIT.index(r[0][1]), p, r))
    items.sort(key=lambda x: x[0])
    out = []
    for i, (_, p, r) in enumerate(items):
        k, status = r[0]; s = p['slug']; page = f'{home}{s}/'
        tcls, inner = thumb(p, lang, root, video=video)
        if status == 'open_beta':
            tag = f'<span class="tag live">{T["open_beta"]}</span>'
            lim = plat(p, k).get('limit')
            meta = f'{pname(k, lang)} · ' + (T['tf'] if k == 'ios' else 'Google Play') + (f' · {T["limit"].format(n=lim)}' if lim else '')
            a = dict(label=T['join'], href=join_url(p, k), ev=ev('testflight_click' if k == 'ios' else 'google_play_click', s, k, place), ext=True)
        elif status == 'closed_beta':
            tag = f'<span class="tag review">{T["looking"]}</span>'
            meta = f'{pname(k, lang)} · ' + (T['gp_closed'] if k == 'android' else T['s_closed_beta'])
            a = dict(label=T['signup'], href=signup_href(home, s, k), ev=ev('beta_cta_click', s, k, place))
        else:
            tag = f'<span class="tag soon">{T["test_soon"]}</span>'
            meta = f'{pname(k, lang)} · ' + (T['gp_soon'] if k == 'android' else T['s_soon'])
            a = dict(label=T['notify'], href=signup_href(home, s, k), ev=ev('beta_cta_click', s, k, place))
        more = f'<a class="link" href="{page}"{ev("product_click", s, "", place)}>{T["more"]}</a>'
        out.append(f'''<article class="pcard tcard reveal" data-delay="{i % 3}" style="--c: {p["color"]}">
        <div class="{tcls}">{inner}<div class="badges">{tag}<span class="tag">{pname(k, lang)}</span></div></div>
        <div class="body">
          <div class="status tstatus">{tag}</div>
          <h3><a href="{page}">{esc(p["name"])}</a></h3>
          <p class="desc">{t(p["short"], lang)}</p>
          <p class="meta-note">{meta}</p>
          <div class="cta">{btn(a, primary=True, small=True)}{more}</div>
        </div>
      </article>''')
    return '\n      '.join(out)

# ───────────────────────── „zagraj bez instalacji” ─────────────────────────
def web_cards(products, lang, home, root, place='home_web'):
    T = TXT[lang]; out = []
    for p in products:
        w = web(p)
        if not w: continue
        th = p['thumb']; s = p['slug']
        if th.get('kind') == 'sushi': th = {'src': p['card'], 'w': 720, 'h': 960, 'top': True}   # samo tło kuchni nic nie mówi: bierzemy okładkę z logo
        lab = T['proto'] if w['status'] == 'prototype' else (T['play_now'] if p['type'] == 'game' else T['open_web'])
        tag = f'<span class="tag soon">{T["s_prototype"]}</span>' if w['status'] == 'prototype' else f'<span class="tag live">{t(PNAME["web"], lang)}</span>'
        out.append(f'''<article class="wcard reveal" style="--c: {p["color"]}">
        <a class="wthumb" href="{root}{w["url"]}" tabindex="-1" aria-hidden="true"{ev("web_game_click", s, "web", place)}><img{' class="top"' if th.get("top") else ""} src="{root}{th["src"]}" width="{th["w"]}" height="{th["h"]}" alt="" loading="lazy" decoding="async">{tag}</a>
        <div class="body">
          <h3><a href="{home}{s}/">{esc(p["name"].split(":")[0])}</a></h3>
          <p class="desc">{t(p["card_sub"], lang)}</p>
          <a class="btn btn-sm btn-primary" href="{root}{w["url"]}"{ev("web_game_click", s, "web", place)}><svg class="ico" aria-hidden="true"><use href="#i-play"/></svg>{lab}</a>
        </div>
      </article>''')
    return '\n      '.join(out)

# ───────────────────────── „w sklepach” ─────────────────────────
def store_cards(products, lang, home, root, place='home_store'):
    T = TXT[lang]; out = []
    for i, p in enumerate([p for p in products if released(p)]):
        s = p['slug']; acts = actions(p, lang, home, root, place)
        tcls, inner = thumb(p, lang, root, video=False)
        tags = ''.join(f'<span class="tag store"><svg class="ico" aria-hidden="true"><use href="#i-{"apple" if k == "ios" else "phone"}"/></svg> {"App Store" if k == "ios" else "Google Play"}</span>' for k in released(p))
        rest = [a for a in acts[1:] if a['kind'] in ('signup', 'notify', 'web')][:1]
        out.append(f'''<article class="pcard reveal" data-delay="{i % 3}" style="--c: {p["color"]}">
        <div class="{tcls}">{inner}<div class="badges">{tags}</div></div>
        <div class="body">
          <h3><a href="{home}{s}/">{esc(p["name"])}</a></h3>
          <p class="desc">{t(p["short"], lang)}</p>
          {dots(p, lang)}
          <div class="cta">{btn(acts[0], primary=True, small=True)}{"".join(link(a) for a in rest)}</div>
        </div>
      </article>''')
    return '\n      '.join(out)

# ───────────────────────── katalog z filtrami ─────────────────────────
FILTERS = [('all', {'en': 'All', 'pl': 'Wszystkie'}), ('game', {'en': 'Games', 'pl': 'Gry'}), ('app', {'en': 'Apps', 'pl': 'Aplikacje'}),
           ('ios', {'en': 'iPhone', 'pl': 'iPhone'}), ('android', {'en': 'Android', 'pl': 'Android'}), ('web', {'en': 'Browser', 'pl': 'Przeglądarka'}),
           ('open', {'en': 'Open tests', 'pl': 'Otwarte testy'})]
def catalog(products, lang, home, root):
    counts = {f: sum(1 for p in products if f == 'all' or f in cats(p)) for f, _ in FILTERS}
    chips = ''.join(f'<button class="chip" type="button" data-filter="{f}" aria-pressed="{"true" if f == "all" else "false"}">{t(lab, lang)} <span class="n">{counts[f]}</span></button>'
                    for f, lab in FILTERS if counts[f])     # filtr bez produktów w ogóle się nie pojawia
    rows = []
    for p in products:
        cls, text = badge(p, lang)
        pl = ''.join(f'<span class="plat">{pname(k, lang)}</span>' for k in PLATS if st(p, k) and st(p, k) != 'planned')
        rows.append(f'<a class="mini" href="{home}{p["slug"]}/" data-cat="{" ".join(cats(p))}" style="--c: {p["color"]}"{ev("product_click", p["slug"], "", "catalog")}>'
                    f'<img src="{root}{p["icon"]}" width="44" height="44" alt="" loading="lazy" decoding="async">'
                    f'<span><b>{esc(p["name"])}</b><small>{t(p["genre"], lang)} · {pl}</small></span><span class="tag {cls}">{text}</span></a>')
    lab = 'Filter products' if lang == 'en' else 'Filtruj produkty'
    return f'<div class="chips" role="group" aria-label="{lab}">{chips}</div>\n    <div class="minis catalog" id="catalog-list">{"".join(rows)}</div>'

# ───────────────────────── „nad czym pracuję” ─────────────────────────
def upcoming_cards(products, lang, home, root):
    T = TXT[lang]; out = []
    for p in products:
        if not in_dev(p): continue
        th = p['thumb']; a = actions(p, lang, home, root, 'home_upcoming')[0]
        note = f'<span class="meta-note">{t(p["note"], lang)}</span>' if p.get('note') else ''
        out.append(f'''<article class="ncard reveal" style="--c: {p["color"]}">
        <div class="thumb"><img src="{root}{th["src"]}" width="{th["w"]}" height="{th["h"]}" alt="" loading="lazy" decoding="async"></div>
        <div class="body">
          <div class="status">{status_tags(p, lang)}</div>
          <h3><a href="{home}{p["slug"]}/">{esc(p["name"])}</a></h3>
          <p class="desc">{t(p["short"], lang)}</p>
          {dots(p, lang)}
          <div class="cta">{btn(a, small=True)}{note}</div>
        </div>
      </article>''')
    return '\n      '.join(out)

# ───────────────────────── formularz ─────────────────────────
def form(products, lang, home, root, place):
    L = lang == 'pl'
    apps = ''.join(f'<label class="opt"><input type="checkbox" name="app" value="{p["slug"]}"><span><img src="{root}{p["icon"]}" width="20" height="20" alt="" loading="lazy">{esc(p["name"].split(":")[0])}</span></label>' for p in products)
    priv = f'{home}{"prywatnosc/" if L else "privacy/"}'
    return f'''<form class="join-form" id="join-form" novalidate data-place="{place}">
          <div class="jf-pick" id="jf-pick" hidden><img id="jf-icon" src="{root}assets/icon-firewisp.webp" width="44" height="44" alt=""><p><b id="jf-name"></b><small id="jf-plat"></small></p><button type="button" class="link" id="jf-change">{"Zmień wybór" if L else "Change"}</button></div>
          <label class="hp" for="jf-website">Website</label><input class="hp" id="jf-website" name="website" tabindex="-1" autocomplete="off">
          <fieldset class="opts" id="jf-intent">
            <legend>{"Czego potrzebujesz" if L else "What you want"}</legend>
            <label class="opt"><input type="radio" name="intent" value="beta" checked><span>{"Chcę testować" if L else "I want to test"}</span></label>
            <label class="opt"><input type="radio" name="intent" value="launch"><span>{"Tylko daj znać o premierze" if L else "Just tell me at launch"}</span></label>
          </fieldset>
          <fieldset class="opts" id="jf-platform">
            <legend>{"Twój telefon" if L else "Your phone"}</legend>
            <label class="opt"><input type="checkbox" name="platform" value="ios"><span><svg class="ico" aria-hidden="true"><use href="#i-apple"/></svg> iPhone</span></label>
            <label class="opt"><input type="checkbox" name="platform" value="android"><span><svg class="ico" aria-hidden="true"><use href="#i-phone"/></svg> Android</span></label>
          </fieldset>
          <p class="hint-android">{"Testy na Androida idą przez Google Play, więc podaj adres przypisany do Twojego konta Google." if L else "Android tests run through Google Play, so use the e-mail of your Google account."}</p>
          <details class="apps" id="jf-apps">
            <summary>{"Które gry i aplikacje? Wszystkie, chyba że wybierzesz." if L else "Which games and apps? All of them, unless you pick."}</summary>
            <div class="opts">{apps}</div>
          </details>
          <label class="check" id="jf-future-row"><input type="checkbox" name="future" checked><span>{"Zapraszaj mnie też do przyszłych testów" if L else "Invite me to future tests too"}</span></label>
          <label class="sr-only" for="jf-email">{"Adres e-mail" if L else "E-mail address"}</label>
          <div class="field"><svg class="ico" aria-hidden="true"><use href="#i-mail"/></svg><input type="email" id="jf-email" name="email" required autocomplete="email" inputmode="email" autocapitalize="off" spellcheck="false" placeholder="{"ty@example.com" if L else "you@example.com"}" aria-describedby="jf-note"></div>
          <button class="btn btn-primary" type="submit" id="jf-submit"><span id="jf-submit-label">{"Dołącz do ekipy" if L else "Join the crew"}</span>{ARROW}</button>
          <p class="note" id="jf-note" aria-live="polite">{f'Zapisując się, akceptujesz <a href="{priv}">informację o prywatności</a>. Kilka maili w roku, bez newslettera.' if L else f'By signing up you agree to the <a href="{priv}">privacy notice</a>. A few e-mails a year, no newsletter.'}</p>
        </form>
        <div class="success" id="jf-success" hidden tabindex="-1" role="status">
          <img src="{root}assets/icon-firewisp-512.webp" width="120" height="120" alt="" loading="lazy">
          <h3 id="jf-ok-title">{"Jesteś na liście!" if L else "You're on the list!"}</h3>
          <p id="jf-ok-text"></p>
          <div class="cta" id="jf-ok-actions"></div>
          <button type="button" class="link" id="jf-again">{"Zapisz inny adres lub zmień wybór" if L else "Sign up another address or change your picks"}</button>
        </div>'''

def js_products(products, root):
    """Dane dla formularza: nazwa, typ, ikona, linki otwartych bet."""
    out = {}
    for p in products:
        d = {'n': p['name'].split(':')[0], 't': p['type'], 'i': p['icon']}
        if p.get('signup_key'): d['k'] = p['signup_key']   # nazwa w bazie, gdy inna niż slug
        for k in ('ios', 'android'):
            if st(p, k): d[k] = st(p, k)
            if st(p, k) == 'open_beta': d[k + '_url'] = join_url(p, k)
        out[p['slug']] = d
    return out

# ───────────────────────── nagłówek, stopka, head ─────────────────────────
SPRITE = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="i-arrow" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 10h12M11 5l5 5-5 5"/></symbol>
  <symbol id="i-left" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4l-6 6 6 6"/></symbol>
  <symbol id="i-right" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 4l6 6-6 6"/></symbol>
  <symbol id="i-down" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 3v11M5 9l5 5 5-5M4 17h12"/></symbol>
  <symbol id="i-play" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5.5v13a1 1 0 0 0 1.5.9l10.5-6.5a1 1 0 0 0 0-1.8L9.5 4.6A1 1 0 0 0 8 5.5z"/></symbol>
  <symbol id="i-flame" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2c.6 3.2 2.3 4.9 4.1 6.6C17.9 10.3 19 12 19 14.4A7 7 0 0 1 5 14.4c0-1.9.7-3.4 1.9-4.8.3 1.3 1 2.2 2.1 2.8C8.8 9.2 9.6 6.1 12 2zm0 10.2c-1.5 1.5-2.4 2.7-2.4 4.1a2.4 2.4 0 1 0 4.8 0c0-1.4-.9-2.6-2.4-4.1z"/></symbol>
  <symbol id="i-leaf" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20c0-8 4-14 16-16-.5 10-5 15-14 15"/><path d="M4 20c3-4 6-7 10-10"/></symbol>
  <symbol id="i-lock" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="10" width="14" height="11" rx="2.5"/><path d="M8 10V7a4 4 0 0 1 8 0v3M12 14.5v3"/></symbol>
  <symbol id="i-heart" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20.5S3.5 15 3.5 8.8A4.5 4.5 0 0 1 12 6.6a4.5 4.5 0 0 1 8.5 2.2c0 6.2-8.5 11.7-8.5 11.7z"/></symbol>
  <symbol id="i-phone" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18.5h2"/></symbol>
  <symbol id="i-mail" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M3.5 7l8.5 6 8.5-6"/></symbol>
  <symbol id="i-check" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></symbol>
  <symbol id="i-apple" viewBox="0 0 24 24" fill="currentColor"><path d="M16.4 12.7c0-2.3 1.9-3.4 2-3.5-1.1-1.6-2.8-1.8-3.4-1.8-1.4-.1-2.8.9-3.5.9s-1.8-.8-3-.8C6.9 7.5 5.4 8.4 4.6 9.8c-1.7 3-.4 7.4 1.2 9.8.8 1.2 1.8 2.5 3 2.4 1.2 0 1.7-.8 3.2-.8s1.9.8 3.2.8 2.1-1.2 2.9-2.4c.9-1.3 1.3-2.6 1.3-2.7 0 0-2.5-1-2.5-3.9zM14.1 5.9c.7-.8 1.1-1.9 1-3-1 0-2.1.7-2.8 1.5-.6.7-1.2 1.8-1 2.9 1.1.1 2.2-.6 2.8-1.4z"/></symbol>
  <symbol id="i-gift" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="9" width="17" height="11.5" rx="2"/><path d="M3.5 13h17M12 9v11.5M12 9c-1.5-4-6-3.5-5 0M12 9c1.5-4 6-3.5 5 0"/></symbol>
</svg>'''

NAV = {'en': ('Games', 'Apps', 'Beta tests', 'About', 'Become a tester', 'Skip to content', 'Main', 'Menu'),
       'pl': ('Gry', 'Aplikacje', 'Testy beta', 'O studiu', 'Zostań testerem', 'Przejdź do treści', 'Główna', 'Menu')}

def lang_links(lang, other_url):
    en = '<a href="%s" lang="en" hreflang="en" aria-current="%s" data-set-lang="en">EN</a>' % (other_url if lang == 'pl' else '#', 'page' if lang == 'en' else 'false')
    pl = '<a href="%s" lang="pl" hreflang="pl" aria-current="%s" data-set-lang="pl">PL</a>' % (other_url if lang == 'en' else '#', 'page' if lang == 'pl' else 'false')
    return f'<div class="lang" role="group" aria-label="Language / Język">{pl}<span class="sep" aria-hidden="true">/</span>{en}</div>'

def header(lang, home, root, other_url, on_home=False, cta_href=None, place='header'):
    n = NAV[lang]; h = '' if on_home else href(home)
    cta = cta_href or f'{home}beta/#join'
    return f'''<a class="skip" href="#main">{n[5]}</a>
<header class="site-header" id="top">
  <div class="container header-row">
    <a class="brand" href="{href(home)}" aria-label="Firewisp Studio"><img src="{root}assets/icon-firewisp.webp" alt="" width="30" height="30"><span>Firewisp <i>Studio</i></span></a>
    <nav class="nav" id="nav" aria-label="{n[6]}">
      <a href="{h}#games" data-spy="games">{n[0]}</a>
      <a href="{h}#apps" data-spy="apps">{n[1]}</a>
      <a href="{home}beta/" data-spy="beta">{n[2]}</a>
      <a href="{h}#about" data-spy="about">{n[3]}</a>
    </nav>
    <div class="header-actions">
      {lang_links(lang, other_url)}
      <a class="btn btn-primary btn-sm header-cta" href="{cta}"{ev("hero_beta_click", "", "", place)}>{n[4]}</a>
      <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav"><span class="sr-only">{n[7]}</span><svg class="bars" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M3 6h14M3 10h14M3 14h14"/></svg><svg class="x" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M5 5l10 10M15 5L5 15"/></svg></button>
    </div>
  </div>
</header>'''

def footer(products, lang, home, root, contact):
    n = NAV[lang]; L = lang == 'pl'
    prods = ''.join(f'<a href="{home}{p["slug"]}/">{esc(p["name"].split(":")[0])}</a>' for p in products)
    return f'''<footer class="site-footer">
  <div class="container">
    <div class="footer-row">
      <div class="footer-brand">
        <a class="brand" href="{href(home)}"><img src="{root}assets/icon-firewisp.webp" alt="" width="30" height="30" loading="lazy"><span>Firewisp <i>Studio</i></span></a>
        <span class="tagline">{"Niezależne gry i aplikacje z Polski." if L else "Indie games &amp; apps from Poland."}</span>
      </div>
      <nav class="footer-links" aria-label="{"Stopka" if L else "Footer"}">
        <a href="{href(home)}#games">{n[0]}</a><a href="{href(home)}#apps">{n[1]}</a><a href="{home}beta/">{n[2]}</a><a href="{href(home)}#about">{n[3]}</a>
        <a href="{home}{"prywatnosc/" if L else "privacy/"}">{"Prywatność" if L else "Privacy"}</a>
        <a href="mailto:{contact}">{contact}</a>
      </nav>
    </div>
    <div class="footer-products">{prods}<a href="https://github.com/tomaszmatusiak-stack/firewisp-studio" rel="noopener">GitHub</a></div>
    <div class="footer-bottom">
      <span>© 2026 Firewisp Studio · Tomasz Matusiak</span>
      <span>{"Zrobione w Polsce. Bez ciasteczek i reklam." if L else "Made in Poland. No cookies, no ads."}</span>
    </div>
  </div>
</footer>'''

def sticky(label, url, evattr, stop='#join'):
    """Pasek z głównym przyciskiem na dole ekranu telefonu; chowa się przy elemencie `stop` i przy klawiaturze."""
    return f'<div class="sticky-cta" data-sticky data-stop="{stop}" hidden><a class="btn btn-primary" href="{esc(url)}"{evattr}>{label}{ARROW}</a></div>'

def scripts(cfg, lang, home, root, products=None):
    fw = {'lang': lang, 'home': home, 'root': root, 'sb': [cfg['supabase_url'], cfg['supabase_key']], 'contact': cfg['contact']}
    if products is not None: fw['products'] = js_products(products, root)
    return f'<script>window.FW={json.dumps(fw, ensure_ascii=False, separators=(",", ":"))};</script>\n<script src="{root}assets/fw.js" defer></script>'
