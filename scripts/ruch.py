"""RUCH: każdy ruch ma swoją krzywą. Krzywe, gęstość briefu i lint zasady nadrzędnej.

Zasada nadrzędna: żadne dwa ruchy w ujęciu nie mają tej samej krzywej, czasu i startu,
chyba że to celowe. Moduł sprawdza kod i liczby, nie gust: nie zastępuje przeglądu klatek
(`studio.py sheet`, `studio.py polish`) ani odsłuchu. Zasady w skills/ruch/SKILL.md.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from pathlib import Path

# Profil ruchu → krzywa helpera (templates/motion-helpers.js), odpowiednik GSAP, zakres czasu, dźwięk.
CURVES = [
    {"id": "land", "kiedy": "element wjeżdża i zatrzymuje się na swoim miejscu (tytuł, karta, logo)",
     "helper": "RUCH.land", "gsap": "power4.out", "czas_s": [0.45, 0.7], "sfx": "impact albo ui (klatka zatrzymania)"},
    {"id": "settle", "kiedy": "lekki element ląduje z jednym małym przeregulowaniem (chip, ikona, naklejka)",
     "helper": "RUCH.settle / stepSpring(t, t0, 0.62, 11)", "gsap": "back.out(1.4)", "czas_s": [0.5, 0.8], "sfx": "pop, click"},
    {"id": "heavy", "kiedy": "ciężki obiekt: krótkie cofnięcie, wolny rozpęd, pewne zatrzymanie (produkt, blok, liczba)",
     "helper": "RUCH.heavy", "gsap": "power3.inOut + krótki ruch wstecz przed startem", "czas_s": [0.8, 1.4], "sfx": "impact niski, deep hit"},
    {"id": "whip", "kiedy": "smagnięcie: przejście, szybki przejazd kamery, zmiana sceny; prawie cały dystans w środku",
     "helper": "RUCH.whip + directionalBlur(speedAmount(...))", "gsap": "expo.inOut", "czas_s": [0.18, 0.35], "sfx": "transition (whoosh) 0.05–0.1 s przed ruchem"},
    {"id": "float", "kiedy": "spokój, oddech, idle, unoszenie tła i drobnych elementów",
     "helper": "RUCH.float", "gsap": "sine.inOut", "czas_s": [3, 6], "sfx": "brak albo ambience ≤ 0.2"},
    {"id": "pop", "kiedy": "UI: przycisk, powiadomienie, licznik, ikona potwierdzenia",
     "helper": "RUCH.pop", "gsap": "back.out(2.2)", "czas_s": [0.3, 0.5], "sfx": "ui: click, pop, ding"},
    {"id": "exit", "kiedy": "wyjście: krócej niż wejście (55–65% jego czasu), bez hamowania",
     "helper": "RUCH.exit", "gsap": "power2.in", "czas_s": [0.25, 0.45], "sfx": "zwykle bez dźwięku"},
    {"id": "bounce", "kiedy": "odbicia: każde niżej (× 0.45–0.6), krócej (× √ratio), ugięcie na styku",
     "helper": "bounce(t, start, {ratio}) + squashStretch()", "gsap": "osobne tweeny lotu na każde odbicie", "czas_s": [1.5, 3.0], "sfx": "pop na każdy styk, gain maleje z wysokością"},
]

# Emocja → tempo. Jedno zdanie emocji z briefu wybiera wiersz; każdy ruch dziedziczy jego mnożniki.
EMOTIONS = {
    "energia": {"tempo": 0.8, "krzywe": ["whip", "land", "pop"], "trzymanie_s": 0.6, "kamera": "szybki dryf, cięcia na uderzeniach"},
    "ciezar": {"tempo": 1.3, "krzywe": ["heavy", "land"], "trzymanie_s": 1.2, "kamera": "wolny push-in, nisko"},
    "spokoj": {"tempo": 1.5, "krzywe": ["float", "settle"], "trzymanie_s": 1.6, "kamera": "ledwo widoczny dryf, brak cięć w pół ruchu"},
    "elegancja": {"tempo": 1.25, "krzywe": ["land", "float"], "trzymanie_s": 1.4, "kamera": "powolny tor po łuku"},
    "zabawa": {"tempo": 0.9, "krzywe": ["settle", "pop", "bounce"], "trzymanie_s": 0.8, "kamera": "lekkie podskoki na akcentach"},
    "napiecie": {"tempo": 1.1, "krzywe": ["heavy", "whip"], "trzymanie_s": 0.9, "kamera": "stały, wolny push-in, ucięcie na uderzeniu"},
}
_ALIASES = {"ciężar": "ciezar", "spokój": "spokoj", "napięcie": "napiecie", "pewność": "ciezar", "pewnosc": "ciezar",
            "szybko": "energia", "dynamika": "energia", "ciężko": "ciezar", "ciezko": "ciezar", "spokojnie": "spokoj",
            "elegancko": "elegancja", "zabawnie": "zabawa", "humor": "zabawa"}


def curves() -> dict:
    return {"curves": CURVES, "emotions": EMOTIONS,
            "rule": "Żadne dwa ruchy w ujęciu nie mają tej samej krzywej, czasu i startu, chyba że to celowe.",
            "note": "Zakresy to punkty startowe dla 30 fps. Ostateczny czas ustala się na arkuszu klatek i w ruchu."}


def density(duration: float, events: int, transition_types: int = 0, words: int = 0,
            fmt: str = "9:16", emotion: str = "") -> dict:
    """Licz gęstość przy briefie: czy oko nadąży. Zwraca werdykt i konkretne cięcia/wydłużenia."""
    if duration <= 0 or duration > 600:
        raise ValueError("Czas filmu musi być w zakresie 0–600 s")
    if events < 0 or transition_types < 0 or words < 0:
        raise ValueError("Liczby zdarzeń, przejść i słów nie mogą być ujemne")
    key = _ALIASES.get(emotion.lower(), emotion.lower()) if emotion else ""
    if key and key not in EMOTIONS:
        raise ValueError(f"Nieznana emocja: {emotion}. Dostępne: {', '.join(EMOTIONS)}")
    tempo = EMOTIONS[key]["tempo"] if key else 1.0
    phone = fmt in ("9:16", "4:5")
    min_gap = 1.2 * tempo                                  # średni odstęp między głównymi zdarzeniami
    max_events = max(1, math.floor(duration / min_gap))
    max_types = min(5, 1 + math.floor(duration / 6))       # różne rodzaje przejść w całym filmie
    wps = 2.5 if phone else 3.0                            # słowa na sekundę, które widz realnie przeczyta
    read_s = words / wps + 0.4 * math.ceil(words / 6) if words else 0.0
    read_share = read_s / duration
    issues, fixes = [], []
    if events > max_events:
        issues.append(f"{events} głównych zdarzeń w {duration:g} s: średnio co {duration / events:.2f} s; oko potrzebuje ~{min_gap:.1f} s")
        fixes.append(f"zostaw najwyżej {max_events} zdarzeń albo wydłuż film do {math.ceil(events * min_gap)} s")
    if transition_types > max_types:
        issues.append(f"{transition_types} rodzajów przejść; przy {duration:g} s czytelne jest najwyżej {max_types}")
        fixes.append(f"wybierz {max_types} rodzaje przejść i powtarzaj je jako motyw")
    if read_share > 0.6:
        issues.append(f"tekst wymaga ~{read_s:.1f} s czytania ({read_share:.0%} filmu)")
        fixes.append(f"skróć tekst do ~{int(duration * 0.6 * wps * 0.8)} słów albo wydłuż film do {math.ceil(read_s / 0.6)} s")
    verdict = "ok" if not issues else ("za gęsto" if len(issues) > 1 or events > max_events * 1.5 else "na granicy")
    return {"verdict": verdict, "duration_s": duration, "format": fmt, "emotion": key or None,
            "limits": {"max_main_events": max_events, "min_gap_s": round(min_gap, 2), "max_transition_types": max_types,
                       "reading_words_per_s": wps},
            "measured": {"main_events": events, "transition_types": transition_types, "words": words,
                         "reading_s": round(read_s, 1), "reading_share": round(read_share, 2)},
            "issues": issues, "fixes": fixes,
            "note": "Heurystyka do rozmowy przy briefie. Pierwsza wersja prawie zawsze jest za szybka; ostatecznie decyduje obejrzenie w ruchu."}


_COMMENTS = re.compile(r"/\*.*?\*/|(?<![:\"'\\])//[^\n]*", re.DOTALL)
_OBJ = re.compile(r"\{[^{}]*\}")
_EASE = re.compile(r"\bease\s*:\s*[\"'`]([^\"'`]+)[\"'`]")
_DUR = re.compile(r"\bduration\s*:\s*([0-9]*\.?[0-9]+)")
_PROPS = re.compile(r"\b(?:x|y|xPercent|yPercent|opacity|autoAlpha|scale|scaleX|scaleY|rotation|filter|width|height|"
                    r"left|top|clipPath|backgroundColor|color)\s*:")
_STAGGER_NUM =re.compile(r"\bstagger\s*:\s*([0-9]*\.?[0-9]+)\s*[,}]")
_HELPER = re.compile(r"\b(RUCH\.\w+|easeOut\(\s*\d*\s*\)|easeIn\(\s*\d*\s*\)|easeInOut\(\s*\d*\s*\)|backOut\([^)]*\)|"
                     r"elasticOut\([^)]*\)|spring\([^)]*\)|stepSpring\(|bounce\()")
_STAGE_BLUR = re.compile(r"(?:^|[}\s,])(?:html|body|#stage|\.stage|#root|\.root|#app|\.world|#world)\s*\{[^}]*\bfilter\s*:\s*[^;}]*blur\(",
                         re.IGNORECASE)


def lint(path: Path) -> dict:
    """Sprawdza nawyki animacji z AI w kodzie sceny: jedna krzywa, te same czasy, równy stagger, rozmyty cały kadr."""
    path = Path(path)
    if not path.is_file():
        raise ValueError(f"Brak pliku {path}")
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() in (".html", ".htm"):
        code = "\n".join(re.findall(r"<script\b[^>]*>(.*?)</script>", raw, re.DOTALL | re.IGNORECASE))
        styles = "\n".join(re.findall(r"<style\b[^>]*>(.*?)</style>", raw, re.DOTALL | re.IGNORECASE))
    else:
        code, styles = raw, ""
    code = _COMMENTS.sub("", code)
    tweens = []
    for obj in _OBJ.findall(code):
        ease, dur = _EASE.search(obj), _DUR.search(obj)
        if ease or (dur and _PROPS.search(obj)):
            tweens.append((ease.group(1) if ease else "power1.out", float(dur.group(1)) if dur else 0.5))
    helpers = [re.sub(r"\s+", "", m) for m in _HELPER.findall(code)]
    eases = Counter([e for e, _ in tweens] + helpers)
    pairs = Counter(tweens)
    warnings = []
    total = sum(eases.values())
    if total >= 4 and len(eases) == 1:
        only = next(iter(eases))
        warnings.append({"check": "one-curve", "curve": only, "uses": total,
                         "message": f"Jedna krzywa ({only}) na {total} ruchów: dobierz krzywą do ciężaru (land, heavy, whip, settle, float)"})
    for (ease, dur), n in pairs.items():
        if n >= 4:
            warnings.append({"check": "same-motion", "ease": ease, "duration": dur, "uses": n,
                             "message": f"{n} ruchów z tą samą krzywą i czasem ({ease}, {dur} s); zasada nadrzędna wymaga różnicy, chyba że to celowy rytm"})
    for m in _STAGGER_NUM.finditer(code):
        warnings.append({"check": "uniform-stagger", "stagger": float(m.group(1)),
                         "message": "Równy stagger wygląda mechanicznie: jeden lider, reszta w nierównych odstępach (leaderOffsets albo stagger z funkcją)"})
    if _STAGE_BLUR.search(styles):
        warnings.append({"check": "frame-blur", "message": "Rozmycie całego kadru: rozmywaj tylko to, co szybko jedzie, wzdłuż kierunku ruchu"})
    camera = bool(re.search(r"shotCamera|cameraDrift|cameraTransform|\.camera\b|#camera|camera\s*[:=]", code))
    if not camera and (tweens or helpers):
        warnings.append({"check": "static-camera", "message": "Nie widać kamery: dodaj lekki, jednokierunkowy dryf (cameraDrift), zmiana kierunku tylko na cięciu"})
    return {"file": str(path), "passed": True, "warnings": warnings,
            "metrics": {"tweens": len(tweens), "helper_curves": len(helpers), "distinct_curves": len(eases),
                        "curve_counts": dict(eases.most_common(8))},
            "note": "Heurystyka statyczna, tylko ostrzeżenia. Zasady sprawdzasz na arkuszu klatek i w ruchu; brak ostrzeżeń nie jest akceptacją."}
