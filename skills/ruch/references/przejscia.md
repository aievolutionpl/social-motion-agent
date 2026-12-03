# Przejścia: czas, krzywa, dźwięk

Około 30 przejść w pięciu rodzinach. Czasy przy 30 fps. Dźwięk to id z `SOUND EFFECTS/index.json` (`studio.py sfx find ...`), gain 0,3–0,5, pod lektorem 0,25–0,35. W filmie używaj najwyżej tylu rodzajów przejść, ile podaje `studio.py ruch density` (zwykle 1 + czas/6 s, max 5) i powtarzaj je jako motyw.

Reguła startu dźwięku: whoosh 0,05–0,1 s **przed** ruchem, impact/pop **na** klatce zatrzymania.

## Kształt (obiekt niesie zmianę sceny)

| # | Przejście | Kiedy | Czas | Krzywa | Dźwięk |
|---|---|---|---|---|---|
| 1 | Obiekt rośnie i staje się tłem następnej sceny | produkt → świat produktu | 0,5–0,8 s | heavy | `whoosh-cinematic` |
| 2 | Maska koła z punktu akcji | klik, dotknięcie, kropka | 0,4–0,6 s | land | `pop` → `sfx-swoosh` |
| 3 | Kształt przelatuje i zasłania (wipe obiektem) | energia, rolki | 0,25–0,35 s | whip | `fast-whoosh-118248` |
| 4 | Morph kształtu (kulka → kropka, ikona → przycisk) | logo, CTA | 0,5–0,7 s | settle | `pop-2` |
| 5 | Pasy / klocki wjeżdżają nierówno (lider + reakcja) | listy, rozdziały | 0,5–0,8 s | land + `leaderOffsets` | `swipes` |
| 6 | Rozdarcie / przecięcie | kontrast przed/po | 0,3–0,5 s | whip | `paper-crumble-1` |

## Kamera

| # | Przejście | Kiedy | Czas | Krzywa | Dźwięk |
|---|---|---|---|---|---|
| 7 | Whip pan z kierunkowym blurem, cięcie w najszybszej klatce | zmiana tematu | 0,2–0,3 s | whip | `cool-whip-a` |
| 8 | Push-in w detal → detal staje się nową sceną | z ogółu do szczegółu | 0,6–1,0 s | heavy | `zoom-by` |
| 9 | Zoom-out odsłania kontekst | rezultat, „cały obraz” | 0,8–1,2 s | land | `cloud-sweep` |
| 10 | Przejazd przez obiekt (fly-through) | świat 3D, warstwy | 0,5–0,8 s | whip | `space-woosh` |
| 11 | Obrót/przechył świata (roll ≤ 8°) | energia, dynamika | 0,3–0,5 s | whip | `speed-swoosh` |
| 12 | Kamera podąża za liderem do nowej sceny | ciągłość, explainery | 0,6–1,0 s | land | brak lub cichy `woosh-2` |
| 13 | Match move: ten sam ruch kamery przechodzi w nowe ujęcie | montaż ujęć | 0,3 s | ciągła | brak |

## Światło

| # | Przejście | Kiedy | Czas | Krzywa | Dźwięk |
|---|---|---|---|---|---|
| 14 | Flash biały (1–2 klatki, ≤ 3 na film) | uderzenie, hook | 0,05–0,07 s | brak | `cinematic-impact` |
| 15 | Przejście przez światło (prześwietlenie → nowa scena) | elegancja, premium | 0,4–0,6 s | float | `whsh-quick-whoosh-soft` |
| 16 | Light sweep po powierzchni | logo, produkt | 0,6–0,9 s | land | `delay-swoosh` |
| 17 | Zgaszenie do czerni i zapalenie | rozdział, pauza | 0,5–0,8 s | exit / land | `power-down-swoosh` |
| 18 | Glitch / chromatic (≤ 6 klatek) | tech, awaria | 0,1–0,2 s | stepTime | `glitch-2` |

## Tekst

| # | Przejście | Kiedy | Czas | Krzywa | Dźwięk |
|---|---|---|---|---|---|
| 19 | Słowo wchodzi z rozmycia, litery od lidera | puenta, tytuł | 0,5–0,8 s | land + `overlap` | `dsgnwhsh-quick-whoosh-soft` |
| 20 | Słowo rośnie do pełnego kadru i staje się tłem | hook | 0,4–0,6 s | heavy | `impt-small-hit-drum` |
| 21 | Słowo spada i ląduje z ugięciem | zabawa | 0,5–0,7 s | bounce | `pop` |
| 22 | Pisanie / licznik cyfr | dane, komendy | wg znaków | step | `keyboard-typing` / `digital-count` |
| 23 | Podmiana słowa w miejscu (slot, flip) | warianty, „zamiast X → Y” | 0,25–0,4 s | whip | `click-3` |
| 24 | Zdanie rozsuwa się i odsłania obraz | odsłonięcie | 0,5–0,7 s | land | `whoosh-cinematic` |

## Cięcie

| # | Przejście | Kiedy | Czas | Krzywa | Dźwięk |
|---|---|---|---|---|---|
| 25 | Twarde cięcie na uderzeniu / słowie | domyślne w rolkach | 0 | — | bit lub nic |
| 26 | Cięcie w ruchu (ruch zaczyna się w A, kończy w B) | ciągłość | 0 | ta sama krzywa w obu | `woosh-1` |
| 27 | J-cut / L-cut (dźwięk wyprzedza lub zostaje) | lektor, narracja | 0,3–0,6 s dźwięku | — | z materiału |
| 28 | Smash cut do ciszy | kontrast, puenta | 0 | — | wycięcie muzyki na 0,3–0,6 s |
| 29 | Jump cut na tym samym kadrze (zoom 8–15%) | talking head | 0 | — | brak |
| 30 | Split / stack: nowa scena wjeżdża obok starej | porównanie | 0,4–0,6 s | land | `double-swipe` |

## Dobór

- Energia: 3, 7, 14, 20, 25. Ciężar: 1, 8, 17, 20. Spokój/elegancja: 9, 15, 16, 19, 26. Zabawa: 4, 21, 23. Napięcie: 8, 17, 28.
- Przejście ma motywację w kadrze (obiekt, kierunek, słowo). Przejście „bo trzeba przejść” wytnij i zostaw cięcie.
