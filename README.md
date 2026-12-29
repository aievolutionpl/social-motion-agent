# Social Motion Agent

**Twój AI montażysta i motion designer. Pracuje w terminalu, renderuje lokalnie, a każdą decyzję zostawia tobie.**

[![Kinetic Film — 30-sekundowy film wyrenderowany lokalnie przez Social Motion Agent](docs/images/kinetic-launch.gif)](docs/media/kinetic-launch.mp4)

*Fragment filmu wyrenderowanego przez repo · [obejrzyj MP4](docs/media/kinetic-launch.mp4) · [źródła i sposób odtworzenia](examples/kinetic-launch/README.md)*

Social Motion Agent to zestaw instrukcji, narzędzi i silników renderowania dla agentów AI z terminalem: **Claude Code, Codex i Hermes**. Otwierasz repo w agencie, dajesz mu nagrania, zdjęcia albo sam temat. Agent proponuje kierunki, buduje sceny, renderuje MP4 na twoim komputerze, ogląda wynik i poprawia go według twoich uwag.

[Jak to działa](#jak-to-działa) · [Szybki start](#szybki-start) · [Co możesz zrobić](#co-możesz-zrobić) · [Style i efekty](#style-efekty-i-trendy) · [Budowa repo](#budowa-repozytorium) · [Komendy](#najważniejsze-komendy) · [FAQ](#najczęstsze-pytania) · [English](docs/README.en.md)

---

## Dlaczego warto

- **Kierunek przed kodem.** Zanim powstanie film, dostajesz 2–3 różne propozycje: otwarcie, rytm, typografię, dźwięk i miejsce każdego efektu. Wybierasz ty albo oddajesz wybór agentowi.
- **Prawdziwy render, nie makieta.** Sceny HTML/GSAP renderuje lokalnie [HyperFrames](docs/HYPERFRAMES.md), a nagrania skleja FFmpeg. Wynik to plik MP4, który możesz obejrzeć.
- **Trzy wersje do porównania.** Po renderze dostajesz galerię z trzema pełnymi filmami, gwiazdkami i komentarzami. Twoje oceny pomagają przy kolejnym filmie.
- **Poprawki z dokładnym czasem.** Piszesz „w 00:04 powiększ napis”. Agent wiąże uwagę z konkretną wersją, zachowuje poprzedni eksport i sprawdza nowy render.
- **Uczciwa kontrola jakości.** Render jest powiązany z sumą SHA źródeł. Agent nie zmyśla wyników, praw do mediów ani dostępności usług i nie uznaje udanego eksportu za twoją akceptację.
- **Bez płatnej generacji domyślnie.** Rdzeń działa lokalnie, a Python nie potrzebuje pakietów pip. Generowanie przez zewnętrzne usługi i publikacja wymagają twojej wyraźnej zgody.

## Jak to działa

```mermaid
flowchart LR
    A["Ty: materiały + cel"] --> B["Agent AI<br/>Claude Code / Codex / Hermes"]
    B --> C["Skill Creative Director<br/>brief, kierunki, anti-slop"]
    C --> D["studio.py<br/>job, plan, trasy, kontrole"]
    D --> E["Kompozycja<br/>HTML + GSAP, timeline"]
    E --> F["Render lokalny<br/>HyperFrames / FFmpeg / Kinetic"]
    F --> G["Galeria 3 wersji<br/>oceny i komentarze"]
    G -- "uwagi z czasem" --> D
    G --> H["Gotowy MP4 + źródła"]
```

Repozytorium składa się z trzech warstw:

| Warstwa | Co robi | Gdzie jest |
| --- | --- | --- |
| **Skille (instrukcje dla agenta)** | Uczą agenta, jak prowadzić rozmowę, wybierać styl, unikać generycznego designu i sprawdzać wynik. Główny to [Creative Director](skills/creative-director/SKILL.md) z 15 modułami, które agent czyta tylko w potrzebnym zakresie. | `skills/`, `AGENTS.md`, `START_HERE.md` |
| **Studio (CLI w Pythonie)** | `studio.py` zakłada produkcję, dobiera trasę i skille, przygotowuje plan scen, renderuje, sprawdza dowody i pakuje wynik. Każdy film ma osobny katalog `output/jobs/<id>/`. | `studio.py`, `scripts/`, `config/` |
| **Silniki i materiały** | HyperFrames (HTML/GSAP → MP4), FFmpeg (montaż nagrań), opcjonalnie Kinetic Film i Hypermotion. Do tego szablony, 19 presetów ruchu, 126 efektów dźwiękowych, tła i fonty. | `templates/`, `examples/`, `assets/`, `SOUND EFFECTS/` |

### Etapy jednego filmu

| Etap | Co się dzieje | Co dostajesz |
| --- | --- | --- |
| 1. **Brief** | Agent sprawdza materiał, format i cel. Pyta tylko o brakujące decyzje i pamięta to, co już ustaliliście. | Brief w `output/jobs/<id>/` |
| 2. **Kierunki** | 2–3 różne propozycje z konkretnym otwarciem, ruchem, typografią i dźwiękiem. Jedna z nich jest rekomendowana. | Opis kierunków, opcjonalnie styleframe’y SVG |
| 3. **Scena próbna** | Jeden reprezentatywny fragment z próbką dźwięku, żeby ocenić styl przed budową całości. | Krótki podgląd |
| 4. **Rough cut i kompozycja** | Najpierw historia i tempo, potem typografia, przejścia, napisy, muzyka i SFX. | `source/index.html`, timeline |
| 5. **Render i przegląd** | Render lokalny, galeria trzech wersji, kontrola klatek, długości, audio i czarnych lub zamrożonych fragmentów. | MP4, galeria HTML, raport QA |
| 6. **Poprawki i paczka** | Uwagi z czasem i miejscem w kadrze, nowy render, porównanie z poprzednią wersją, spakowanie wyniku. | Finalny MP4 + źródła + dowody |

## Szybki start

**Wymagania:** Python 3.11+, Node.js 22+ z npm, FFmpeg i ffprobe. CI testuje Linuksa i Windows.

1. **Otwórz repo w agencie.** Poproś Claude Code, Codexa lub Hermesa o pobranie `https://github.com/aievolutionpl/social-motion-agent.git` albo otwórz istniejącą kopię.
2. **Daj materiały i zadanie.** Wrzuć nagrania do folderu projektu (np. `media/`) i powiedz, gdzie trafi film, ile ma trwać i czego potrzebujesz.
3. **Wybierz kierunek i oceń podgląd.** Agent pokaże propozycje, przygotuje podgląd MP4 i poprawi go według twoich uwag.

**Pierwszy prompt do wklejenia**

> Pobierz https://github.com/aievolutionpl/social-motion-agent.git, jeśli nie masz jeszcze kopii. Przeczytaj START_HERE.md i przygotuj narzędzia do lokalnego renderowania. Zmontuj 20-sekundową rolkę 9:16 z nagrań w folderze `media/`. Dodaj polskie napisy. Najpierw pokaż mi dwa pomysły na otwarcie filmu i poczekaj na mój wybór. Potem przygotuj podgląd MP4 i podaj ścieżkę do pliku.

**Sprawdź, czy wszystko działa** (próbny render na dołączonych materiałach, bez płatnych usług):

```bash
git clone https://github.com/aievolutionpl/social-motion-agent.git
cd social-motion-agent
python -S scripts/quickstart.py --browser --smoke
```

`quickstart` sprawdza zależności, instaluje przypięte pakiety Node i robi krótki render testowy. Brakujące narzędzia systemowe zgłasza wprost. Pierwszy render może pobrać Chromium.

[![Animowane demo procesu montażu](docs/images/editorial-loop.gif)](docs/media/editorial-loop.mp4)

*Syntetyczne demo procesu, 8 s bez dźwięku · [jak je odtworzyć](examples/editorial-loop/README.md) · [strona projektu](https://social-motion-agent-aiep.pages.dev/)*

## Co możesz zrobić

| Zadanie | Przykładowy wynik | Trasa |
| --- | --- | --- |
| Zmontować własne ujęcia | Rolka lub Short z cięciami, napisami, muzyką i efektami dźwiękowymi | `video` |
| Zrobić teaser produktu | Motion graphics z dużą animowaną typografią i ruchem w rytm muzyki | `video`, `kinetic-launch` |
| Przygotować explainer | Animacja tłumacząca mechanizm: izometria, flat vector, mapy, wykresy | `video` + [Director Suite](docs/DIRECTOR_SUITE.md) |
| Nagrać demo aplikacji | Plan nagrania ekranu, podpisy i animowane wskazówki w interfejsie | `video` + Director Suite |
| Rolka z prezenterem | Napisy zsynchronizowane z mową, hasła także za sylwetką | `kinetic-walk-talk` |
| Animować stronę lub UI | Działająca animacja w twoim projekcie webowym albo pokaz produktu w MP4 | `website`, `ui-motion` |
| Film „na czasie” | Styl z pakietu trendów 2026: karaoke captions, glitch, liquid glass, retro film | `video` + [Trendy 2026](skills/creative-director/references/trends-2026.md) |

### Przykładowe zlecenia

> **Rolka z nagrań:** Z tych nagrań przygotuj 20-sekundową rolkę 9:16. Zaproponuj trzy różne kierunki i opisz pierwsze ujęcie, tempo, typografię i dźwięk. Zarekomenduj jeden. Po moim wyborze pokaż scenę próbną, potem rough cut.

> **Teaser produktu:** Zrób 15-sekundowy teaser 16:9 premiery aplikacji z dużą kinetyczną typografią. Hasło: „Mniej klikania, więcej zrobionego”. Pokaż beat sheet, zanim zaczniesz renderować.

> **Explainer:** Wyjaśnij w 45 sekund, jak działa domowy magazyn energii. Styl izometryczny, polski lektor z mojego nagrania `voice.wav`, napisy zsynchronizowane ze słowami.

> **Trend:** Przytnij ten podcast do trzech 30-sekundowych klipów 9:16 w stylu split-stack z napisami karaoke. Hook w pierwszych 2 sekundach.

> **Strona:** Dodaj do mojego landing page’a animację sekcji hero, która pokazuje akcję i jej rezultat. Zachowaj mój stack i kolory marki.

Agent może przygotować pakiet decyzji do rozmowy jeszcze przed montażem:

```bash
python -S studio.py directions session --for "rolka o nowej kolekcji" --mode footage
python -S studio.py directions session --for "demo aplikacji" --mode product
python -S studio.py directions session --for "jak działa magazyn energii" --mode explainer
```

Komenda zwraca propozycje i strukturę pracy. Nagrań nie analizuje sama: agent dopasowuje propozycje po obejrzeniu materiału i nie zatwierdza decyzji za ciebie. [Workflow montażysty](skills/creative-director/references/editor-session.md).

## Reels Director (Instagram-first)

Sześć autorskich receptur: Depth Typography, Spatial Product Reveal, Editorial Documentary, AI Workflow Reveal, Kinetic Punch i Proof-first UGC. Planer dobiera dwa kierunki i trzy kąty otwarcia, rozpisuje oś czasu klatka po klatce i podaje awaryjny wariant przy brakujących materiałach. Nie renderuje ani nie przewiduje zasięgów.

```bash
python -S studio.py reels list
python -S studio.py reels plan "Tutorial AI: automatyzacja workflow" --duration 20 --recipe workflow-reveal
python -S studio.py reels inspect JOB --asset ASSET_ID --authorized-for-analysis
python -S studio.py reels reference JOB --source notes/reference-input.json
```

Własny profil inspiracji zapisuje obserwacje po obejrzeniu autoryzowanego nagrania. Opcjonalna lokalna inspekcja FFmpeg dostarcza faktycznych klatek i kandydatów cięć, bez automatycznej interpretacji obrazu. Profil wiąże SHA źródła, raportu i klatek; wersje nie nadpisują poprzednich. Selekcja nagrań grupuje całe myśli, zachowując zmierzone czasy i cytaty, i odrzuca podobne fragmenty. [Workflow, przykłady i format JSON](skills/creative-director/references/reels-director.md). Render nadal powstaje przez istniejący HyperFrames/FFmpeg workflow i bramki jakości.

## GSAP Motion Craft

Pięć oficjalnych skilli GreenSock (Core, Timeline, Plugins, Utils, Performance) w przypiętej wersji MIT i warstwa zasad dla deterministycznego renderowania filmów. Gotowe helpery oraz oryginalny pionowy przykład wykorzystują SplitText, DrawSVG i MorphSVG z istniejącej wersji GSAP. Bez nowych zależności npm.

```bash
python -S studio.py gsap list
python -S studio.py gsap demo --render
```

[Zasady, receptury i źródła](skills/creative-director/references/gsap-motion-craft.md) · [Przykład](examples/gsap-motion/README.md). Status CLI nie jest dowodem renderu, a udany eksport nie zastępuje oględzin.

## Style, efekty i trendy

### 19 presetów ruchu w laboratorium

Każdy preset to działająca, przewijalna animacja Canvas. Ta sama chwila `t` zawsze daje tę samą klatkę, co sprawdza test przeglądarkowy. Presety są wzorcem rytmu i struktury; agent przenosi wybrany efekt do kompozycji HyperFrames z kolorami i materiałami twojej marki.

![Pakiet trendów 2026: Liquid Glass, Retro Film, Grunge Street, Audio-Reactive, Split-Stack z napisami karaoke, Glitch Cut](docs/images/trend-pack-2026.webp)

*Pakiet trendów 2026: klatki z laboratorium (syntetyczne demo, nie produkcja klienta).*

| Rodzina | Presety | Zastosowanie |
|---|---|---|
| **Trendy 2026** | Liquid Glass, Retro Film, Grunge Street, Audio-Reactive, Split-Stack Captions, Glitch Cut | Reels, TikTok, Shorts: pionowy hook, napisy karaoke, beat-sync, przejścia glitch, szkło, klimat taśmy filmowej |
| Druk i materia | Riso Print, Décollage Time-Layers, Vintage Sketch | Papier, warstwy, ilustracje i charakter druku |
| Rytm i kolor | Optical Moiré, Grainy Gradient, Poster Color-Block | Opener, abstrakcyjny ruch, mocne akcenty |
| Fotografia i collage | Flat Pop, Cartoon Collage | Wycinanki, produkt, lekki storytelling |
| Wyjaśnianie | Visual Journalism, White Catalog, Continuous Action | Czytelne mechanizmy, porównania, sekwencje przyczynowe |
| Kontrast i światło | Brutalist Mono, Luxury Dark | Typografia, zdecydowane cięcia, subtelne światło |

```bash
python3 -m http.server 8000
# otwórz http://localhost:8000/examples/motion-styles/?style=glitch-cut
python -S studio.py motion presets split-stack-captions
```

Przewodnik [Trendy 2026](skills/creative-director/references/trends-2026.md) mówi, który trend pasuje do jakiego tematu, czego unikać i jak przygotować film pod każdą platformę. Najważniejsze zasady: zaczynasz od pionu 9:16, hook mieści się w pierwszych 1–2 s, napisy są częścią designu, a coś widocznie zmienia się co 1,5–3 s.

### Pozostałe biblioteki

| Biblioteka | Ile | Do czego | Komenda |
| --- | ---: | --- | --- |
| **Atlas stylów** | 14 | Receptury art direction: kinetic typography, product UI, explainer, cinematic 3D, hand-drawn, collage, pixel, cartoon, low-poly, generative, retro, photoreal, isometric line-art, flat vector | `studio.py styles list` |
| **Menu kierunków** | 10 stylów, 19 openerów, 6 explainerów | Szkielet style briefu i porównanie, czy nowy film nie powtarza struktury poprzedniego | `studio.py directions brief --for "..."` |
| **Prompty HyperFrames** | 30 | Przepisy efektów: 14 scen 3D, 7 tusz i papier, 3 dane, 6 UI i typografia | `studio.py prompts list` |
| **ShotCraft Motion Pack** | 10 receptur + 5 podglądów | Ujęcia produktowe: karuzela 3D, karty, suwak przed/po, demo aplikacji | `studio.py shotcraft list` |
| **Katalog efektów ruchu** | 637 efektów, 11 receptur | Zewnętrzny katalog do doboru efektów, część z klipem i szablonem | `studio.py motion find "zoom"` |
| **Efekty dźwiękowe** | 126 | Whoosh, riser, impact, kliknięcia, glitch; głośność SFX ograniczona do 0.5 | `studio.py sfx find whoosh` |

Prompty i receptury to przepisy do zbudowania i sprawdzenia, **nie gotowe animacje**. [Galeria ShotCraft](examples/shotcraft-motion/README.md) · [Baza promptów](references/hyperframes-prompts.md) · [Motion, nie slajdy](skills/creative-director/references/motion-not-slides.md)

## Silniki renderowania

| Silnik | Co renderuje | Kiedy | Wymaga |
| --- | --- | --- | --- |
| **HyperFrames** (domyślny) | Kompozycje HTML/GSAP z pauzowaną osią czasu → MP4 | Motion graphics, napisy, explainer, rolki | Node 22+, Chromium (pobierany przy pierwszym renderze) |
| **FFmpeg** | Montaż nagrań z timeline’u, miks audio, kontrola eksportu | Rolki z własnych ujęć | FFmpeg + ffprobe |
| **Kinetic Film** (opcjonalny) | Sceny na beat gridzie, kamera CSS 3D, motion blur, 16:9 | Teasery i premiery z dużą typografią | Osobny pakiet od autora, `kinetic setup` · [instrukcja](docs/KINETIC_FILM.md) |
| **Hypermotion** (opcjonalny) | Natywne projekty `.hype` | Gdy wprost chcesz pracować w Hypermotion | Aplikacja desktop/CLI i krótki render testowy · [instrukcja](docs/HYPERMOTION.md) |

Agent nigdy nie podmienia po cichu silnika, o który prosisz. Generowanie ujęć AI, lektora czy masek alfa zależy od narzędzi dostępnych w twojej sesji. [Providerzy](docs/PROVIDERS.md)

## Narzędzia montażysty i recenzji

**Trzy filmy do oceny.** Po renderze agent otwiera jedną galerię HTML z trzema pełnymi wersjami i dźwiękiem. Klikasz gwiazdki, wpisujesz komentarz albo mówisz, co zachować. Z surowego nagrania można też wcześniej porównać trzy krótkie otwarcia wybrane na podstawie wypowiedzi. [Galeria i wybór ujęć](docs/FILM_REVIEW.md)

**Napisy za postacią, kontrola ruchu i eksport montażu**

> Zrób z mojego nagrania rolkę 9:16. Umieść hasło za mną. Sprawdź, czy ruch się nie zacina i czy cięcia trafiają w akcenty muzyczne. Pokaż mi miejsca, które mam obejrzeć.

Agent może wyciąć sylwetkę na komputerze z opcjonalnym modelem RVM albo wczytać gotową maskę wideo. Po renderze otworzysz podgląd ze znacznikami, które przenoszą cię tuż przed podejrzany fragment. Jeśli przekazujesz montaż drugiej osobie, możesz też wyeksportować cięcia i ścieżki audio z `timeline.json` do OpenTimelineIO.

```bash
python -S studio.py walk-talk matte JOB --base ID_BAZY --mask ID_MASKI
python -S studio.py editor dailies JOB --render renders/rolka.mp4
python -S studio.py editor otio JOB
```

To trzy niezależne komendy. [Przygotowanie sylwetki i modelu RVM](docs/KINETIC_WALK_TALK.md#lokalne-wycinanie-sylwetki) · [Podgląd i eksport OTIO](docs/EDITOR_WORKSPACE.md#frame-and-audio-review). Do OTIO trafia montaż z klipów. Animacje HTML, kadrowanie i miks trzeba odtworzyć w edytorze.

**Narzędzia montażysty w `studio.py editor`**

| Funkcja | Co otrzymujesz |
|---|---|
| `inventory` | Metadane, miniatury, wykryte granice scen i fragmenty ciszy |
| `directions` | Trzy porównywalne styleframe’y SVG w proporcjach filmu |
| `preferences` | Preferencje projektu z historią i źródłem decyzji |
| `plan` | Edytowalny timeline, kontrolę zakresów klipów i kopię poprzedniej wersji |
| `review` | Dwie wersje filmu, komentarze z czasem i miejscem w kadrze, eksport JSON |
| `qa` | Kontrolę dekodowania, formatu, czasu, obecności audio oraz czarnych i zamrożonych fragmentów |
| `dailies` | Powtarzające się klatki, różnice między cięciem a akcentem audio i podgląd z klikalnymi znacznikami |
| `otio` | Edytowalny montaż z odnośnikami do zarejestrowanych plików |

[Instrukcja edytora](docs/EDITOR_WORKSPACE.md). Automatyczny raport nie zastępuje oglądania i odsłuchu.

<details>
<summary><strong>Zaawansowane ścieżki: Director Suite, Kinetic Walk & Talk, Kinetic launch</strong></summary>

### Director Suite

Wzorce z [Explainroo](https://github.com/vincentsch/explainroo), [Argo](https://github.com/shreyaskarnik/argo) i [Huashu Motion](https://github.com/alchaincyf/huashu-motion), zaadaptowane bez kopiowania ich silników:

- **Explainer:** szkic sceny, lokalne napisy SRT i zdarzenia zsynchronizowane z **rzeczywistymi** czasami słów z alignera.
- **Product demo:** szkic Playwright + Argo (manifest scen, markery narracji, overlay) do uzupełnienia prawdziwymi akcjami.
- **Motion launch:** beat sheet, kontrola rytmu scen i komentarze do konkretnej sekundy i miejsca w kadrze.

```bash
python -S studio.py director plan output/jobs/ID --profile launch
python -S studio.py director qa output/jobs/ID --profile launch
python -S studio.py director captions output/jobs/ID --alignment source/alignment.json
python -S studio.py director feedback output/jobs/ID --at 4.2 --x 0.6 --y 0.3 --comment "Powiększ CTA"
```

Komendy przygotowują edytowalne źródła i kontrolę planu. Nie renderują i nie zatwierdzają jakości automatycznie. [Instrukcja](docs/DIRECTOR_SUITE.md) · [Skill](skills/director-suite/SKILL.md)

### RUCH: każdy ruch ma swoją krzywą

Wpisz `/ruch` i opisz animację. Skill prowadzi 7 kroków (brief → emocja → scenopis → animacja → klatki → render → dźwięk), liczy gęstość już przy briefie i usuwa nawyki animacji z AI: jedną krzywą na wszystko, równy stagger, rozmyty cały kadr, stojącą kamerę. Dopisz „zrób od razu”, a pominie pytania, ale klatki i tak sprawdzi.

```bash
python -S studio.py ruch density --duration 10 --events 9 --transitions 7 --words 30   # „za gęsto” + konkretne cięcia
python -S studio.py ruch lint output/jobs/ID/source/index.html
```

[Skill](skills/ruch/SKILL.md) · [Przykład: kulka → „Gotowe.”](examples/ruch/README.md)

### Kinetic Walk & Talk

Pionowe rolki z chodzącym prezenterem, małymi podpisami i dużymi hasłami, także za sylwetką. `walk-talk prepare` i `walk-talk compose` tworzą edytowalne źródła HyperFrames z dostarczonych mediów i rzeczywistych czasów tekstu. Moduł `walk-talk matte` wycina postać lokalnie z użyciem RVM lub osobnej maski. Generowanie ujęć wymaga osobnego narzędzia. [Skill](skills/kinetic-walk-talk/SKILL.md) · [Instrukcja](docs/KINETIC_WALK_TALK.md)

### Kinetic launch

Teasery i premiery z dużą typografią na opcjonalnym silniku Kinetic Film. `kinetic setup` sprawdza sumy plików i tworzy lokalny cache, a `render-kinetic` zapisuje karty produkcji, kontrolę dynamiki i dowody zgodności źródeł z MP4. Kompozycje są poziome 16:9.

```bash
python -S studio.py kinetic setup --source /path/to/scenario-kinetic-film
python -m pip install -r requirements-kinetic.txt
python -S studio.py kinetic demo --render --res 720 --samples 2
```

[Kinetic Film 30 s ze źródłami](examples/kinetic-launch/README.md) · [Showcase 36 s](examples/showcase/README.md) · [Workflow](docs/KINETIC_FILM.md)

</details>

## Budowa repozytorium

| Ścieżka | Zawartość |
| --- | --- |
| `studio.py` | Główne CLI: produkcje, trasy, skille, render, kontrola, recenzja |
| `scripts/` | Moduły studia: adaptery silników, edytor, galeria, plan filmu, SFX, lint ruchu, quickstart, release check |
| `skills/` | Skille dla agenta: `creative-director` (główny), `production`, `motion-design`, `intake`, `director-suite`, `kinetic-launch`, `kinetic-walk-talk`, `shotcraft-motion`, `ruch` · [indeks](skills/INDEX.md) |
| `config/` | Trasy produkcji, presety ruchu, menu kierunków, receptury ShotCraft, mapa agentów, runtime |
| `templates/` | Startowe kompozycje HTML, tokeny, helpery kamery i rytmu, szablony galerii recenzji |
| `examples/` | Laboratorium presetów, galeria ShotCraft, pokazówki z kodem źródłowym |
| `assets/` | Tła, fonty z licencjami OFL |
| `SOUND EFFECTS/` | 126 efektów dźwiękowych z indeksem i statusem praw |
| `references/` | Baza 30 promptów HyperFrames |
| `docs/` | Instrukcje: produkcja, CLI, silniki, recenzja, biblioteka, prawa do mediów |
| `tests/` | Testy jednostkowe i przeglądarkowe (Playwright) |
| `tools/repos/` | 38 przypiętych repozytoriów rozszerzeń, pobieranych na żądanie (ignorowane przez Git) |
| `output/jobs/<id>/` | Twoje produkcje: brief, źródła, rendery, dowody (ignorowane przez Git) |

## Najważniejsze komendy

```bash
# Start i środowisko
python -S scripts/quickstart.py --browser --smoke   # zależności + próbny render
python -S studio.py doctor                          # lokalne narzędzia, offline
python -S studio.py setup                           # przypięte zależności Node

# Nowy film
python -S studio.py plan "20 s rolka 9:16 o nowej kolekcji"   # trasa i następne kroki
python -S studio.py new "Rolka kolekcji" --kind shorts --format 9:16   # produkcja w output/jobs/
python -S studio.py resume JOB                                # kontynuuj niedokończony etap
python -S studio.py render-html JOB                           # lint + render HyperFrames
python -S studio.py pack JOB                                  # spakuj po kontroli i recenzji

# Styl i kierunek
python -S studio.py directions brief --for "aplikacja AI dla studentów"
python -S studio.py motion presets
python -S studio.py motion lint scena.html          # „to film, nie prezentacja”
python -S studio.py styles list

# Demo
python -S studio.py demo --format 9:16 --render
```

Pełna lista: [docs/CLI.md](docs/CLI.md) · Proces produkcji: [docs/PRODUCTION.md](docs/PRODUCTION.md)

## Skille i źródła

| Co | Ile | Szczegóły |
| --- | ---: | --- |
| Lokalne skille i punkty wejścia | **12** | 14 plików `SKILL.md`, w tym dwa odsyłacze do Creative Director i Kinetic Walk & Talk |
| Moduły Creative Director | **15** | Brief i kierunek, reżyseria wideo, motion nie slajdy, explainery, web design, UI motion, receptury, anti-slop, humanizer PL/EN, trendy 2026, silniki, sesja montażysty, feedback, recenzja, źródła |
| Przypięte repozytoria rozszerzeń | **38** | Skille, receptury, szablony i przykłady w wersjach z [sources.lock.json](sources.lock.json) |

Najważniejsze źródła wiedzy, zaadaptowane z zachowaniem licencji:

| Źródło | Wkład |
| --- | --- |
| [Elaya AI Design Skills](https://github.com/elayadesign/ai-design-skills) | Strategia landing page, zgodność statycznego UI, znaczący motion |
| [Taste Skill v2](https://github.com/Leonxlnx/taste-skill) | Art direction, typografia, kompozycja, ocena screenshotów |
| [Hypermotion](https://github.com/psiddharthdesign/hypermotion) | Profil marki, reżyseria explainera, sceny `.hype` |
| [Scenario Kinetic Film](https://www.scenario.com/explorations/kinetic-film/) | Sceny na beat gridzie, kamera CSS 3D, motion blur |
| [Unslop](https://github.com/heydamir/unslop) | 4-etapowy audyt redline i sceny Before→After (`unslop-story`) |
| [Opus 5.5 Video Styles](https://github.com/HiAPIAI/awesome-opus-5-5-video-styles) + [Opus 5.5 Videos](https://github.com/yihui-dev/awesome-opus5-5-videos) | 12 kanonicznych stylów wideo, prompty referencyjne, fizyka sprężyn |
| [bang-motion](https://github.com/bangtutorial/bang-motion) | Kierunki stylu dla presetów (kod napisany od nowa) |
| [Video ShotCraft](https://github.com/Vincentwei1021/video-shotcraft) | Receptury ujęć produktowych |

Przygotowanie skilli dla wybranego trybu (pobiera instrukcje, nie uruchamia kodu upstream ani płatnych usług):

```bash
python -S studio.py skills plan --mode video     # albo website, ui-motion
python -S studio.py skills setup --mode video
python -S studio.py skills check --mode video
python -S scripts/bootstrap_library.py           # opcjonalnie: wszystkie 38 źródeł
```

Brief, istniejąca marka i dostępność mają pierwszeństwo przed stylistycznymi domyślnościami upstream. [Indeks skilli](skills/INDEX.md) · [Biblioteka](docs/LIBRARY.md) · [Wersje źródeł](docs/SOURCE_VERSIONS.md)

### Zainstaluj skill w profilu agenta

Gdy chcesz wywoływać Creative Director także z innych projektów. Instalator domyślnie tylko pokazuje plan i nie nadpisuje istniejących instalacji.

```bash
python -S scripts/install_skill.py --agent claude            # plan
python -S scripts/install_skill.py --agent claude --execute  # instalacja
python -S scripts/install_skill.py --agent codex --execute
python -S scripts/install_skill.py --agent hermes --execute
```

Własny katalog: `--dest`. [Ścieżki profili i kompatybilność](docs/AGENT_SETUP.md)

## Jakość i bezpieczeństwo

- **Render powiązany ze źródłami.** Każdy render ma sumę SHA pliku i stan źródeł. Nowa kompozycja wymaga nowego renderu, a ponowny `probe` nie zatwierdzi starych klatek.
- **Dowody przed paczką.** `pack` wymaga kontroli i recenzji. Kontrola długości obrazu nie pozwala, żeby audio zamaskowało brakujące klatki.
- **Strony sprawdzane w przeglądarce.** Agent sprawdza układ, klawiaturę, responsywność, reduced motion i stany błędów. Bez narzędzia nie deklaruje, że test wykonał.
- **Żadnych sekretów w repo.** Klucze pochodzą z twojego środowiska, a produkcje są ignorowane przez Git. Rdzeń niczego nie publikuje.
- **CI:** Linux (Python 3.11 i 3.13), Windows, FFmpeg, rzeczywisty render HyperFrames i testy przeglądarkowe.

```bash
python -S -B -m unittest discover -s tests -v
python -S scripts/release_check.py
```

[Weryfikacja](docs/VALIDATION.md) · [Jakość](docs/QUALITY.md) · [Bezpieczeństwo](SECURITY.md)

## Najczęstsze pytania

**Czy muszę płacić za generowanie?**
Nie. Rdzeń renderuje lokalnie z twoich materiałów. Płatne usługi, np. generowanie ujęć AI albo lektora, działają tylko wtedy, gdy masz do nich dostęp i wyraźnie na to pozwolisz.

**Z jakimi agentami to działa?**
Z Claude Code, Codexem i Hermesem z dostępem do terminala. Inne agenty mogą korzystać z instrukcji w `AGENTS.md` i `START_HERE.md`.

**Czy agent sam opublikuje film?**
Nie. Publikacja wymaga twojej autoryzacji, a rdzeń nie ma funkcji publikowania.

**Czy mogę użyć efektów dźwiękowych w filmie komercyjnym?**
Najpierw sprawdź [status praw do mediów](docs/MEDIA_RIGHTS.md). Prawa do mediów są oddzielne od licencji kodu, a część dokumentów źródłowych biblioteki SFX nadal czeka na uzupełnienie.

**Czy napisy karaoke same się zsynchronizują?**
Tylko z rzeczywistymi znacznikami czasu słów, np. z transkrypcji z alignerem. Agent nie zgaduje czasów i nie deklaruje synchronizacji z muzyką bez zmierzonego beat gridu.

**Czy presety Canvas to gotowe filmy?**
Nie. To wzorce ruchu i rytmu. Agent buduje wybrany efekt w kompozycji HyperFrames z twoją marką i sprawdza prawdziwy eksport.

## Instrukcja dla agenta, który otwiera repo

Zacznij od [START_HERE.md](START_HERE.md) i [AGENTS.md](AGENTS.md), następnie przeczytaj [Creative Director](skills/creative-director/SKILL.md). Mapa poleceń i granic możliwości: [AGENT_WORKFLOW.md](docs/AGENT_WORKFLOW.md).

1. Sprawdź aktualne pliki, stan joba, materiały i istniejące ustalenia.
2. Przy nowym filmie pokaż różne kierunki; przy poprawce zachowaj wybrany styl. Uszanuj jawne „wybierz za mnie”.
3. Sprawdź lokalne narzędzia, przygotuj tylko potrzebne zależności i pracuj w `output/jobs/<id>/`.
4. Zbuduj scenę próbną, potem rough cut i pełną kompozycję z dostępnym dźwiękiem.
5. Renderuj, oglądaj, sprawdzaj i zbieraj feedback przypisany do konkretnej wersji. Udany eksport to nie akceptacja użytkownika.

## Materiały i wydania

W repo: 126 efektów dźwiękowych, 9 teł, fonty z licencjami OFL i źródła pokazówek. [Prawa do mediów](docs/MEDIA_RIGHTS.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)

[Pełny ZIP v1.1.1](https://github.com/aievolutionpl/social-motion-agent/releases/download/v1.1.1/social-motion-agent-v1.1.1-full.zip) to archiwalne wydanie z 34 źródłami. **Nie zawiera Creative Director ani nowszych zmian**, więc używaj aktualnego checkoutu.

## Autor, licencja i współtworzenie

Social Motion Agent stworzyło [AI Evolution Polska](https://www.aievolutionpolska.pl/). Kod jest na otwartej [licencji MIT](LICENSE): możesz go pobrać, forkować, dostosować i udostępniać ulepszenia z zachowaniem informacji o prawach autorskich. Media i zewnętrzne narzędzia mają [osobne warunki](docs/MEDIA_RIGHTS.md).

**Pull requesty są mile widziane.** Nowy efekt, preset, poprawka albo przykład użycia? Zrób fork, wprowadź zmianę na osobnej gałęzi i otwórz pull request z krótkim opisem, co zmieniasz i jak to sprawdziłeś. Przy zmianie wizualnej dołącz podgląd na syntetycznych materiałach. [Zasady współtworzenia](CONTRIBUTING.md)
