"""Rdzeń generatora: wycinanie języka, ścieżki względne, obrazki OG, press kity."""
from __future__ import annotations
import json, os, re, io, zipfile, html as H
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = json.loads((ROOT / 'src/site.json').read_text(encoding='utf-8'))['site_url']
LANGS = ('en', 'pl')
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr', 'use', 'path', 'circle', 'stop', 'rect'}

# ───────────────────────── usuwanie drugiego języka ─────────────────────────
class _Stripper(HTMLParser):
    """Zbiera zakresy [start, end) elementów z data-l != lang (z zagnieżdżeniem)."""
    def __init__(self, raw: str, lang: str):
        super().__init__(convert_charrefs=False)
        self.raw, self.lang = raw, lang
        self.lines = [0]
        for i, ch in enumerate(raw):
            if ch == '\n': self.lines.append(i + 1)
        self.ranges: list[tuple[int, int]] = []
        self.skip_start: int | None = None
        self.depth = 0
    def off(self) -> int:
        l, c = self.getpos(); return self.lines[l - 1] + c
    def handle_starttag(self, tag, attrs):
        if self.skip_start is not None:
            if tag not in VOID: self.depth += 1
            return
        a = dict(attrs)
        if 'data-l' in a and a['data-l'] != self.lang and tag not in VOID:
            self.skip_start = self.off(); self.depth = 1
    def handle_startendtag(self, tag, attrs):
        pass
    def handle_endtag(self, tag):
        if self.skip_start is None: return
        self.depth -= 1
        if self.depth == 0:
            end = self.raw.index('>', self.off()) + 1
            self.ranges.append((self.skip_start, end)); self.skip_start = None

def strip_lang(raw: str, lang: str) -> str:
    p = _Stripper(raw, lang); p.feed(raw); p.close()
    out, pos = [], 0
    for s, e in p.ranges:
        out.append(raw[pos:s]); pos = e
    out.append(raw[pos:])
    s = ''.join(out)
    s = re.sub(r' data-l="(en|pl)"', '', s)
    s = re.sub(r'\n[ \t]*\n[ \t]*\n', '\n\n', s)
    return s

# ───────────────────────── ścieżki względne ─────────────────────────
ATTR_RE = re.compile(r'\b(href|src|poster|imagesrcset|srcset)="([^"]*)"')
def _is_rel(u: str) -> bool:
    return not (u.startswith(('http://', 'https://', '#', 'mailto:', 'data:', '/', '../', '//', '~/')) or u == '')
def rebase(doc: str, prefix: str) -> str:
    def one(m):
        attr, val = m.group(1), m.group(2)
        if attr in ('imagesrcset', 'srcset'):
            parts = []
            for cand in val.split(','):
                cand = cand.strip(); url, _, desc = cand.partition(' ')
                parts.append((prefix + url if _is_rel(url) else url) + ((' ' + desc) if desc else ''))
            return f'{attr}="{", ".join(parts)}"'
        return f'{attr}="{prefix + val if _is_rel(val) else val}"'
    return ATTR_RE.sub(one, doc)

# ───────────────────────── OG, press kit ─────────────────────────
def build_og(products: list[dict]):
    from PIL import Image, ImageDraw, ImageFont
    (ROOT / 'assets/og').mkdir(parents=True, exist_ok=True)
    try:
        f_title = ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf', 74)
        f_small = ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia.ttf', 30)
        f_tag = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 26)
    except Exception:
        f_title = f_small = f_tag = ImageFont.load_default()
    extra = [{'slug': '../og-beta', 'name': {'en': 'Join the Firewisp crew', 'pl': 'Dołącz do ekipy Firewisp'}, 'og_art': 'assets/icon-firewisp-512.webp',
              'tagline': {'en': 'Test new games and apps before launch.', 'pl': 'Testuj nowe gry i aplikacje przed premierą.'}}]
    for p, lang in [(p, l) for p in list(products) + extra for l in LANGS]:
        im = Image.new('RGB', (1200, 630)); d = ImageDraw.Draw(im)
        for y in range(630):
            k = y / 629; d.line([(0, y), (1200, y)], fill=(int(7 + 4 * k), int(19 + 8 * k), int(27 + 9 * k)))
        art = Image.open(ROOT / p['og_art']).convert('RGBA')
        ah = 520; art = art.resize((round(art.width * ah / art.height), ah), Image.LANCZOS)
        if art.width > 560: art = art.crop(((art.width - 560) // 2, 0, (art.width - 560) // 2 + 560, ah))
        mask = Image.new('L', art.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, art.width - 1, art.height - 1), 36, fill=255)
        im.paste(art, (1200 - art.width - 60, 55), mask)
        # tytuł: łamanie do szerokości 560 px, mniejszy font dla długich nazw
        name = p['name'][lang] if isinstance(p['name'], dict) else p['name']; ft = f_title
        if d.textlength(name, font=ft) > 560:
            try: ft = ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf', 58)
            except Exception: pass
        tl, cur = [], ''
        for w in name.split():
            cand = (cur + ' ' + w).strip()
            if d.textlength(cand, font=ft) > 560 and cur: tl.append(cur); cur = w
            else: cur = cand
        if cur: tl.append(cur)
        ty = 150 - (len(tl) - 1) * 34
        for i, ln in enumerate(tl[:2]): d.text((70, ty + i * (ft.size + 8)), ln, font=ft, fill=(245, 241, 233))
        tag_y = ty + len(tl[:2]) * (ft.size + 8) + 24
        tag = p['tagline'].get(lang) or p['tagline']['en']
        # zawijanie tagline do ~26 znaków/linia
        words, lines, cur = tag.split(), [], ''
        for w in words:
            if len(cur) + len(w) + 1 > 30 and cur: lines.append(cur); cur = w
            else: cur = (cur + ' ' + w).strip()
        if cur: lines.append(cur)
        for i, ln in enumerate(lines[:3]): d.text((70, tag_y + i * 40), ln, font=f_small, fill=(170, 188, 197))
        d.text((70, 540), 'FIREWISP STUDIO', font=f_tag, fill=(255, 173, 101))
        im.save(ROOT / 'assets/og' / f'{p["slug"]}{"" if lang == "en" else "-pl"}.jpg', 'JPEG', quality=86, optimize=True)
    print('og images', len(products))

def build_press(products: list[dict]):
    (ROOT / 'press').mkdir(exist_ok=True)
    for p in products:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
            z.write(ROOT / p['icon'], f'{p["slug"]}/icon.webp')
            for i, s in enumerate(p['shots'], 1): z.write(ROOT / s['src'], f'{p["slug"]}/screenshot-{i}.webp')
            z.write(ROOT / p['hero'], f'{p["slug"]}/key-art.webp')
            txt = (f'{p["name"]} — Firewisp Studio\n\nEN: {p["tagline"]["en"]}\n{p["intro"]["en"]}\n\nPL: {p["tagline"]["pl"]}\n{p["intro"]["pl"]}\n\n'
                   f'Page: {SITE_URL}/{p["slug"]}/\nContact: hello@firewispstudio.com\n')
            z.writestr(f'{p["slug"]}/README.txt', txt)
        (ROOT / 'press' / f'{p["slug"]}-press-kit.zip').write_bytes(buf.getvalue())
    print('press kits', len(products))

