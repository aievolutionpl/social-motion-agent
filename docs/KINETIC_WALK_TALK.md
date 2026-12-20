# Kinetic Walk & Talk

Pionowa rolka z prezenterem idącym do kamery, małymi napisami prowadzącymi i dużymi
kinetycznymi hasłami. Tekst może przechodzić za sylwetką; krótkie zoomy, rozmycia
i punktowy dźwięk podkreślają znaczenie wypowiedzi. [Skill](../skills/kinetic-walk-talk/SKILL.md)
zawiera plan zdjęciowy, wariant AI, analizę referencji i biblię stylu.

## Rozpoczęcie

```bash
python -S studio.py route kinetic-walk-talk
python -S studio.py new "Moja rolka" --kind kinetic-walk-talk --format 9:16 --duration 30
# JOB to ścieżka zwrócona przez new
python -S studio.py walk-talk prepare JOB --mode footage
```

Tryby `footage`, `recording` i `ai` określają plan pozyskania ujęć. `prepare` tworzy
`source/walk-talk.json` i `source/walk-talk-plan.md`. Nie generuje filmów, nie
uruchamia płatnych usług i nie wypełnia odpowiedzi w briefie. Uzupełnij normalne
intake, research i storyboard rzeczywistymi informacjami. Znany styl jest już
kierunkiem wizualnym; nie trzeba zaczynać wyboru estetyki od nowa.

## Ujęcia, głos i sylwetka

**Nagranie realne:** kamera cofa się przed idącą osobą. Zachowaj pełną sylwetkę,
kontakt wzrokowy i przestrzeń nad głową. Nagraj bliski, wyraźny głos. Zmontuj bazę
przez istniejący workflow montażu do długości produkcji.

**AI:** skorzystaj z dostępnego, autoryzowanego dostawcy. Generuj krótkie ujęcia
tej samej osoby i stroju, bez napisów. Osobno kontroluj mowę, lip-sync i ciągłość
chodu. Prompty są w skillu; te lokalne komendy nie dostarczają generatora ani konta.

**Tekst za osobą:** przygotuj przezroczyste wycięcie postaci z identycznym pełnym
kadrem, długością, cropem i timingiem jak baza. Do ruchu używaj zgodnego z przeglądarką
wideo z alfą, np. sprawdzonego WebM; PNG z alfą nadaje się do scen nieruchomych.
`compose` nie segmentuje człowieka ani nie potwierdza jakości alfy. Obejrzyj włosy,
dłonie i nogi w ruchu. Obie warstwy dostają ten sam zoom, zachowując dopasowanie.

Zarejestruj pliki przez `asset-add`, np.:

```bash
python -S studio.py asset-add JOB --file base.mp4 --source "Własne nagranie" --rights "Własny materiał" --purpose "Baza spaceru"
python -S studio.py asset-add JOB --file presenter-alpha.webm --source "Wycięcie z własnej bazy" --rights "Własny materiał" --purpose "Sylwetka przed tekstem"
```

## Lokalne wycinanie sylwetki

Jeśli masz już przezroczysty WebM, zarejestruj go bezpośrednio. Gdy masz tylko bazę, wybierz jeden z dwóch wariantów. Oba wymagają FFmpeg z `libvpx-vp9` i ffprobe. Użyj identyfikatorów zwróconych przez `asset-add`.

