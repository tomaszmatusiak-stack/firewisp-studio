# Strona Firewisp Studio: obsługa

Stan na 18.12.2026 (gałąź `testerzy`). Strona jest statyczna; wszystko generuje jedno polecenie:

```bash
python3 tools/build_site.py
```

Polecenie kończy się wierszem `links ok: …`. Jeśli brakuje pliku, linku albo pola w konfiguracji, przerywa z opisem błędu i niczego nie publikuje.

## Gdzie co jest

| Plik | Rola |
|---|---|
| `src/products.json` | **jedyne źródło danych o produktach** (nazwy, opisy PL/EN, platformy, statusy, linki, grafiki) |
| `src/site.json` | adres strony, kontakt, GoatCounter, adres i klucz publiczny Supabase |
| `src/index.html`, `src/beta.html`, `src/privacy.html`, `src/feedback.html` | szablony stron (PL i EN w jednym pliku, `data-l="pl"` / `data-l="en"`) |
| `tools/parts.py` | komponenty wyliczane z konfiguracji: plakietki, przyciski, karty, formularz, nagłówek, stopka |
| `tools/build_site.py` | generator stron, SEO, mapa strony, kontrola linków |
| `assets/fw.js` | zachowanie strony: formularz, zdarzenia, karuzela, filtry |
| `assets/play-cta.js` | zaproszenie do testów na stronach gier w przeglądarce |

Plików `index.html`, `pl/…`, `<produkt>/index.html`, `sitemap.xml`, `assets/products.js`, `assets/og/*` nie edytuje się ręcznie: powstają z budowania.

## Statusy platform

W `src/products.json` każdy produkt ma `platforms.ios`, `platforms.android`, opcjonalnie `platforms.web`.

| `status` | Znaczenie | Przycisk | Wymagane pole |
|---|---|---|---|
| `open_beta` | otwarta beta | „Dołącz do testów” → prosto do TestFlight / Google Play | `testflight` (iOS) lub `play` (Android); opcjonalnie `limit` |
| `closed_beta` | zamknięte testy, zapisy | „Zapisz się na testy” → formularz z wybranym produktem i platformą | — |
| `soon` | test wkrótce | „Powiadom mnie” → formularz | — |
| `released` | w sklepie | „Pobierz” → sklep | `app_store` (iOS) lub `play` (Android) |
| `dev` | w przygotowaniu | „Powiadom mnie o premierze” | — |
| `planned` | w planie | brak przycisku testów, tylko powiadomienie o premierze | — |
| web: `live` / `prototype` | działa w przeglądarce | „Zagraj bez instalacji” | `url` (np. `play/sushi-rush/`) |

Z tych statusów wynika wszystko: licznik „N otwartych bet” w hero, sekcje strony głównej, plakietki na kartach, filtry katalogu, przyciski na stronie produktu i zaproszenie w grze przeglądarkowej. `limit` pokazuje się jako „limit: N testerów”. To limit linku w App Store Connect, nie liczba wolnych miejsc.

## Otwarcie i zamknięcie naboru

Otwarcie bety na iPhone’a:

```json
"ios": { "status": "open_beta", "testflight": "https://testflight.apple.com/join/XXXXXXXX", "limit": 50 }
```

Zamknięcie naboru (zostają zapisy na listę): `"ios": { "status": "closed_beta" }`.

Premiera (z bety do sklepu), cała zmiana:

```json
"ios": { "status": "released", "app_store": "https://apps.apple.com/app/id0000000000" }
```

Potem `python3 tools/build_site.py`. Produkt sam przechodzi z sekcji „Zagraj przed premierą” do „W sklepach”, a licznik otwartych bet maleje.

## Dodanie produktu

1. Dopisz obiekt w `src/products.json` (najprościej skopiować podobny produkt). Obowiązkowe: `slug`, `name`, `type` (`game` / `app`), `color`, `genre`, `tagline`, `short`, `card_sub`, `tags`, `platforms`, `icon`, `thumb`, `hero`, `og_art`, `intro`, `shots`, `features`, `facts`.
2. Wrzuć grafiki do `assets/` (WebP; ikona 256 px, miniatura 960×600 lub 800×800).
3. `"featured": true` oraz `card` (okładka 720×960) dodają produkt do karuzeli w hero.
4. Kolejność w pliku = kolejność na stronie.
5. `python3 tools/build_site.py`. Powstają `/slug/` i `/pl/slug/`, obrazy do mediów społecznościowych, pakiet prasowy, wpisy w mapie strony.

Jeśli nazwa produktu w bazie testerów ma być inna niż `slug`, dodaj `signup_key` (tak ma Tare: `weight-tracker`).

