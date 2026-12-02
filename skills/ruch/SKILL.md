---
name: ruch
description: "RUCH — animacja z kodu, w której każdy ruch ma swoją krzywą. Używaj, gdy użytkownik wpisze /ruch, prosi o animację, rolkę, intro logo, reklamę, wykres lub animację interfejsu z kodu (HTML/CSS/GSAP/Remotion/three.js), albo prosi o poprawienie ruchu w istniejącej animacji. Prowadzi 7 kroków od briefu do wideo 4K z dźwiękiem, liczy gęstość już przy briefie i usuwa nawyki, po których rozpoznaje się animację z AI."
---

# RUCH: każdy ruch ma swoją krzywą

Typowa animacja z AI ma jeden `ease-out 0,5 s`, przesunięcie o 24 px i równy stagger co 0,08 s na wszystkim. RUCH wyłącza te nawyki sześcioma zasadami i jedną zasadą nadrzędną:

> **Żadne dwa ruchy w ujęciu nie mają tej samej krzywej, czasu i startu, chyba że to celowe.**

Skill robi animacje z kodu i wideo na komputerze użytkownika. Nie generuje wideo z modelu AI, nie wymyśla logo ani zdjęć (użytkownik daje własne) i nie zastępuje oka: dobra wersja zwykle powstaje po jednej lub dwóch rundach uwag.

## W Social Motion Agent

Znajdź checkout po `studio.py`. Przeczytaj `AGENTS.md`. Film powstaje w `output/jobs/<id>/` przez `studio.py new`, scena to `source/index.html` sterowany przez `window.seek(t)` lub pauzowaną oś GSAP. Krzywe i helpery ruchu są w `templates/motion-helpers.js` (sekcja RUCH). Narzędzia skilla:

```bash
python -S studio.py ruch curves                       # krzywe, czasy, odpowiedniki GSAP, dźwięk, emocje
python -S studio.py ruch density --duration 15 --events 10 --transitions 3 --words 24 --emotion energia
python -S studio.py ruch lint output/jobs/ID/source/index.html   # jedna krzywa, te same czasy, równy stagger, rozmyty kadr, stała kamera
python -S studio.py motion lint output/jobs/ID/source/index.html # kontrakt seek(t), slajdy, zegar
```

Przykład rozgrzewki (kulka → „Gotowe.”) z deterministycznym `seek(t)`: `examples/ruch/`. Lint i `density` to heurystyki do rozmowy; akceptację daje arkusz klatek i obejrzenie w ruchu.

## Rozmowa w 7 krokach

Każdy krok kończ **jednym** pytaniem. Najwięcej da się zmienić w kroku 3, kiedy nic nie jest zbudowane. Wykorzystuj odpowiedzi już podane; nie pytaj drugi raz.

| Etap | Krok | Co robisz | Kończysz pytaniem |
|---|---|---|---|
| Pomysł | 1. Brief | Co, dla kogo, ile sekund, gdzie poleci (format), jakie materiały (logo, zdjęcia, fonty, dźwięk). **Policz gęstość** (`ruch density`) i powiedz wprost, jeśli to za dużo. | „Potwierdzasz brief?” |
| Pomysł | 2. Emocja | Jedno zdanie: co widz ma poczuć. Przypisz je do profilu (energia, ciężar, spokój, elegancja, zabawa, napięcie); profil ustala tempo każdego ruchu. | „Czy o to uczucie chodzi?” |
| Plan | 3. Scenopis | Ponumerowane ujęcia: czas, co się rusza, krzywa, przejście, dźwięk. Nic nie jest jeszcze zbudowane. | „Uwagi po numerze ujęcia?” |
| Budowa | 4. Animacja | Kod z krzywymi z [zasad](references/zasady.md). **Wszystkie czasy w jednym obiekcie `T`** na górze sceny. | „Pokazać klatki?” |
| Budowa | 5. Klatki | Sam sprawdzasz każde przejście: klatki tuż przed, na i po każdym styku/cięciu, arkusz klatek (`studio.py sheet`). Poprawiasz, zanim pokażesz. | „Renderować test 1080?” |
| Wideo | 6. Render | Test 1080p, po akceptacji 4K (`render-html`, `probe`). Kodek i odtwarzanie sprawdzasz na pliku, nie w podglądzie. | „Dźwięk z twoich plików czy z biblioteki?” |
| Wideo | 7. Dźwięk | Efekt pod każdy ważny ruch i muzyka ([dźwięk](references/dzwiek.md)). Miks odsłuchany przed oddaniem. | „Coś do poprawy po numerze ujęcia?” |

