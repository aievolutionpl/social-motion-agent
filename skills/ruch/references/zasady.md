# Zasady ruchu: liczby i kod

Liczby to punkty startowe przy 30 fps. Ostateczny czas ustalasz na klatkach i w ruchu. Helpery: `templates/motion-helpers.js` (sekcja RUCH). Odpowiedniki GSAP podano dla scen na osi GSAP.

## Zasada nadrzędna

Żadne dwa ruchy w ujęciu nie mają tej samej krzywej, czasu i startu, chyba że to celowe (np. dwa elementy jednej bryły albo świadomy rytm na bit). Kontrola: wypisz tabelę ruchów ujęcia (element · krzywa · czas · start). Jeśli dwa wiersze są identyczne, zmień co najmniej jedną z trzech wartości albo zapisz, dlaczego to celowe.

Wszystkie czasy trzymaj w jednym obiekcie na górze sceny:

```js
const T = { titleIn: 0.4, titleDur: 0.62, cardsIn: 0.9, whip: 3.2, whipDur: 0.26, hold: 1.4 };
```

## 1. Krzywe ruchu

| Profil | Kiedy | Helper | GSAP | Czas |
|---|---|---|---|---|
| lądowanie | wjeżdża i staje na miejscu | `RUCH.land` | `power4.out` | 0,45–0,7 s |
| osiadanie | lekki element, jedno małe przeregulowanie (≤ 4%) | `RUCH.settle` / `stepSpring` ζ 0,6–0,75 | `back.out(1.4)` | 0,5–0,8 s |
| ciężar | cofnięcie ~6%, wolny rozpęd, pewny stop | `RUCH.heavy` | `power3.inOut` + krótki tween wstecz | 0,8–1,4 s |
| smagnięcie | przejście, szybki przejazd | `RUCH.whip` | `expo.inOut` | 0,18–0,35 s |
| unoszenie | spokój, idle, tło | `RUCH.float` | `sine.inOut` | 3–6 s cyklu, 2–6 px |
| UI | przycisk, ikona, licznik | `RUCH.pop` | `back.out(2.2)` | 0,3–0,5 s |
| wyjście | znika | `RUCH.exit` | `power2.in` | 55–65% czasu wejścia |
| odbicie | piłka, naklejka, spadający obiekt | `bounce()` + `squashStretch()` | osobny tween lotu na odbicie | wysokość × 0,45–0,6, lot × √ratio |

Dystans też ma znaczenie: 24 px to drgnięcie, nie wejście. Wejście z dołu to zwykle 6–12% wysokości kadru, ciężki obiekt może jechać dalej i wolniej.

## 2. Nakładanie (overlap i follow-through)

- Część zależna (podpis pod tytułem, cień, ikona w karcie, włosy, uchwyt) rusza 2–4 klatki po głównej i kończy 10–20% później: `overlap(t, start, dur, curve, { lagFrames: 3, stretch: 1.15 })`.
- Lekkie dodatki przeregulowują po zatrzymaniu bryły (osiadanie), ciężkie nie.
- Przy wyjściu kolejność odwrotna: najpierw dodatki, na końcu bryła.

## 3. Rozmycie z prędkości

- Rozmywaj tylko to, co w tej klatce przesuwa się szybciej niż ~1/3 swojego rozmiaru: `directionalBlur(speedAmount(t, start, dur, curve, { distance, peak }))`.
- Smuga wzdłuż kierunku ruchu, maksimum w najszybszej klatce, zero w spoczynku. Zdejmij filtr przy 0 (wydajność, ostrość).
- Tekst wchodzący „z rozmycia”: rozmycie maleje razem z postępem krzywej, nie liniowo w czasie.
- Rozmycie całego kadru tylko jako maska cięcia (≤ 4 klatki).

## 4. Kolejność (lider i reakcja)

- Jeden element prowadzi (największy, najważniejszy albo ten, o którym mówi lektor). Reszta reaguje: `leaderOffsets(start, n, { leadGap: 0.12, min: 0.05, max: 0.16, seed })`.
- Odstępy nierówne, ale deterministyczne (hash, nie `Math.random`). W GSAP: `stagger: (i) => offsets[i] - offsets[0]`.
- Przy siatkach licz odstęp od punktu lidera (odległość), nie od indeksu w DOM.

## 5. Kamera

- Kamera nigdy nie stoi idealnie: dryf 1–5% skali lub 4–12 px na 3 s (`cameraDrift`).
- W obrębie ujęcia dryf idzie w jednym kierunku i nie zawraca. Zmiana kierunku, zoom-out po zoom-in lub nagły stop tylko na cięciu albo na uderzeniu.
- Duże ruchy kamery (`shotCamera`) motywuj treścią: kamera jedzie tam, gdzie dzieje się coś nowego.

## 6. Emocja

| Profil | Tempo (mnożnik czasów) | Krzywe | Trzymanie | Kamera |
|---|---|---|---|---|
| energia | × 0,8 | whip, land, pop | ~0,6 s | szybki dryf, cięcia na uderzeniach |
| ciężar / pewność | × 1,3 | heavy, land | ~1,2 s | wolny push-in, nisko |
| spokój | × 1,5 | float, settle | ~1,6 s | ledwo widoczny dryf |
| elegancja | × 1,25 | land, float | ~1,4 s | powolny tor po łuku |
| zabawa | × 0,9 | settle, pop, bounce | ~0,8 s | lekkie podskoki na akcentach |
| napięcie | × 1,1 | heavy, whip | ~0,9 s | stały push-in, ucięcie na uderzeniu |

## 12 zasad animacji w kodzie

| Zasada | W kodzie |
|---|---|
| Squash & stretch | `squashStretch(a)` z zachowaniem objętości; ugięcie tylko w styku, stretch w szybkim locie |
| Antycypacja | `RUCH.heavy` (cofnięcie przed ruchem) albo 2–4 klatki skurczu przed skokiem |
| Inscenizacja | jedna rzecz naraz w centrum uwagi; tło przygaszone lub wolniejsze |
| Na wprost / poza do pozy | czyste funkcje `t` z kluczami; symulacje liczone deterministycznie z `t` |
| Follow-through i overlap | `overlap()`, osiadanie dodatków |
| Slow in / slow out | krzywa z profilu, nie `linear` (wyjątek: przewijanie, taśma, licznik) |
| Łuki | x i y na różnych krzywych (np. x `land`, y fizyka) → tor po łuku, nie po prostej |
| Akcja drugoplanowa | cień, odbłysk, drobne cząstki reagują na główny ruch |
| Timing | czasy z tabeli profilu × tempo emocji; wszystko w `T` |
| Przesada | ±10–20% ponad realizm na akcentach, nigdy na wszystkim |
| Bryła | cienie i światło spójne z kierunkiem; skala w perspektywie |
| Urok | jedna wyrazista sygnatura ruchu na film, powtarzana jako motyw |

## Sprężyny, łuki, klatkowanie

- Sprężyna: `stepSpring(t, t0, zeta, omega)`; ζ 0,5 = sprężysto, 0,75 = spokojnie, ≥ 0,9 = bez przeregulowania. Większa ω = szybciej.
- Zmieniający się cel: `springTimeline(t, [[t0, v0], [t1, v1]])` zamiast przerywania tweenów.
- Klatkowanie (ręczny, stop-motion feel): licz stan z `stepTime(t, 12)`; tła i kamerę zostaw płynne, żeby nie migotały.
