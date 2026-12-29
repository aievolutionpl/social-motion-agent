"""Find editable source ranges from measured local transcripts."""
import json
import math
import re
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path

import studio_core as core
from editor_workspace import probe


def media(folder, asset_id):
    item = next((a for a in core.read(folder / "assets.json")["items"] if a["id"] == asset_id), None)
    if not item or not re.fullmatch(r"[A-Za-z0-9_-]+", asset_id):
        raise ValueError("Unknown registered asset")
    path = core.local(folder, item["path"])
    if core.sha(path) != item["sha256"]:
        raise ValueError("Registered media changed. Register the new file.")
    return item, path


def phrases(data, duration):
    """Accept native Whisper segments, whisper.cpp JSON or measured words."""
    if not isinstance(data, dict):
        raise ValueError("Expected an alignment object")
    rows = data.get("segments", data.get("transcription", data.get("words")))
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected measured segments or words")
    previous = 0.0
    result = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Invalid transcript row")
        if "offsets" in row:
            start = float(row["offsets"]["from"]) / 1000
            end = float(row["offsets"]["to"]) / 1000
        else:
            start, end = float(row["start"]), float(row["end"])
        words = row.get("text", row.get("word"))
        if not isinstance(words, str) or not words.strip():
            raise ValueError("Empty transcript phrase")
        if not (math.isfinite(start) and math.isfinite(end) and 0 <= start < min(end, duration)
                and start >= previous - .03 and end <= duration + .1):
            raise ValueError("Transcript times outside source or out of order")
        previous = end
        result.append({"in_sec": start, "out_sec": min(end, duration), "quote": words.strip()})
    if "words" in data and "segments" not in data and "transcription" not in data:
        grouped = []
        for word in result:
            if (grouped and word["in_sec"] - grouped[-1]["out_sec"] < .65
                    and word["out_sec"] - grouped[-1]["in_sec"] < 10
                    and not grouped[-1]["quote"].endswith((".", "?", "!"))):
                grouped[-1]["quote"] += " " + word["quote"]
                grouped[-1]["out_sec"] = word["out_sec"]
            else:
                grouped.append(dict(word))
        return grouped
    return result


def index(folder, asset_id, *, transcript=None, model=None, executable="whisper-cli"):
    if bool(transcript) == bool(model):
        raise ValueError("Choose a measured transcript or a local whisper.cpp model")
    item, path = media(folder, asset_id)
    info = probe(path)
    if not any(s["codec_type"] == "audio" for s in info["streams"]):
        raise ValueError("Source has no audio to transcribe")
    duration = float(info["format"]["duration"])
    if transcript:
        data = core.read(core.local(folder, transcript))
        origin = "imported"
    else:
        binary = shutil.which(executable)
        if not binary or not Path(model).is_file():
            raise ValueError("Install whisper-cli and supply a local model, or import a measured transcript")
        with tempfile.TemporaryDirectory() as temp:
            wav = Path(temp) / "speech.wav"
            prefix = Path(temp) / "speech"
            subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-vn", "-ar", "16000",
                            "-ac", "1", "-c:a", "pcm_s16le", str(wav)], check=True, timeout=1800)
            language = core.read(folder / "job.json")["language"]
            subprocess.run([binary, "-m", str(Path(model).resolve()), "-f", str(wav), "-l", language,
                            "-oj", "-of", str(prefix)], check=True, timeout=3600, stdout=subprocess.DEVNULL)
            data = json.loads(prefix.with_suffix(".json").read_text(encoding="utf-8-sig"))
        origin = "whisper.cpp"
    ranges = phrases(data, duration)
    core.write(core.local(folder, f"notes/transcripts/{asset_id}.json", exists=False),
               {"asset_id": asset_id, "sha256": item["sha256"], "source": origin, "duration_sec": duration, "ranges": ranges})
    return len(ranges)


def tokens(text):
    text = unicodedata.normalize("NFKD", text.casefold().replace("ł", "l"))
    return set(re.findall(r"[a-z0-9]{3,}", "".join(c for c in text if not unicodedata.combining(c))))


# A small offline editorial heuristic, not semantic analysis or a performance predictor.
STOPWORDS = {"jak", "jest", "mnie", "sie", "the", "and", "for", "dla", "this", "that",
             "czy", "nie", "ale", "wiec", "then", "you", "your", "with", "from"}
PAYOFF = {"wynik", "dziala", "gotowe", "efekt", "oszczed", "udalo", "result", "works",
          "saved", "done", "because", "dlatego", "konkretnie", "instead", "zamiast"}
DEPENDENT = {"i", "a", "ale", "wiec", "bo", "oraz", "and", "but", "so", "then", "because",
             "also", "this", "that", "to", "tego", "tam"}
TERMINAL = re.compile(r"[.!?…][\s\"')»]*$")


def _end_thought(quote):
    return bool(TERMINAL.search(quote))


def _ranges(record):
    """Validate the persisted range metadata again before using it for edit decisions."""
    if not isinstance(record, dict):
        raise ValueError("Invalid measured transcript object")
    rows = record.get("ranges")
    duration = record.get("duration_sec")
    if duration is not None and (isinstance(duration, bool) or not isinstance(duration, (int, float))
                                 or not math.isfinite(duration) or duration <= 0):
        raise ValueError("Invalid transcript duration")
    if not isinstance(rows, list) or not rows:
        raise ValueError("No measured transcript ranges")
    result, previous = [], 0.0
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Invalid transcript range")
        start, end, quote = row.get("in_sec"), row.get("out_sec"), row.get("quote")
        if (any(isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x)
                for x in (start, end)) or start < 0 or start >= end or start < previous - .03
                or (duration is not None and end > duration + .03)
                or not isinstance(quote, str) or not quote.strip()):
            raise ValueError("Invalid measured transcript range")
        result.append({"in_sec": start, "out_sec": end, "quote": quote})
        previous = end
    return result


