# Pełna biblioteka skilli

Uruchom `python -S scripts/bootstrap_library.py`, aby pobrać wszystkie 38 przypiętych źródeł. Lokalny rdzeń działa również bez rozszerzeń. Katalog zawiera oryginalne skille, recipes, szablony i fixtures, nie tylko samodzielne integracje.

## ShotCraft Motion Pack

Opcjonalny skill **[shotcraft-motion](shotcraft-motion/SKILL.md)** dodaje 10 wybranych technik ujęć, 5 interaktywnych podglądów Canvas i 4 struktury filmów. Dostęp przez `studio.py shotcraft list/show/plan/validate` oraz [laboratorium](../examples/shotcraft-motion/README.md). To warstwa wyboru i planowania: podglądy nie są samodzielnym silnikiem renderowania MP4. Właściwe ujęcie musi być zaadaptowane do HyperFrames/GSAP albo osobnej zweryfikowanej kompozycji Remotion.

## Punkty wejścia agenta

**RUCH (`/ruch`):** `skills/ruch/SKILL.md`. Animacja z kodu, w której każdy ruch ma swoją krzywą: 7 kroków od briefu do 4K z dźwiękiem, 6 zasad + zasada nadrzędna, ~30 przejść, gatunki i strefy telefonu, 24 błędy. `studio.py ruch curves/density/lint`, helpery RUCH w `templates/motion-helpers.js`, przykład `examples/ruch/`.

**Director Suite (Explainroo / Argo / Huashu Motion):** `skills/director-suite/SKILL.md` i `docs/DIRECTOR_SUITE.md`. Dla istniejącego joba z prawdziwym storyboardem użyj `studio.py director plan/qa/handoff/captions/feedback`. Handoffs są szkicami integracji, nie zainstalowanym silnikiem ani zaakceptowanym renderem.


Rolki z chodzącym prezenterem: **`skills/kinetic-walk-talk/SKILL.md`**, trasa `kinetic-walk-talk`.
`studio.py walk-talk prepare/compose` przygotowuje plan i kompozycję HyperFrames z małymi podpisami,
dużymi hasłami, opcjonalną warstwą sylwetki z alfą i gotowym miksem. Nagrania realne, materiał AI
i montaż istniejących ujęć mają osobne wskazówki. [Workflow](../docs/KINETIC_WALK_TALK.md).

Nadrzędny skill: `skills/creative-director/SKILL.md` (film, strona, UI motion; 10 modułów czytanych na żądanie). Dobór i przygotowanie źródeł: `studio.py skills plan/setup/check --mode video|website|ui-motion`.

Premiery typograficzne: **`skills/kinetic-launch/SKILL.md`**, trasa `kinetic-launch`.
`studio.py kinetic setup/doctor/prepare/demo` i `studio.py render-kinetic` korzystają z osobnego,
weryfikowanego pakietu Scenario Kinetic Film. Nie jest częścią 38 repozytoriów biblioteki Git.
Źródło: https://www.scenario.com/explorations/kinetic-film/. Stan: lokalny adapter,
przypięte sumy plików, testy i przykład; konto Scenario oraz media generatywne są osobne.

Dotychczasowy skill filmowy: `.agents/skills/social-motion-studio/SKILL.md`. Mapę zadań pokaże `studio.py map`; właściwe ścieżki wybierze `studio.py route TYP`. Dodatkowo pobrano `remotion-official-skills` i `motion-video-skill`; sprawdzono renderowanie HTML. Brief ma pięć kategorii; pytaj tylko o brakujące decyzje. Reguły są w skills/intake/SKILL.md.

