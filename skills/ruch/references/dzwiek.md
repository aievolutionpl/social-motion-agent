# Dźwięk pod ruch

Dźwięk potwierdza ruch, którego oko już się spodziewa. Każdy ważny ruch ma jeden dźwięk albo świadomą ciszę. Źródła: pliki użytkownika albo `SOUND EFFECTS/` (zasady głośności w `SOUND EFFECTS/README.md`: gain 0,3–0,5, domyślnie 0,4, pod lektorem 0,25–0,35, ambience ≤ 0,2). Muzyka tylko z licencją.

## Synchronizacja

| Zdarzenie | Start dźwięku | Przykład id |
|---|---|---|
| Uderzenie, lądowanie, zatrzymanie | klatka zatrzymania (± 0 klatek) | `impt-small-hit-drum`, `cinematic-impact` |
| Wjazd, przejazd, smagnięcie | 0,05–0,1 s **przed** ruchem | `fast-whoosh-118248`, `cool-whip-a` |
| Narastanie | koniec risera = klatka uderzenia | `sharp-riser`, `sudden-riser` |
| UI: klik, potwierdzenie | klatka reakcji UI, nie kursora | `click-3`, `pop`, `ding` |
| Licznik, pisanie | w tempie znaków; przytnij `duration` | `digital-count`, `keyboard-typing` |

## Przepisy

- **Odbicie:** `pop` na każdy styk, gain maleje z wysokością (np. 0,45 → 0,35 → 0,25), ostatni styk najcichszy. Ten sam plik ≤ 2 razy w filmie: przeplataj `pop` / `pop-2` / `sfx-pop`.
- **Skok:** krótki cichy dźwięk na antycypację (opcjonalnie), whoosh w locie, impact na lądowaniu.
- **Wysyłka (wiadomość, plik):** `sfx-swoosh` z ruchem w górę → `iphone-receive` lub `ding` na potwierdzeniu.
- **Logo:** jeden riser kończący się w klatce osiadania + jeden impact; nic więcej.
- **Lektor:** ducking muzyki −8 do −12 dB pod mową; efekty ≤ 0,35; cisza 0,2–0,4 s wokół najważniejszego słowa. Napisy z rzeczywistych znaczników słów, nie zgadywane.
- **Muzyka na uderzeniach:** akcenty obrazu na zmierzonej siatce bitów (pomiar z pliku audio, nie z deklarowanego BPM). Bez pomiaru nie deklaruj synchronizacji z muzyką.

## Realizacja w repo

```bash
python -S studio.py sfx find pop --category ui --max-duration 1
python -S studio.py edit output/jobs/ID fx --asset a-xxxx --name sfx-v1 \
  --effect sfx:file=pop,start=0.97,gain=0.45 \
  --effect sfx:file=pop-2,start=1.85,gain=0.35 \
  --effect sfx:file=sfx-pop,start=2.47,gain=0.25
```

Czasy styków bierz z kodu sceny (np. `window.__ruch.landed` albo tablicy w `T`), nie z oka. Własne syntezy dźwięku (np. Python + numpy/scipy) zapisuj jako pliki w jobie i dodawaj tak samo.

Cue sheet to plan. Sound design jest zrobiony dopiero po odsłuchu finalnego miksu: mowa czytelna, efekt nie jest pierwszym, co słychać, brak przesteru (`probe`).