def thought_ranges(rows, max_sec=15.0, max_gap=.65):
    """Join only adjacent incomplete ASR fragments; preserve every source boundary and quote."""
    groups = []
    for row in rows:
        if (groups and not _end_thought(groups[-1][-1]["quote"])
                and row["in_sec"] - groups[-1][-1]["out_sec"] <= max_gap
                and row["out_sec"] - groups[-1][0]["in_sec"] <= max_sec):
            groups[-1].append(row)
        else:
            groups.append([row])
    return [{
        "in_sec": g[0]["in_sec"], "out_sec": g[-1]["out_sec"],
        "quote": " ".join(r["quote"] for r in g),
        "source_ranges": g,
        "thought_complete": _end_thought(g[-1]["quote"]),
    } for g in groups]


def _dependent_start(quote):
    first = re.match(r"[\s\"'„«(]*([\w]+)", quote.casefold())
    if not first:
        return False
    return "".join(c for c in unicodedata.normalize("NFKD", first.group(1).replace("ł", "l"))
                   if not unicodedata.combining(c)) in DEPENDENT


def _score(row, wanted):
    quote = row["quote"]
    content = tokens(quote)
    matches = sorted(term for term in wanted if any(w == term or
                     (len(term) >= 4 and w.startswith(term[:4])) for w in content))
    question = quote.rstrip().endswith("?")
    concrete = bool(re.search(r"\d", quote))
    payoff = any(any(w.startswith(p) for p in PAYOFF) for w in content)
    dependent = _dependent_start(quote)
    meaningful = len(content - STOPWORDS)
    score = 4 * len(matches) + (2 if row["thought_complete"] else -2)
    score += int(question) + int(concrete) + int(payoff)
    score -= 2 * int(dependent) + 2 * int(meaningful < 3)
    reasons = []
    if matches:
        reasons.append("zgodność z tematem: " + ", ".join(matches))
    if len(row["source_ranges"]) > 1:
        reasons.append("połączone sąsiednie fragmenty bez dopisywania słów")
    if row["thought_complete"]:
        reasons.append("zakończenie wypowiedzi")
    else:
        reasons.append("niepełna myśl — sprawdź kontekst")
    if question:
        reasons.append("pytanie na otwarcie")
    if concrete:
        reasons.append("konkretna liczba")
    if payoff:
        reasons.append("sygnał rezultatu lub wyjaśnienia — zweryfikuj znaczenie")
    if dependent:
        reasons.append("początek zależny od wcześniejszego kontekstu")
    if meaningful < 3:
        reasons.append("bardzo krótki fragment")
    return score, reasons


def _duplicate(a, b):
    if " ".join(a["quote"].casefold().split()) == " ".join(b["quote"].casefold().split()):
        return True
    # Never conflate positive and negative claims based on shared vocabulary.
    def negation(quote):
        return set(re.findall(r"\b(?:nie|bez|nigdy|no|not|never|without|cannot)\b|n[’']t\b", quote.casefold()))
    if negation(a["quote"]) != negation(b["quote"]):
        return False
    aa, bb = tokens(a["quote"]) - STOPWORDS, tokens(b["quote"]) - STOPWORDS
    # Require enough distinctive words; short similar phrases may be different claims.
    # Different numbers are meaningful, so never suppress variants on vocabulary alone.
    if re.findall(r"\d+(?:[.,]\d+)?", a["quote"]) != re.findall(r"\d+(?:[.,]\d+)?", b["quote"]):
        return False
    return min(len(aa), len(bb)) >= 5 and len(aa & bb) / len(aa | bb) >= .8


def shortlist(folder, query="", asset_id=None):
    wanted = tokens(query) - STOPWORDS
    ranked = []
    missing = []
    for asset in core.read(folder / "assets.json")["items"]:
        if asset_id and asset["id"] != asset_id:
            continue
        path = core.local(folder, f"notes/transcripts/{asset['id']}.json", exists=False)
        if not path.is_file():
            missing.append(asset["id"])
            continue
        record = core.read(path)
        if (not isinstance(record, dict) or record.get("asset_id") != asset["id"] or record.get("sha256") != asset["sha256"]
                or core.sha(core.local(folder, asset["path"])) != record["sha256"]):
            raise ValueError("Stale transcript for " + asset["id"])
        for row in thought_ranges(_ranges(record)):
            score, reasons = _score(row, wanted)
            entry = {**row, "asset_id": asset["id"], "reason": ", ".join(reasons),
                     "editorial_score": score,
                     "clip": {"asset_id": asset["id"], "in_sec": row["in_sec"],
                              "duration_sec": round(row["out_sec"] - row["in_sec"], 6),
                              "fit": "cover", "keep_audio": True}}
            ranked.append((score, entry))
    # Tie-break by asset ID and source time, independent of manifest ordering.
    ranked.sort(key=lambda it: (-it[0], it[1]["asset_id"], it[1]["in_sec"]))
    choices, suppressed = [], 0
    for _, entry in ranked:
        if any(_duplicate(entry, prior) for prior in choices):
            suppressed += 1
            continue
        if len(choices) < 3:
            choices.append(entry)
    return {"candidates": choices, "without_transcript": missing,
            "scoring": "deterministic editorial heuristic; no semantic inference or predicted engagement",
            "suppressed_duplicates": suppressed}