| Zadanie | Źródło i ścieżka od `tools/repos/` |
|---|---|
| Dopracowanie kodowanych ramek (wygląd nie-generowany, 4-etapowy audyt Unslop, bezpieczne pola, bramka pomiarowa) | Lokalnie `.agents/skills/motion-ui-polish/SKILL.md`; upstream `unslop/skills/unslop/SKILL.md` i `ux-ui-agent-skills/taste/design-taste.md`; trasa `polish`; komendy `studio.py polish` oraz `studio.py unslop-story` |
| Atlas 12 stylów wideo i 1128 promptów Opus 5.5 + szkielet podagenta `<inputs>/<direction>/<structure>/<build>/<gotchas>` | Lokalnie `.agents/skills/style-atlas/SKILL.md`; upstream `awesome-opus-5-5-video-styles/styles/` i `awesome-opus5-5-videos/data/videos.json`; trasa `styles`; komenda `studio.py styles list/recipe/find/show` |
| Dobór efektów ruchu z katalogu 637 efektów i 11 receptur | Lokalnie `.agents/skills/motion-effect-picker/SKILL.md`; upstream `awesome-ai-motion/SKILL.md`; trasa `motion`; komenda `studio.py motion find/show/recipe` |
| Nagrania stron/aplikacji i tutoriale AI | Lokalnie `.agents/skills/screen-tutorials/SKILL.md`; upstream `openscreen/plugin/skills/openscreen-demo/SKILL.md`; trasy `showcase` i `tutorial` |
| Profil marki dla Hypermotion | `hypermotion/skills/hypermotion-brand-profile/SKILL.md` |
| Reżyseria i produkcja explainera Hypermotion | `hypermotion/skills/hypermotion-explainer-director/SKILL.md` |
| Ilustracje i mechanizmy techniczne | `anatomy/SKILL.md` |
| Dobór animacji z biblioteki Motion Anything | `motion-anything/skills/motion-anything/SKILL.md`; przepisy w `recipes/` |
| Scenariusze, hooki, montaże i shorty | `video-agent-skills/skills/`; zacznij od `editing/` lub `studio-script/` |
| Napisy i operacje OpenClip | `openclip-agent-skills/skills/openclip/SKILL.md` oraz 9 wyspecjalizowanych skilli |
| Reguły motion, SFX i kontrola klatek | `claude-motion/.claude/skills/`: `motion-design`, `review-loop`, `sound-design`, `web-sims` |
| Film HTML, frame-by-frame i beat sync | `claude-motion-design/skill/motion-design/SKILL.md` |
| Planowanie, kierowanie produkcją i audyt | `awesome-motion-design-agent-skills/skills/`: `motion-director`, `remotion-video-agent`, `generative-media-director`, `web-motion-auditor`, `site-motion-excellence-director` |
| OpenDesign: motion i film | `open-design/skills/motion-design/`, `motion-lab/`, `video-hyperframes/`, `remotion/`; szablony `design-templates/hyperframes/`, `motion-frames/`, `video-shortform/` |

## Paczki iart

Każda paczka znajduje się w `tools/repos/iart-<nazwa-paczki>/`. Wymagania i instrukcje sprawdzamy w wybranym skillu, bez ładowania wszystkich paczek do kontekstu.

| Obszar | Paczki |
|---|---|
| Social, nagrania, reklamy | `tiktok-video-skills`, `text-message-video-skills`, `youtube-video-skills`, `ecommerce-video-skills`, `ad-video-skills`, `b-roll-skills` |
| Narracja i informacja | `explainer-video-skills`, `data-animation-skills`, `map-animation-skills`, `kinetic-typography-skills` |
| Warsztat motion | `motion-design-skills`, `freelance-motion-skills`, `lower-thirds-skills` |
| Kod, 3D i animacja | `web-animation-skills`, `webgl-animation-skills`, `manim-skills`, `generative-illustration-skills`, `javascript-animation-skills` |

## Zasady wyboru

- Dla pojedynczego filmu wybierz jeden główny silnik i mały zestaw uzupełniających skilli.
- Wskazuj zawsze repozytorium i pełną ścieżkę. Nazwy `motion-design` i `motion-director` występują w różnych źródłach; nie nadpisuj ich wspólną instalacją.
- `catalog.json` rozróżnia skille, recipes, szablony i fixture testowe; liczb plików nie traktuj jako liczby gotowych integracji.
- Skille publikacji, kont zewnętrznych i usług płatnych uruchamiaj tylko w zakresie aktualnego polecenia użytkownika. Ten etap obejmuje zebranie biblioteki.