**Mam gotową maskę.** Zarejestruj też film w odcieniach szarości. Biel oznacza postać, czerń oznacza tło. Taką maską może być np. wynik `--output-alpha` z [Robust Video Matting](https://github.com/PeterL1n/RobustVideoMatting).

```bash
python -S studio.py walk-talk matte JOB --base ID_BAZY --mask ID_MASKI
```

**Mam tylko nagranie.** Pobierz [rvm_mobilenetv3_fp32.onnx z wydania v1.0.0](https://github.com/PeterL1n/RobustVideoMatting/releases/tag/v1.0.0) poza repozytorium. Sprawdź warunki użycia modelu i materiału do swojego projektu. Użyj osobnego środowiska Pythona i uruchom komendę bez `-S`.

```bash
python -m venv .venv
# Linux i macOS
. .venv/bin/activate
# Na Windows w PowerShell zamiast powyższego polecenia aktywacji
# .venv\Scripts\Activate.ps1
python -m pip install -r requirements-rvm.txt
python studio.py walk-talk matte JOB --base ID_BAZY --model /path/to/rvm_mobilenetv3_fp32.onnx
```

Model działa lokalnie na CPU, klatka po klatce. Program sprawdza SHA-256 wag przed uruchomieniem i nie pobiera ich samodzielnie. Jest to opcjonalny etap. Wariant z gotową maską działa bez pakietów pip.

Obraz i maska muszą obejmować czas produkcji, mieć taki sam kadr, rozdzielczość i stały klatkaż. Użyj plików MP4, MOV lub WebM z parzystymi wymiarami, kwadratowymi pikselami, bez obrotu w metadanych, od czasu zero. W przypadku nagrania z telefonu najpierw przygotuj właściwie obróconą bazę o stałym klatkażu. Dopiero z niej wyprowadź maskę.

Polecenie rejestruje nowy, wyciszony WebM z alfą. Wstaw zwrócone `background_asset` i `foreground_asset` do `source/walk-talk.json` i ustaw `behind_subject` przy wybranym haśle. Plik z tekstami zostaje bez zmian. Po zmianie ujęcia wykonaj nową maskę. Kompozycja sprawdza zgodność sumy nagrania z zapisaną sumą bazy maski.

Licznik `frames_with_alpha_contrast` podaje, ile klatek ma jednocześnie przezroczyste i kryjące obszary w próbce 32 × 32. Brak takich klatek przerywa zapis. Obejrzyj włosy, palce i ruch przy krawędzi kadru, szczególnie po zmianie ujęcia. Maska może objąć kilka osób.

## Specyfikacja kompozycji

Edytuj `source/walk-talk.json`. Poniższe identyfikatory są opisowe; wstaw rzeczywiste
ID zwrócone przez `asset-add`. Przykładowe słowa i sekundy zastąp treścią oraz czasami
z końcowego głosu.

```json
{
  "schema_version": 1,
  "mode": "footage",
  "background_asset": "ID_BAZY",
  "foreground_asset": "ID_SYLWETKI",
  "audio_asset": null,
  "captions": [
    {"start": 0, "end": 0.8, "text": "Pokaż proces."},
    {"start": 0.8, "end": 1.7, "text": "Krok po kroku."}
  ],
  "accents": [
    {"start": 0.1, "end": 1.7, "text": "OD POMYSŁU\nDO FILMU", "color": "blue", "behind_subject": true, "x": 50, "y": 23, "size": 140}
  ],
  "punches": [{"start": 1.7, "end": 2.2, "zoom": 1.12}],
  "sound_cues": [{"start": 1.65, "end": 2.2, "note": "Krótki whoosh na zmianę skali; do wykonania w miksie"}]
}
```

`captions` są małe i białe. `accents` mogą występować z przodu lub z tyłu; kolory:
`white`, `black`, `orange`, `blue`, `cyan`. `x/y` są procentami, `size` to piksele
w kompozycji 1080×1920. Niezależne akcenty mogą się nakładać, gdy układ tego wymaga.
Podpisy i zoomy nie mogą nakładać się we własnej warstwie czasowej. Wszystkie czasy
muszą mieścić się w produkcji. Hasło za sylwetką wymaga `foreground_asset`.

```bash
python -S studio.py setup
python -S studio.py walk-talk compose JOB
python -S studio.py render-html JOB --name walk-talk-v1 --quality draft
python -S studio.py probe JOB --render renders/walk-talk-v1.mp4
python -S studio.py sheet JOB --render renders/walk-talk-v1.mp4
```

Komenda sprawdza ID, sumy plików, długość mediów i wymiary warstw. Kopiuje wybrane
media, font z licencją i przypięty GSAP do `source/`, tworząc edytowalne `index.html`.
Kompozycja ma deterministyczne `window.seek(t)` i pauzowaną oś GSAP dla HyperFrames.
Istniejące pliki kompozycji są zachowywane; przed ponownym compose przenieś poprzedni
`index.html` i zmieniane zależności do własnej wersji źródeł. Możesz też edytować HTML.

Nie są automatycznie wykonywane: zmiana pleneru dzień/noc, licznik dowodu, grafiki 3D,
segmentacja, wygenerowanie prezentera ani synteza muzyki. Agent może dodać je do
edycyjnych źródeł przy pomocy dostępnych narzędzi. Sam compose jest lokalnym etapem
kompozycji i nie zmienia bramek renderowania ani oceny produkcji.

## Dźwięk

Domyślnie film zachowuje oryginalną ścieżkę bazy. Jeżeli `audio_asset` wskazuje
zarejestrowany pełny miks, baza i sylwetka są wyciszane, a ten miks zastępuje audio.
Zapobiega to podwajaniu narracji. Przygotuj go z głosu, podkładu i wykonanych SFX.
`sound_cues` to wyłącznie notatki dla montażysty.

Wyszukaj lokalne próbki: `python -S studio.py sfx find whoosh --category transition`.
Stosuj [zasady biblioteki](../SOUND%20EFFECTS/README.md), w tym maksymalny gain 0.5.
Możesz dodać SFX do renderu przez istniejące `studio.py edit JOB fx`, zarejestrować
nowy wynik i sprawdzić finalny plik. Analiza oryginału nie ustaliła utworu ani BPM;
propozycja elektronicznego instrumentalu jest kierunkiem nowej muzyki.

## Kontrola i instalacja

Sprawdź maski w ruchu, synchronizację z rzeczywistą mową, polskie znaki, czytelność
na telefonie, CTA oraz końcowy miks. Normalny workflow wymaga recenzji tego samego
renderu i SHA przed `pack`. Bez odsłuchu nie wpisuj zatwierdzenia audio.

```bash
python -S scripts/install_skill.py --skill kinetic-walk-talk --agent codex
python -S scripts/install_skill.py --skill kinetic-walk-talk --agent codex --execute
```

Ten sam wybór działa z `--agent claude|hermes` i `--dest`. Instalator zachowuje
różniące się istniejące instalacje. Skill zawiera trzy referencje tekstowe; źródłowa
rolka i kadry użytkownika pozostają poza publiczną dystrybucją.