## Linki do kampanii

Strona docelowa reklam: `https://firewispstudio.com/pl/beta/` (EN: `/beta/`).

| Parametr | Wartości | Działanie |
|---|---|---|
| `app` | slug produktu, np. `turniej` | wybiera produkt, pokazuje nazwę i ikonę, zmienia nagłówek |
| `platform` | `ios`, `android`, `both` | zaznacza telefon |
| `intent` | `beta` (domyślnie), `launch` | `launch` = tylko powiadomienie o premierze |
| `utm_source`, `utm_medium`, `utm_campaign`, `utm_content` | dowolne etykiety | trafiają do zdarzeń konwersji i do zapisu w bazie |

Przykład:

```
https://firewispstudio.com/pl/beta/?app=turniej&platform=android&utm_source=tiktok&utm_medium=paid&utm_campaign=turniej-android&utm_content=film1#join
```

Przełącznik języka zachowuje produkt i wszystkie parametry.

## Zdarzenia w GoatCounter

Ścieżka zdarzenia: `nazwa/produkt/platforma/miejsce`, a przy konwersjach dodatkowo `/@źródło.kampania.treść`. Bez adresów e-mail i bez danych osobowych.

`hero_beta_click`, `beta_page_view`, `beta_product_select`, `beta_platform_select`, `beta_form_start`, `beta_form_submit`, `beta_signup_success`, `beta_signup_error`, `launch_signup_success`, `testflight_click`, `google_play_click`, `app_store_click`, `web_game_start`, `web_game_beta_click`, oraz pomocnicze `catalog_filter`, `carousel_click`.

Na `localhost` GoatCounter niczego nie liczy; do podglądu zdarzeń służy `window.FW_EVENTS` w konsoli.

## Baza zapisów (Supabase)

Formularz wywołuje funkcję `beta_signup` w projekcie Supabase wskazanym w `src/site.json`. Gdy funkcji nie ma, zapisuje po staremu (wiersz w `beta_signups`). Gdy baza nie odpowiada, pokazuje błąd z adresem kontaktowym i linkami do otwartych bet.

Wdrożenie (jednorazowo, w katalogu `~/claude/mobile/firewisp`):

1. Potrzebny jest osobny projekt Supabase `firewisp-studio` (decyzja z 5.11.2026, opis w `docs/beta-automat.md`): ta sama organizacja, Frankfurt, plan Free. Zakłada go właściciel w panelu Supabase. Projekt `iskra`, na który strona wskazuje dziś, jest celowo wstrzymany, więc **formularz na produkcji nie zapisuje, dopóki nowy projekt nie powstanie**. Potem `supabase link --project-ref NOWY_REF`, a adres i klucz publiczny (`sb_publishable_…`) trafiają do `src/site.json`.
2. `supabase db push` wgrywa migrację `supabase/migrations/20261218120000_beta_signup_intents.sql`. Migracja tylko dodaje kolumny `intents`, `utm`, `updated_at` i funkcję `beta_signup`; niczego nie usuwa.
3. Automat mailowy (wymaga konta Resend, można później): `./tool/beta_mailer_deploy.sh …` według `docs/beta-automat.md`. Pomija zapisy „tylko premiera” i rozumie „zapraszaj mnie do przyszłych testów”.
4. `python3 tools/build_site.py` i publikacja strony.

W kodzie strony jest wyłącznie klucz publiczny. Klucza `service_role` nie wolno tam wpisywać.

Intencje zapisu w kolumnie `intents`: `beta` (chce testować), `future_tests` (zaproszenia do przyszłych testów), `launch` (tylko wiadomość o premierze). Wiadomości o premierze nie wysyła jeszcze żaden automat; lista adresów:

```sql
select email, lang, apps from beta_signups where 'launch' = any(intents) and unsubscribed_at is null;
```

## Gry w przeglądarce

Powłoki `play/<gra>/index.html` ładują `assets/products.js` i `assets/play-cta.js`. Skrypt dodaje mały link w pasku nad grą i jedną kartę z zaproszeniem (od drugiej wizyty albo po powrocie na kartę, raz na wizytę; zamknięcie pamiętane 30 dni w przeglądarce). Treść zależy od telefonu i statusu w `products.json`. Skompilowanych plików gier skrypt nie dotyka. `tools/flutter_splash.py` dopisuje te znaczniki przy odświeżaniu powłoki.

## Publikacja

Gałąź `main` = produkcja (GitHub Pages). Zmiany z 18.12.2026 są na gałęzi `testerzy` i czekają na osobną decyzję.
