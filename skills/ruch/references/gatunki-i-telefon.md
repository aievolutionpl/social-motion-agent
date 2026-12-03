# Gatunki i telefon

## Gatunki

| Gatunek | Długość | Struktura | Gęstość i tempo | Uwaga |
|---|---|---|---|---|
| Rolka (Reels/TikTok/Shorts) | 7–30 s | hook ≤ 1,5 s → 2–4 beaty → puenta/CTA | coś widocznie zmienia się co 1,5–3 s; 2–3 rodzaje przejść | pierwsza klatka już się rusza i ma tekst (widz startuje bez dźwięku) |
| Reklama | 6, 15, 30 s | problem → produkt → dowód → CTA | jedno główne zdarzenie na 1,2–2 s | produkt i marka widoczne w pierwszych 3 s; dowody tylko prawdziwe |
| Logo / intro | 2–6 s | antycypacja → akcja → osiadanie → trzymanie ≥ 1 s | 1 sygnatura ruchu, 1 dźwięk główny | logo od użytkownika; nie przerysowuj znaku |
| Prezentacja / explainer | 30–120 s | pytanie → mechanizm krok po kroku → wniosek | 1 nowa informacja naraz; trzymanie ≥ czas czytania | kamera prowadzi, nie slajdy (`motion lint`) |
| Wykresy / dane | 5–20 s na wykres | oś → dane rosną od lidera → podświetlenie wniosku | liczby rosną `land`, nie liniowo; wartość końcowa trzyma ≥ 1,5 s | tylko prawdziwe dane ze źródłem; baza porównania podana |
| Interfejs (UI) | 5–30 s | stan wyjściowy → akcja kursora/palca → reakcja UI → rezultat | `pop`/`settle` dla UI, kamera zoomuje do akcji | prawdziwe ekrany produktu; nie przeprojektowuj aplikacji |

## Telefon: czytelność

Płótno 1080×1920 (9:16). Na podglądzie w telefonie 1 px płótna ≈ 0,35–0,4 px ekranu.

| Element | Min. rozmiar | Zalecane |
|---|---|---|
| Hasło / puenta | 96 px | 120–200 px, 2–4 słowa w linii |
| Napis prowadzący | 52 px | 56–72 px, ≤ 6 słów w linii, 2 linie max |
| Etykieta, podpis danych | 40 px | 44–52 px, grubość ≥ 500 |
| Liczba-bohater | 160 px | 220–360 px, `tabular-nums` |

Kontrast tekstu do tła ≥ 4,5:1; na zdjęciu/wideo dodaj pas, cień lub przyciemnienie.

## Strefy zasłaniane przez aplikacje (9:16, 1080×1920)

| Strefa | Zasłania | Trzymaj ważne treści poza |
|---|---|---|
| Góra | status bar, zakładki, nazwa | ~220 px od góry |
| Dół | opis, nazwa konta, muzyka, pasek | ~400 px od dołu (TikTok bliżej 480 px) |
| Prawa | serduszka, komentarze, udostępnij | ~150 px od prawej |
| Lewa | margines | ~60 px |

Bezpieczny prostokąt na tekst: x 60–930, y 220–1520. W repo: `.stage` w `templates/frame-tokens.css` (`--safe-top`, `--safe-bottom`, `--safe-x`). Sprawdź na klatce z nałożoną siatką stref, nie na oko.

## Inne formaty

- 4:5 (feed): bezpieczne 60 px z każdej strony; tekst o ~10% mniejszy niż w 9:16.
- 1:1: jak 4:5. 16:9 (YouTube, prezentacja): napisy na dole 8–10% wysokości, tytuły w 1/3 kadru.
- Ten sam film na wiele formatów: komponuj w 9:16 bez treści przy krawędziach, potem kadruj; nie skaluj tekstu w dół poniżej minimów.
