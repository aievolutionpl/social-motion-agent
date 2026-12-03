# 24 typowe błędy: objaw → przyczyna → naprawa

## Krzywe i czas

1. **Wszystko „pływa” tak samo.** Jeden ease-out na wszystkim. → Profil krzywej z ciężaru (`ruch curves`); `ruch lint` pokaże `one-curve`.
2. **Ruch wygląda jak drgnięcie.** Przesunięcie 16–24 px. → Dystans 6–12% kadru albo zmiana skali/obrotu zamiast przesunięcia.
3. **Ciężki obiekt jest lekki.** Szybki start bez antycypacji. → `RUCH.heavy`, czas × 1,3, brak przeregulowania.
4. **Element „gumowy” bez powodu.** Sprężyna z ζ < 0,5 na poważnym UI. → ζ 0,65–0,8 albo `RUCH.land`.
5. **Wyjście ciągnie się.** Wyjście tak długie jak wejście i z hamowaniem. → `RUCH.exit`, 55–65% czasu wejścia.
6. **Liczba rośnie mechanicznie.** Licznik liniowy. → `RUCH.land` na wartości, zaokrąglanie, `tabular-nums`, trzymanie wyniku ≥ 1,5 s.

## Kolejność i nakładanie

7. **Lista wchodzi jak maszyna.** Równy stagger 0,08 s. → `leaderOffsets` z nierównymi odstępami; `ruch lint` → `uniform-stagger`.
8. **Wszystko rusza naraz.** Ten sam start dla bryły i dodatków. → `overlap` 2–4 klatki, dodatki kończą później.
9. **Oko nie wie, gdzie patrzeć.** Brak lidera, kilka ruchów o tej samej wadze. → Jeden lider, reszta mniejsza, krótsza, później.
10. **Animacja męczy, choć jest ładna.** Za gęsto: za dużo zdarzeń i rodzajów przejść. → `ruch density`, wytnij do limitu, powtarzaj 2–3 przejścia jako motyw.

## Rozmycie i obraz

11. **Cały kadr rozmyty.** `filter: blur` na scenie. → Rozmycie tylko szybkich elementów, wzdłuż kierunku (`speedAmount` + `directionalBlur`).
12. **Tekst miękki po zatrzymaniu.** Filtr blur zostaje na 0,01 px albo `will-change` na skalowanym kontenerze. → `filter: none` przy postępie 1; bez `will-change` na kamerze.
13. **Skoki w ruchu (strobing).** Duże przesunięcie między klatkami bez smugi. → Smuga z prędkości albo krótszy dystans/dłuższy czas.
14. **Squash w powietrzu.** Ugięcie trwa po oderwaniu. → Ugięcie tylko przy styku (`bounce` liczy to sam), w locie stretch.
15. **Tor jak po linijce.** x i y na tej samej krzywej. → Różne krzywe dla osi → łuk.

## Kamera

16. **Kadr martwy.** Kamera stoi. → `cameraDrift` 1–5% przez ujęcie; `ruch lint` → `static-camera`.
17. **Kamera „kołysze się”.** Dryf zawraca w ujęciu (sinus). → Dryf jednokierunkowy; zmiana kierunku tylko na cięciu.
18. **Zoom ucina tekst.** Kadrowanie bez stref bezpiecznych. → `frameOn` z wypełnieniem ≤ 0,6 i kontrola stref na klatce.

## Tekst i telefon

19. **Nie da się przeczytać.** Tekst zbyt mały/za krótko. → Minima z [gatunków](gatunki-i-telefon.md); trzymanie ≥ słowa/2,5 s + 0,4 s.
20. **Napis pod przyciskami aplikacji.** Treść w dolnych 400 px lub prawych 150 px. → Bezpieczny prostokąt x 60–930, y 220–1520.
21. **Trzy poziomy tekstu w scenie.** Układ slajdu. → Jedna duża linia + jedna etykieta (`motion lint` → `text-tiers`).

## Dźwięk i render

22. **Dźwięk się spóźnia.** Whoosh startuje razem z ruchem. → Whoosh 0,05–0,1 s przed, impact na klatce stopu.
23. **Efekty zagłuszają lektora.** Gain 1,0 albo efekt na każdy ruch. → Gain ≤ 0,35 pod mową, jeden efekt na ≥ 1,5 s.
24. **Podgląd ≠ render.** Timery, CSS transitions, `Math.random`, wideo z autoplay. → Stan jako czysta funkcja `t` w `seek(t)`; `motion lint`; render testowy 1080 i przegląd arkusza klatek.
