/* Firewisp Studio — wspólny skrypt strony (bez zależności, bez cookies).
   Konfiguracja przychodzi z window.FW (wstawia ją tools/build_site.py): lang, home, root, sb [adres, klucz publiczny], contact, products.
   Zdarzenia analityki: GoatCounter, sama nazwa zdarzenia + produkt + platforma + miejsce. Żadnych adresów e-mail ani danych osobowych. */
(function () {
  'use strict';
  var FW = window.FW || {}, PL = FW.lang === 'pl', D = document;
  var $ = function (s, r) { return (r || D).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || D).querySelectorAll(s)); };
  var T = function (en, pl) { return PL ? pl : en; };
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var store = function (kind, k, v) { try { var s = window[kind]; if (v === undefined) return s.getItem(k); s.setItem(k, v); } catch (e) { return null; } };

  // ── kampanie: utm_* z adresu trzymamy do końca wizyty (sessionStorage, bez cookies) ──
  var clean = function (v) { return String(v || '').toLowerCase().replace(/[^a-z0-9_.-]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40); };
  var utm = null;
  try {
    var qs = new URLSearchParams(location.search), found = {};
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content'].forEach(function (k) { var v = clean(qs.get(k)); if (v) found[k.slice(4)] = v; });
    if (Object.keys(found).length) { utm = found; store('sessionStorage', 'fw-utm', JSON.stringify(found)); }
    else utm = JSON.parse(store('sessionStorage', 'fw-utm') || 'null');
  } catch (e) {}
  var campaign = function () { return utm ? [utm.source, utm.campaign, utm.content].filter(Boolean).join('.').slice(0, 80) : ''; };

  // ── zdarzenia: nazwa/produkt/platforma/miejsce (+ /@kampania przy konwersjach) ──
  var CONVERSIONS = { testflight_click: 1, google_play_click: 1, app_store_click: 1, beta_signup_success: 1, launch_signup_success: 1, beta_form_submit: 1, beta_page_view: 1, hero_beta_click: 1 };
  var queue = [], log = window.FW_EVENTS = [];
  var flush = function () { if (!(window.goatcounter && window.goatcounter.count)) return false; queue.splice(0).forEach(function (p) { try { window.goatcounter.count({ path: p, title: p.split('/')[0], event: true }); } catch (e) {} }); return true; };
  var track = function (name, app, plat, place) {
    var parts = [name, app || '-', plat || '-', place || '-'];
    while (parts.length > 1 && parts[parts.length - 1] === '-') parts.pop();
    var path = parts.join('/'), c = campaign();
    if (c && CONVERSIONS[name]) path += '/@' + c;
    log.push(path); queue.push(path);
    if (!flush()) { var n = 0, iv = setInterval(function () { if (flush() || ++n > 20) clearInterval(iv); }, 250); }
  };
  FW.track = track;
  D.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('[data-ev]');
    if (a) track(a.dataset.ev, a.dataset.app, a.dataset.plat, a.dataset.place);
  }, true);

  // ── język: przełącznik zachowuje bieżący produkt, parametry formularza i kotwicę ──
  $$('[data-set-lang]').forEach(function (a) {
    a.addEventListener('click', function () {
      store('localStorage', 'fw-lang', a.dataset.setLang); store('sessionStorage', 'fw-lang-chosen', '1');
      var h = a.getAttribute('href'); if (h && h !== '#') a.setAttribute('href', h.split('?')[0].split('#')[0] + location.search + location.hash);
    });
  });

  // ── nawigacja mobilna, nagłówek po przewinięciu ──
  var menuBtn = $('.menu-btn'), nav = $('#nav'), header = $('.site-header');
  if (menuBtn && nav) {
    var closeNav = function () { nav.classList.remove('open'); menuBtn.setAttribute('aria-expanded', 'false'); };
    menuBtn.addEventListener('click', function () { menuBtn.setAttribute('aria-expanded', String(nav.classList.toggle('open'))); });
    $$('a', nav).forEach(function (a) { a.addEventListener('click', closeNav); });
    D.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('open')) { closeNav(); menuBtn.focus(); } });
  }
  if (header) { var onScroll = function () { header.classList.toggle('scrolled', scrollY > 8); }; addEventListener('scroll', onScroll, { passive: true }); onScroll(); }

  // ── pojawianie sekcji i pętle wideo: tylko w kadrze, bez ruchu na życzenie ──
  var IO = 'IntersectionObserver' in window;
  var reveals = $$('.reveal');
  if (reduce || !IO) reveals.forEach(function (el) { el.classList.add('in'); });
  else { var rio = new IntersectionObserver(function (es) { es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); rio.unobserve(en.target); } }); }, { rootMargin: '0px 0px -6% 0px', threshold: 0.06 }); reveals.forEach(function (el) { rio.observe(el); }); }
  if (!reduce && IO) { var vio = new IntersectionObserver(function (es) { es.forEach(function (en) { var v = en.target; if (en.isIntersecting) { var p = v.play(); if (p && p.catch) p.catch(function () {}); } else v.pause(); }); }, { threshold: 0.25 }); $$('video.loop').forEach(function (v) { vio.observe(v); }); }

  // ── katalog: filtry (żaden nie zostawia pustej listy, bo puste nie są generowane) ──
  var chips = $$('.chip[data-filter]'), minis = $$('#catalog-list .mini');
  var applyFilter = function (f) {
    if (!chips.some(function (c) { return c.dataset.filter === f; })) f = 'all';
    chips.forEach(function (c) { c.setAttribute('aria-pressed', String(c.dataset.filter === f)); });
    minis.forEach(function (m) { m.hidden = !(f === 'all' || m.dataset.cat.split(' ').indexOf(f) >= 0); });
  };
  chips.forEach(function (c) { c.addEventListener('click', function () { applyFilter(c.dataset.filter); track('catalog_filter', c.dataset.filter); }); });
  var HASH_FILTER = { '#games': 'game', '#apps': 'app' };
  var fromHash = function () { if (chips.length && HASH_FILTER[location.hash]) applyFilter(HASH_FILTER[location.hash]); };
  addEventListener('hashchange', fromHash); fromHash();
  $$('a[href="#games"], a[href="#apps"]').forEach(function (a) { a.addEventListener('click', function () { if (chips.length) applyFilter(HASH_FILTER[a.getAttribute('href')]); }); });

  // ── scroll-spy w nawigacji strony głównej ──
  var spyLinks = $$('.nav a[data-spy]'), about = $('#about');
  if (about && $('#featured') && spyLinks.length) {
    var spy = function () { var on = about.getBoundingClientRect().top < innerHeight * 0.4 && about.getBoundingClientRect().bottom > innerHeight * 0.3; spyLinks.forEach(function (a) { a.classList.toggle('active', on && a.dataset.spy === 'about'); }); };
    addEventListener('scroll', spy, { passive: true }); spy();
  } else if (D.body.classList.contains('beta-page')) spyLinks.forEach(function (a) { a.classList.toggle('active', a.dataset.spy === 'beta'); });

  // ── karuzela w hero: strzałki, kropki, klawiatura, przesunięcie palcem; karta z przodu prowadzi na stronę produktu ──
  var car = $('#carousel');
  if (car) {
    var cards = $$('.ccard', car), dots = $$('[data-cdot]'), N = cards.length, active = 0;
    var setActive = function (i) {
      active = ((i % N) + N) % N;
      cards.forEach(function (c, j) { var p = ((j - active) % N + N) % N; if (p === N - 1 && N > 2) p = -1; else if (p > 1) p = 2; c.dataset.pos = String(p); c.setAttribute('aria-hidden', String(p !== 0)); var go = $('.go', c); if (go) go.tabIndex = p === 0 ? 0 : -1; });
      dots.forEach(function (d, j) { d.setAttribute('aria-current', String(j === active)); });
    };
    $('[data-cprev]').addEventListener('click', function () { setActive(active - 1); });
    $('[data-cnext]').addEventListener('click', function () { setActive(active + 1); });
    dots.forEach(function (d) { d.addEventListener('click', function () { setActive(+d.dataset.cdot); }); });
    var swiped = false;
    cards.forEach(function (c) { c.addEventListener('click', function (e) {
      if (swiped) { swiped = false; e.preventDefault(); return; }
      if (e.target.closest('.go')) return;
      if (c.dataset.pos !== '0') { e.preventDefault(); setActive(+c.dataset.i); }
      else { track('carousel_click', (c.dataset.href.match(/([a-z0-9-]+)\/$/) || [])[1], '', 'hero'); location.href = c.dataset.href; }
    }); });
    car.addEventListener('keydown', function (e) { if (e.key === 'ArrowLeft') { e.preventDefault(); setActive(active - 1); } if (e.key === 'ArrowRight') { e.preventDefault(); setActive(active + 1); } if (e.key === 'Enter' && e.target === car) location.href = cards[active].dataset.href; });
    var sx = null, sy = null;
    car.addEventListener('pointerdown', function (e) { sx = e.clientX; sy = e.clientY; }, { passive: true });
    car.addEventListener('pointerup', function (e) { if (sx === null) return; var dx = e.clientX - sx, dy = e.clientY - sy; sx = null; if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) { swiped = true; setActive(active + (dx < 0 ? 1 : -1)); setTimeout(function () { swiped = false; }, 60); } }, { passive: true });
    car.addEventListener('pointercancel', function () { sx = null; }, { passive: true });
    setActive(0);
  }

  // ── przycisk na dole ekranu telefonu: po przewinięciu, znika przy formularzu / głównym CTA i przy klawiaturze ──
  var sticky = $('[data-sticky]');
  if (sticky) {
    var stopEl = $(sticky.dataset.stop), stopSeen = false, typing = false, heroCta = $('#hero-cta') || $('#p-cta'), heroSeen = true;
    var paint = function () { var show = scrollY > 320 && !stopSeen && !heroSeen && !typing; sticky.hidden = false; sticky.classList.toggle('on', show); D.body.classList.toggle('has-sticky', show); };
    if (IO) {
      var sio = new IntersectionObserver(function (es) { es.forEach(function (en) { if (en.target === stopEl) stopSeen = en.isIntersecting; if (en.target === heroCta) heroSeen = en.isIntersecting; }); paint(); }, { threshold: 0.01 });
      if (stopEl) sio.observe(stopEl); if (heroCta && heroCta !== stopEl) sio.observe(heroCta); else heroSeen = false;
    } else heroSeen = false;
    addEventListener('scroll', paint, { passive: true });
    D.addEventListener('focusin', function (e) { typing = /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName); paint(); });
    D.addEventListener('focusout', function () { typing = false; paint(); });
  }

  // ── formularz testerów ──
  var form = $('#join-form');
  if (form && FW.products) initForm();

  function initForm() {
    var P = FW.products, q = new URLSearchParams(location.search), place = form.dataset.place || 'form';
    var el = { title: $('#jf-title'), lead: $('#jf-lead'), pick: $('#jf-pick'), icon: $('#jf-icon'), name: $('#jf-name'), plat: $('#jf-plat'), change: $('#jf-change'), apps: $('#jf-apps'),
               future: $('#jf-future-row'), email: $('#jf-email'), submit: $('#jf-submit'), label: $('#jf-submit-label'), note: $('#jf-note'), ok: $('#jf-success'),
               okTitle: $('#jf-ok-title'), okText: $('#jf-ok-text'), okActions: $('#jf-ok-actions'), again: $('#jf-again'), choice: $('#jf-choice') };
    var defaults = { title: el.title && el.title.textContent, lead: el.lead && el.lead.textContent, label: el.label.textContent, note: el.note.innerHTML };
    var sum = $('summary', el.apps); defaults.sum = sum.textContent;
    var t0 = Date.now(), busy = false, started = false;
    var appInputs = $$('input[name=app]', form), platInputs = $$('input[name=platform]', form), intentInputs = $$('input[name=intent]', form);
    var apps = function () { return appInputs.filter(function (i) { return i.checked; }).map(function (i) { return i.value; }); };
    var plats = function () { return platInputs.filter(function (i) { return i.checked; }).map(function (i) { return i.value; }); };
    var intent = function () { var r = intentInputs.filter(function (i) { return i.checked; })[0]; return r ? r.value : 'beta'; };
    var PN = { ios: 'iPhone', android: 'Android' };

    // parametry adresu: ?app=turniej&platform=android&intent=launch
    var qa = q.get('app'), qp = q.get('platform'), qi = q.get('intent');
    if (qa === 'weight-tracker') qa = 'tare';
    if (qa && P[qa]) { appInputs.forEach(function (i) { i.checked = i.value === qa; }); form.future.checked = false; }
    if (qp === 'both') platInputs.forEach(function (i) { i.checked = true; });
    else if (qp === 'ios' || qp === 'android') platInputs.forEach(function (i) { i.checked = i.value === qp; });
    if (qi === 'launch') intentInputs.forEach(function (i) { i.checked = i.value === 'launch'; });
    if (D.body.classList.contains('beta-page')) track('beta_page_view', qa && P[qa] ? qa : '', qp || '', qi || '');

    var say = function (html, cls) { el.note.className = 'note ' + (cls || ''); el.note.innerHTML = html; };
    var directLinks = function (list, pl) {
      // otwarte bety dla wyboru: natychmiastowe przejście do instalacji
      var out = [];
      (list.length ? list : Object.keys(P)).forEach(function (s) {
        ['ios', 'android'].forEach(function (k) { if (P[s][k + '_url'] && (!pl.length || pl.indexOf(k) >= 0)) out.push({ slug: s, plat: k, url: P[s][k + '_url'], name: P[s].n }); });
      });
      return out.slice(0, 4);
    };
    var refresh = function () {
      var a = apps(), pl = plats(), it = intent(), one = a.length === 1 ? P[a[0]] : null;
      $$('.hint-android', form).forEach(function (h) { h.classList.toggle('show', pl.indexOf('android') >= 0 && it === 'beta'); });
      el.future.hidden = it !== 'beta';
      if (el.choice) $$('button', el.choice).forEach(function (b) { var c = b.dataset.choice; b.setAttribute('aria-pressed', String(c === 'both' ? pl.length === 2 : (pl.length === 1 && pl[0] === c))); });
      if (one) {
        el.pick.hidden = false; el.icon.src = FW.root + one.i; el.name.textContent = one.n;
        el.plat.textContent = pl.length ? T('Selected platform: ', 'Wybrana platforma: ') + pl.map(function (k) { return PN[k]; }).join(' + ') : T('Pick your phone below', 'Wybierz telefon poniżej');
      } else el.pick.hidden = true;
      var title, label, lead = defaults.lead;
      if (it === 'launch') {
        title = one ? T('Hear when ' + one.n + ' launches', 'Daj znać o premierze: ' + one.n) : T('Hear about launches', 'Daj znać o premierach');
        label = T('Notify me at launch', 'Powiadom mnie o premierze');
        lead = T('One e-mail when it comes out. No test invitations, no newsletter.', 'Jeden mail, gdy wyjdzie. Bez zaproszeń do testów i bez newslettera.');
      } else if (one) {
        title = T('Join the ' + one.n + ' test', 'Dołącz do testów ' + (one.t === 'game' ? 'gry ' : 'aplikacji ') + one.n);
        label = T('I want to test ' + one.n, 'Chcę testować ' + one.n);
        var d = directLinks(a, pl);
        if (d.length) lead = T('The ' + one.n + ' beta is open: you can install it right away, no form needed. Leave your e-mail if you also want news about it.', 'Beta ' + one.n + ' jest otwarta: możesz zainstalować ją od razu, bez formularza. Zostaw adres, jeśli chcesz też dostawać o niej wiadomości.');
      } else { title = defaults.title; label = defaults.label; }
      if (el.title) el.title.textContent = title;
      if (el.lead) {
        el.lead.textContent = lead;
        var dl = one && it === 'beta' ? directLinks(a, pl) : [];
        dl.forEach(function (x) { var b = D.createElement('a'); b.className = 'link direct'; b.href = x.url; b.rel = 'noopener'; b.textContent = T('Install now', 'Zainstaluj teraz') + ' (' + (x.plat === 'ios' ? 'TestFlight' : 'Google Play') + ')'; b.dataset.ev = x.plat === 'ios' ? 'testflight_click' : 'google_play_click'; b.dataset.app = x.slug; b.dataset.plat = x.plat; b.dataset.place = place + '_form'; el.lead.appendChild(D.createTextNode(' ')); el.lead.appendChild(b); });
      }
      el.label.textContent = label;
      sum.textContent = a.length ? T('Chosen: ', 'Wybrane: ') + a.map(function (x) { return P[x].n; }).join(', ') + T(' (tap to change)', ' (dotknij, żeby zmienić)') : defaults.sum;
    };
    appInputs.forEach(function (i) { i.addEventListener('change', function () { if (i.checked) track('beta_product_select', i.value, '', place); refresh(); }); });
    platInputs.forEach(function (i) { i.addEventListener('change', function () { if (i.checked) track('beta_platform_select', '', i.value, place); refresh(); }); });
    intentInputs.forEach(function (i) { i.addEventListener('change', refresh); });
    el.change.addEventListener('click', function () { el.apps.open = true; el.apps.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' }); var f = $('input', el.apps); if (f) f.focus({ preventScroll: true }); });
    if (el.choice) $$('button', el.choice).forEach(function (b) { b.addEventListener('click', function () {
      var c = b.dataset.choice; platInputs.forEach(function (i) { i.checked = c === 'both' || i.value === c; });
      track('beta_platform_select', '', c, place + '_choice'); refresh(); el.email.focus();
    }); });
    form.addEventListener('focusin', function () { if (!started) { started = true; track('beta_form_start', apps()[0] || '', plats()[0] || '', place); } });
    refresh();

    var fail = function (reason, a, pl) {
      track('beta_signup_error', reason, '', place);
      var d = directLinks(a, pl), extra = '';
      if (d.length && intent() === 'beta') extra = ' ' + T('Open betas need no sign-up: ', 'Otwarte bety nie wymagają zapisu: ') + d.map(function (x) { return '<a href="' + x.url + '" rel="noopener" data-ev="testflight_click" data-app="' + x.slug + '" data-plat="' + x.plat + '" data-place="' + place + '_error">' + x.name + '</a>'; }).join(', ') + '.';
      var mail = '<a href="mailto:' + FW.contact + '">' + FW.contact + '</a>';
      say((reason === 'offline' ? T('No connection. Check your network and try again.', 'Brak połączenia. Sprawdź sieć i spróbuj ponownie.')
        : T('The sign-up isn\'t working right now. Try again in a moment or write to ', 'Zapis chwilowo nie działa. Spróbuj za chwilę albo napisz na ') + mail + '.') + extra, 'err');
    };
    var post = function (path, body, extraHeaders) {
      var ctl = 'AbortController' in window ? new AbortController() : null, timer = setTimeout(function () { if (ctl) ctl.abort(); }, 10000);
      var headers = { apikey: FW.sb[1], Authorization: 'Bearer ' + FW.sb[1], 'Content-Type': 'application/json' };
      Object.keys(extraHeaders || {}).forEach(function (k) { headers[k] = extraHeaders[k]; });
      return fetch(FW.sb[0] + path, { method: 'POST', headers: headers, body: JSON.stringify(body), signal: ctl ? ctl.signal : undefined })
        .then(function (r) { clearTimeout(timer); return r.text().then(function (txt) { var data = null; try { data = JSON.parse(txt); } catch (e) {} return { status: r.status, data: data }; }); }, function (e) { clearTimeout(timer); throw e; });
    };
    var success = function (state, a, pl, it) {
      track(it === 'launch' ? 'launch_signup_success' : 'beta_signup_success', a[0] || 'all', pl.join('+'), place);
      var d = it === 'beta' ? directLinks(a, pl) : [];
      el.okTitle.textContent = T('You\'re on the list!', 'Jesteś na liście!');   // ten sam ekran dla nowego i ponownego zapisu: odpowiedź nie zdradza, czy adres już był
      el.okText.textContent = it === 'launch'
        ? T('Thanks! You\'ll get one e-mail when it launches.', 'Dziękuję! Dostaniesz jednego maila, gdy będzie premiera.')
        : T('Thank you for joining the Firewisp crew. When tests of what you picked are available, you\'ll get an invitation.', 'Dziękuję za dołączenie do ekipy Firewisp. Gdy testy wybranego produktu będą dostępne, otrzymasz zaproszenie.')
          + (d.length ? ' ' + T('These are open already:', 'Te są otwarte już teraz:') : '');
      el.okActions.innerHTML = '';
      d.forEach(function (x, i) { var b = D.createElement('a'); b.className = 'btn btn-sm' + (i === 0 ? ' btn-primary' : ''); b.href = x.url; b.rel = 'noopener'; b.textContent = T('Install ', 'Zainstaluj ') + x.name; b.dataset.ev = x.plat === 'ios' ? 'testflight_click' : 'google_play_click'; b.dataset.app = x.slug; b.dataset.plat = x.plat; b.dataset.place = place + '_success'; el.okActions.appendChild(b); });
      form.hidden = true; if (el.choice) el.choice.hidden = true; el.ok.hidden = false; el.ok.focus({ preventScroll: true });
      el.ok.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' });
    };
    el.again.addEventListener('click', function () { el.ok.hidden = true; form.hidden = false; if (el.choice) el.choice.hidden = false; say(defaults.note, ''); el.email.value = ''; el.email.focus(); t0 = Date.now(); });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (busy) return;                                             // ochrona przed wielokrotnym wysłaniem
      if (form.website.value) { say(defaults.note, ''); return; }   // pole-pułapka dla botów
      var email = el.email.value.trim(), a = apps(), pl = plats(), it = intent();
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(email) || email.length > 254) { say(T('That e-mail doesn\'t look right.', 'Ten adres nie wygląda poprawnie.'), 'err'); el.email.setAttribute('aria-invalid', 'true'); el.email.focus(); return; }
      el.email.removeAttribute('aria-invalid');
      if (it === 'beta' && !pl.length) { say(T('Tell me which phone you have: iPhone, Android or both.', 'Zaznacz, jaki masz telefon: iPhone, Android albo oba.'), 'err'); platInputs[0].focus(); return; }
      if (Date.now() - t0 < 1500) { say(T('That was quick. Press the button once more.', 'Szybko poszło. Naciśnij przycisk jeszcze raz.'), 'err'); return; }
      if (!navigator.onLine) { fail('offline', a, pl); return; }
      var intents = [it]; if (it === 'beta' && form.future.checked) intents.push('future_tests');
      busy = true; el.submit.disabled = true; el.submit.setAttribute('aria-busy', 'true');
      say(T('Signing you up…', 'Zapisuję…'), 'busy'); track('beta_form_submit', a[0] || 'all', pl.join('+'), place);
      var done = function () { busy = false; el.submit.disabled = false; el.submit.removeAttribute('aria-busy'); };
      var source = ('site:' + place + (campaign() ? ':' + campaign() : '')).slice(0, 40);
      var keys = a.map(function (s) { return P[s].k || s; });   // nazwy apek tak, jak zna je baza i automat mailowy
      post('/rest/v1/rpc/beta_signup', { p_email: email, p_lang: FW.lang, p_ios: pl.indexOf('ios') >= 0, p_android: pl.indexOf('android') >= 0, p_apps: keys, p_intents: intents, p_source: source, p_utm: utm || {} })
        .then(function (r) {
          if (r.status === 200) return r.data === 'updated' ? 'updated' : 'created';
          if (r.status === 404) {   // baza bez migracji 20261218: zapis po staremu, sam wiersz w tabeli
            return post('/rest/v1/beta_signups', { email: email, source: 'site', lang: FW.lang, ios: pl.indexOf('ios') >= 0, android: pl.indexOf('android') >= 0, apps: keys, consent: true }, { Prefer: 'return=minimal' })
              .then(function (r2) { if (r2.status === 201) return 'created'; if (r2.status === 409) return 'updated'; throw { status: r2.status }; });
          }
          throw { status: r.status };
        })
        .then(function (state) { done(); success(state, a, pl, it); })
        .catch(function (err) { done(); fail(err && err.status ? 'http_' + err.status : 'network', a, pl); });
    });
  }
})();
