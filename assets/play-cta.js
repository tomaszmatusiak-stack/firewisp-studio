/* Firewisp Studio — dyskretne zaproszenie do testów na stronach gier w przeglądarce.
   Nie dotyka kodu gry: dokłada link do paska nad grą oraz jedną małą kartę, pokazywaną tylko poza rozgrywką
   (przy ładowaniu od drugiej wizyty albo po powrocie na kartę), najwyżej raz na wizytę. Zamknięcie pamiętane lokalnie przez 30 dni.
   Dane o testach: assets/products.js (generuje tools/build_site.py z src/products.json). */
(function () {
  'use strict';
  var me = document.currentScript, slug = me && me.dataset.game, P = (window.FW_PRODUCTS || {})[slug];
  var ls = function (k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } };
  var track = function (name, plat, place) {
    var path = [name, slug, plat || '-', place || '-'].join('/').replace(/(\/-)+$/, ''), n = 0;
    var send = function () { if (window.goatcounter && window.goatcounter.count) { window.goatcounter.count({ path: path, title: name, event: true }); return true; } return false; };
    if (!send()) var iv = setInterval(function () { if (send() || ++n > 20) clearInterval(iv); }, 300);
  };
  if (!slug) return;
  track('web_game_start');
  if (!P) return;

  var pl = (navigator.language || '').toLowerCase().indexOf('pl') === 0; var saved = ls('fw-lang'); if (saved) pl = saved === 'pl';
  var T = function (en, p) { return pl ? p : en; };
  var ua = navigator.userAgent || '', isIOS = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1), isAndroid = /Android/.test(ua);
  var home = '../../' + (pl ? 'pl/' : ''), page = home + slug + '/', form = function (plat, intent) { return home + 'beta/?app=' + slug + '&platform=' + plat + (intent ? '&intent=' + intent : '') + '#join'; };
  var ios = P.ios || {}, and = P.android || {}, o = null;   // o: {short, text, cta, url, ev, plat}

  if (isAndroid) {
    if (and.s === 'open_beta' && and.url) o = { short: T('Android beta', 'Beta na Androida'), text: T('Like ' + P.n + '? Try the newer version on Android and help me polish it before launch.', 'Podoba Ci się ' + P.n + '? Wypróbuj nowszą wersję na Androidzie i pomóż dopracować grę przed premierą.'), cta: T('Test on Android', 'Testuj na Androidzie'), url: and.url, ev: 'google_play_click' };
    else if (and.s === 'released' && and.url) o = { short: 'Google Play', text: T(P.n + ' is on Google Play.', P.n + ' jest w Google Play.'), cta: T('Get it', 'Pobierz'), url: and.url, ev: 'google_play_click' };
    else if (and.s === 'closed_beta' || and.s === 'soon') o = { short: T('Android tests', 'Testy na Androida'), text: T('Like ' + P.n + '? Android tests are starting. Leave your e-mail and I\'ll send an invitation.', 'Podoba Ci się ' + P.n + '? Ruszają testy na Androidzie. Zostaw adres, a wyślę zaproszenie.'), cta: T('Sign up', 'Zapisz się'), url: form('android'), ev: 'web_game_beta_click' };
    else if (and.s) o = { short: T('Android: notify me', 'Android: daj znać'), text: T('There\'s no Android version of ' + P.n + ' yet. Want one e-mail when it arrives?', 'Wersji ' + P.n + ' na Androida jeszcze nie ma. Chcesz jednego maila, gdy się pojawi?'), cta: T('Notify me', 'Powiadom mnie'), url: form('android', 'launch'), ev: 'web_game_beta_click' };
    if (o) o.plat = 'android';
  } else {
    if (ios.s === 'open_beta' && ios.url) o = { short: T('iPhone beta', 'Beta na iPhone\'a'), text: T('Like ' + P.n + '? Try the newer version on iPhone and help me polish the game before launch.', 'Podoba Ci się ' + P.n + '? Wypróbuj nowszą wersję na iPhonie i pomóż dopracować grę przed premierą.'), cta: T('Test on iPhone', 'Testuj na iPhonie'), url: isIOS ? ios.url : page + '#test', ev: isIOS ? 'testflight_click' : 'web_game_beta_click' };
    else if (ios.s === 'released' && ios.url) o = { short: 'App Store', text: T('The full ' + P.n + ' is on the App Store.', 'Pełna wersja ' + P.n + ' jest w App Store.'), cta: T('Get it', 'Pobierz'), url: ios.url, ev: 'app_store_click' };
    else if (and.s === 'closed_beta' || and.s === 'soon') { o = { short: T('Android tests', 'Testy na Androida'), text: T('Like ' + P.n + '? Android tests are starting. Leave your e-mail and I\'ll send an invitation.', 'Podoba Ci się ' + P.n + '? Ruszają testy na Androidzie. Zostaw adres, a wyślę zaproszenie.'), cta: T('Sign up', 'Zapisz się'), url: form(isIOS ? 'ios' : 'android', isIOS ? 'launch' : ''), ev: 'web_game_beta_click' };
      if (isIOS) { o.short = T('iPhone: notify me', 'iPhone: daj znać'); o.text = T('There\'s no iPhone version of ' + P.n + ' yet. Want one e-mail when it arrives?', 'Wersji ' + P.n + ' na iPhone\'a jeszcze nie ma. Chcesz jednego maila, gdy się pojawi?'); o.cta = T('Notify me', 'Powiadom mnie'); } }
    if (o) o.plat = isIOS ? 'ios' : (o.url.indexOf('platform=android') > 0 ? 'android' : 'ios');
  }
  if (!o) return;

  var css = document.createElement('style');
  css.textContent = '#fw-bar .fw-beta{flex:none;height:30px;padding:0 12px;border:1px solid rgba(255,138,67,.55);color:#FFB27A;font:700 12px/1 Manrope,system-ui,sans-serif;white-space:nowrap}' +
    '#fw-bar .fw-beta:hover{background:rgba(255,138,67,.14);color:#FFD2B0}' +
    '@media (max-width:520px){#fw-bar .fw-beta{margin-left:auto}}' +
    '#fw-cta{position:fixed;right:12px;top:calc(var(--bar,48px) + 10px);z-index:60;width:min(320px,calc(100vw - 24px));padding:14px 14px 12px;border-radius:16px;background:rgba(10,26,33,.97);border:1px solid rgba(255,255,255,.14);box-shadow:0 14px 40px rgba(0,0,0,.5);color:#F6EDE2;font:500 14px/1.45 Manrope,system-ui,sans-serif;opacity:0;transform:translateY(-8px);transition:opacity .25s,transform .25s}' +
    '#fw-cta.on{opacity:1;transform:none}#fw-cta p{margin:0 26px 12px 0}' +
    '#fw-cta .row{display:flex;gap:8px;flex-wrap:wrap}' +
    '#fw-cta a,#fw-cta button{display:inline-flex;align-items:center;justify-content:center;min-height:38px;padding:0 14px;border-radius:999px;font:700 13px/1 Manrope,system-ui,sans-serif;cursor:pointer;text-decoration:none}' +
    '#fw-cta a{background:#FF8A43;color:#241006;border:0}#fw-cta button{background:none;color:#C9D4D6;border:1px solid rgba(255,255,255,.2)}' +
    '#fw-cta .x{position:absolute;right:6px;top:6px;min-height:0;width:30px;height:30px;padding:0;border:0;font-size:18px;color:#9FB0B4}' +
    '@media (prefers-reduced-motion:reduce){#fw-cta{transition:none}}';
  document.head.appendChild(css);

  // 1) stały, mały link w pasku nad grą (poza obszarem gry)
  var bar = document.getElementById('fw-bar');
  if (bar) {
    var a = document.createElement('a'); a.className = 'fw-beta'; a.href = o.url; a.textContent = o.short; a.rel = 'noopener';
    a.addEventListener('click', function () { track(o.ev, o.plat, 'game_bar'); if (o.ev !== 'web_game_beta_click') track('web_game_beta_click', o.plat, 'game_bar'); ls('fw-cta-' + slug, 'clicked'); });
    var before = bar.querySelector('.fs') || bar.querySelector('#fw-hide'); bar.insertBefore(a, before);
  }

  // 2) karta: od drugiej wizyty, tylko przy ładowaniu albo po powrocie na kartę, raz na wizytę
  var KEY = 'fw-cta-' + slug, VIS = 'fw-visits-' + slug, visits = (parseInt(ls(VIS), 10) || 0) + 1; ls(VIS, String(visits));
  var state = ls(KEY), shown = false;
  var allowed = function () { if (shown || state === 'clicked') return false; if (state && Date.now() - (+state || 0) < 30 * 864e5) return false; return true; };
  var show = function () {
    if (!allowed()) return; shown = true;
    var box = document.createElement('div'); box.id = 'fw-cta'; box.setAttribute('role', 'complementary'); box.setAttribute('aria-label', T('Beta invitation', 'Zaproszenie do testów'));
    var p = document.createElement('p'); p.textContent = o.text;
    var row = document.createElement('div'); row.className = 'row';
    var go = document.createElement('a'); go.href = o.url; go.rel = 'noopener'; go.textContent = o.cta;
    var no = document.createElement('button'); no.type = 'button'; no.textContent = T('Keep playing', 'Gram dalej');
    var x = document.createElement('button'); x.type = 'button'; x.className = 'x'; x.setAttribute('aria-label', T('Close', 'Zamknij')); x.textContent = '×';
    var close = function (remember) { if (remember) { state = String(Date.now()); ls(KEY, state); } box.classList.remove('on'); setTimeout(function () { box.remove(); }, 300); };
    go.addEventListener('click', function () { track(o.ev, o.plat, 'game_card'); if (o.ev !== 'web_game_beta_click') track('web_game_beta_click', o.plat, 'game_card'); ls(KEY, 'clicked'); });
    no.addEventListener('click', function () { close(true); }); x.addEventListener('click', function () { close(true); });
    row.appendChild(go); row.appendChild(no); box.appendChild(x); box.appendChild(p); box.appendChild(row); document.body.appendChild(box);
    requestAnimationFrame(function () { box.classList.add('on'); });
    setTimeout(function () { if (box.isConnected) close(false); }, 14000);   // sama znika; bez kliknięcia wróci dopiero przy następnej wizycie
  };
  if (visits >= 2) setTimeout(show, 900);
  var away = 0;
  document.addEventListener('visibilitychange', function () { if (document.hidden) away = Date.now(); else if (away && Date.now() - away > 20000) show(); });
})();