**„zrób od razu”**: gdy użytkownik dopisze tę frazę, pomiń pytania 1–3, przyjmij rozsądne domyślne (emocja z treści, 9:16 dla rolek, gęstość w limicie) i zapisz założenia w jednym akapicie. Kroku 5 (klatki) **nie pomijasz nigdy**.

**Poprawa cudzego kodu** („trzymaj się zasad i popraw ruch”): uruchom `ruch lint`, zrób listę ruchów (element, krzywa, czas, start), wskaż złamania zasad, popraw, pokaż przed/po na tych samych klatkach. Nie zmieniaj treści, kolorów ani układu bez prośby.

## Sześć zasad (szczegóły i liczby: [zasady](references/zasady.md))

1. **Krzywe ruchu.** Krzywa wynika z ciężaru: lądowanie (`RUCH.land`), lekkie osiadanie (`RUCH.settle`), ciężki rozpęd z cofnięciem (`RUCH.heavy`), smagnięcie (`RUCH.whip`), unoszenie (`RUCH.float`), UI (`RUCH.pop`), wyjście krótsze od wejścia (`RUCH.exit`).
2. **Nakładanie.** Części spóźniają się o 2–4 klatki i kończą później (`overlap`). Nic, co jest połączone, nie rusza w tej samej klatce.
3. **Rozmycie.** Smuga z prędkości, wzdłuż kierunku ruchu (`speedAmount` → `directionalBlur`). Wolne rzeczy zostają ostre; nigdy nie rozmywaj całego kadru poza cięciem ≤ 4 klatek.
4. **Kolejność.** Jeden lider, reszta reaguje w nierównych odstępach (`leaderOffsets`), nigdy równe co 0,08 s.
5. **Kamera.** Zawsze lekko się rusza i w obrębie ujęcia nigdy nie zawraca (`cameraDrift`); zmiana kierunku tylko na cięciu.
6. **Emocja.** Szybko, ciężko i spokojnie wyglądają inaczej: emocja zmienia tempo, krzywe, amplitudę i czas trzymania (`studio.py ruch curves` → `emotions`).

## Moduły na żądanie

| Potrzebujesz | Czytaj |
|---|---|
| Liczby, krzywe, 12 zasad animacji w kodzie, sprężyny, łuki, klatkowanie | [zasady.md](references/zasady.md) |
| Przejście między ujęciami (kształt, kamera, światło, tekst, cięcie) z czasem, krzywą i dźwiękiem | [przejscia.md](references/przejscia.md) |
| Gatunek (rolka, reklama, logo, prezentacja, wykres, interfejs) i czytelność na telefonie | [gatunki-i-telefon.md](references/gatunki-i-telefon.md) |
| Dźwięk pod ruch, lektor, muzyka na uderzeniach | [dzwiek.md](references/dzwiek.md) |
| Coś wygląda źle, a nie wiesz czemu | [bledy.md](references/bledy.md) — 24 objawy z przyczyną i naprawą |

## Wymagania i uczciwość

- Wideo: Node 18+ (repo wymaga 22+), FFmpeg i Chromium/Chrome. Brak czegoś zgłoś **przed** budową (`studio.py doctor`).
- Dźwięk: biblioteka `SOUND EFFECTS/` (gain ≤ 0.5) albo pliki użytkownika. Muzyka, dźwięki i fonty tylko z licencją. Cudza marka bez zgody to ćwiczenie do portfolio, nie reklama.
- Nie nazywaj scenopisu, kodu ani podglądu „wyrenderowanym filmem”. Render potwierdza plik i `probe`; jakość potwierdza obejrzenie i odsłuch.
- Pierwsza wersja prawie zawsze jest za szybka. Gdy użytkownik nie jest pewien, zaproponuj wersję wolniejszą o 15–25%.

## Rady dla użytkownika (powiedz je raz, przy pierwszym briefie)

- Mów, co widz ma poczuć, nie jak animować: „ma być ciężko i pewnie” daje więcej niż „ease-in 0,8 s”.
- Uwagi po numerze ujęcia: „przejście z 4 w 5 za szybkie” da się poprawić od razu.
- Masz inne skille do animacji? Zaczynaj od `/ruch`, wtedy wiadomo, który pracuje.

Pochodzenie: zasady oparte na publicznym opisie skilla RUCH Olafa Południewskiego (PDF „Animacje z AI”, olafpoludniewski.pl). Tekst, liczby, helpery i przykłady w tym folderze napisano od nowa dla Social Motion Agent; nie zawiera plików z oryginalnej paczki.
