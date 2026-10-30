"""Pure, deterministic text signals for editorial requirement review.

Signals identify review work, never a legal error or an instruction to split text.
All spans use Python/Unicode code-point offsets into the unchanged ``text``.
The caller chooses candidates and adds canonical and original-source context.
"""

from __future__ import annotations

import math
import re
from typing import Any


WORD = re.compile(r"\w+(?:[-/'’]\w+)*", re.UNICODE)
SECTION = re.compile(r"(?<![\w.])(?:[A-Z](?:\.\d{1,2}){1,4}|\d{1,2}(?:\.\d{1,2}){1,4})\.?(?![\w.]|\d)")
ABBREVIATIONS = re.compile(
    r"\b(?:z\s*\.\s*B\.|u\s*\.\s*a\.|d\s*\.\s*h\.|o\s*\.\s*g\.|"
    r"s\s*\.\s*o\.|s\s*\.\s*u\.|i\s*\.\s*V\s*\.\s*m\.|"
    r"bzw\.|ggf\.|vgl\.|gem\.|einschl\.|ausschl\.|mind\.|max\.|min\.|"
    r"ca\.|inkl\.|Abs\.|Abschn\.|Art\.|Nr\.|Nrn\.|Ziff\.|Zf\.|Buchst\.|S\.|BGBl\.|GVBl\.|"
    r"Dr\.|Prof\.|ff\.|etc\.)", re.IGNORECASE,
)
MONTHS = "Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember"
REFERENCE_END = re.compile(r"(?:§{1,2}|\b(?:Abs\.|Art\.|Nr\.|Ziff\.|Absatz|Artikel|Nummer|Ziffer|Zf\.|Anlage))\s*$")
DANGLING_END = re.compile(
    r"\b(?:und|oder|sowie|beziehungsweise|gemäß|nach|von|des|der|dem|den|die|das|"
    r"ein|eine|einer|eines|einem|einen|durch|mit|im|in|auf|für|zu|zum|zur|"
    r"zwischen|einschließlich|bezüglich)\s*$", re.IGNORECASE,
)
FINITE_VERB = re.compile(
    r"\b(?:ist|sind|wird|werden|wurde|wurden|muss|müssen|kann|können|darf|dürfen|"
    r"soll|sollen|hat|haben|beträgt|erfolgt|gelten|gilt|besteht|bleibt|zulässig)\b",
    re.IGNORECASE,
)

# A short nominal ending can be a heading. This is a morphology guard, not a
# corpus length threshold: twelve words accommodates the observed section titles
# while refusing an entire following paragraph as a supposed heading.
MAX_HEADING_WORDS = 12
# Two topics often describe a condition and its exception. Three disjoint, already
# annotated topics are useful supporting evidence, never a split decision.
MIN_DISTINCT_TOPICS = 3


def is_source_context(requirement: dict[str, Any]) -> bool:
    """Recognise the explicit context role/type, without guessing from prose."""
    return requirement.get("role") == "source_context" or requirement.get("kind") == "source_context"


def count_sentences_heuristic(text: str) -> int:
    """Estimate sentences, protecting common German abbreviations and numbers.

    This is not a linguistic parser. Dates, decimals, legal numbering, headings,
    and abbreviation-final sentences are intrinsically ambiguous. A final
    nonempty fragment counts once; line breaks alone never count as sentences.
    """
    if not text.strip():
        return 0
    protected = ABBREVIATIONS.sub(lambda match: match[0].replace(".", "·"), text)
    def protect_number(match: re.Match[str]) -> str:
        value = match[0]
        following = match.string[match.end():].lstrip()
        # A terminal dot in "Nummer 4.2. Danach ..." can end a sentence.
        # Preserve it before a capitalised continuation, unless the number is
        # itself a leading heading. Internal dots are always protected.
        leading = not match.string[:match.start()].strip()
        if value.endswith(".") and following[:1].isupper() and not leading:
            return value[:-1].replace(".", "·") + "."
        return value.replace(".", "·")

    protected = re.sub(r"\b\d{1,2}\.\d{1,2}\.(?:\d{2,4})?", protect_number, protected)
    protected = re.sub(
        rf"\b\d{{1,2}}\.(?=\s+(?:{MONTHS})\b)",
        lambda match: match[0].replace(".", "·"), protected,
    )
    protected = SECTION.sub(protect_number, protected)
    protected = re.sub(r"(?<=\d)\.(?=\d)", "·", protected)
    protected = re.sub(
        r"(?m)(^\s*|(?<=[;:])\s+)(\d{1,2}|[a-z])\.(?=\s)",
        lambda match: match[0].replace(".", "·"), protected,
    )
    endings = list(re.finditer(r"[.!?]+(?=\s|$)", protected))
    tail = protected[endings[-1].end():] if endings else protected
    return len(endings) + int(bool(tail.strip(" \t\r\n\"'”’»)]}")))


def _lengths(text: str) -> dict[str, int]:
    return {
        "characters": len(text),
        "words": len(WORD.findall(text)),
        "sentences_heuristic": count_sentences_heuristic(text),
    }


def build_profile(requirements: list[dict[str, Any]]) -> dict[str, Any]:
    """Calibrate nearest-rank quantiles on the full active canonical population.

    Call before scope filters. Normal requirements and explicit source contexts
    form separate populations. p95 describes the long tail; p99 makes extreme
    lengths visible. Neither quantile is evidence of an error.
    """
    groups: dict[str, list[dict[str, int]]] = {"requirement": [], "source_context": []}
    for requirement in requirements:
        if requirement.get("lifecycle", {}).get("status") == "superseded":
            continue
        group = "source_context" if is_source_context(requirement) else "requirement"
        groups[group].append(_lengths(requirement["text"]))
    populations = {}
    for group, rows in groups.items():
        population: dict[str, Any] = {"count": len(rows), "thresholds": {}}
        for metric in ("characters", "words", "sentences_heuristic"):
            values = sorted(row[metric] for row in rows)
            distribution = {
                f"p{percent}": values[math.ceil(percent * len(values) / 100) - 1] if values else None
                for percent in (50, 75, 90, 95, 99)
            }
            distribution["max"] = values[-1] if values else None
            population[metric] = distribution
            population["thresholds"][metric] = distribution["p95"]
        populations[group] = population
    return {
        "method": {
            "quantile": "nearest rank: sorted_values[ceil(p * n) - 1]",
            "population": "All active requirements before selection; explicit source_context is separate.",
            "characters": "Unicode code points in the unchanged stored text, including whitespace.",
            "words": "Unicode word tokens; hyphen, slash and apostrophe compounds stay together.",
            "sentences_heuristic": "Protected German abbreviations/numbers; punctuation and final fragment, not PDF lines.",
            "length_signal": "At least one metric strictly exceeds its own population p95; correlated measures form one family.",
        },
        "populations": populations,
    }


def _span(text: str, start: int, end: int) -> dict[str, Any]:
    return {"start": start, "end": end, "text": text[start:end]}


def _list_spans(text: str) -> list[dict[str, Any]]:
    positions = {}
    # Inline typographic bullets are common after PDF line folding. Dashes count
    # only at line starts: punctuation dashes and date ranges are not list items.
    patterns = (
        r"[•●▪▫➢‣◦]",
        r"(?m)^\s*[-–—](?=\s)",
        r"(?m)^\s*(?:\d{1,2}[.)]|[a-z][.)])(?=\s)",
        r"(?<![\w(])(?:[a-z]\)|\(\d{1,2}\)|\d{1,2}\))(?=\s)",
    )
    for pattern in patterns:
        for match in re.finditer(pattern, text):
            start = match.start() + len(match[0]) - len(match[0].lstrip())
            positions[start] = _span(text, start, match.end())
    return [positions[start] for start in sorted(positions)]


def _section_spans(text: str) -> list[dict[str, Any]]:
    sections = []
    for match in SECTION.finditer(text):
        before = text[:match.start()]
        if not before.strip():
            continue  # A leading heading is useful context, not a suspicious boundary.
        if not re.search(r"(?:[.!?;:]\s+|\n\s*)$", before):
            continue
        if ABBREVIATIONS.search(before.rstrip().split(" ")[-1]):
            continue
        after = text[match.end():].lstrip()
        if not re.match(r"[A-ZÄÖÜ][a-zäöüß]", after):
            continue
        if re.match(r"(?:Satz|Absatz|Nummer|Buchstabe|Euro|EUR|Hektar|Tiere)\b", after):
            continue
        sections.append(_span(text, match.start(), match.end()))
    return sections


def _topic_spans(requirement: dict[str, Any]) -> list[dict[str, Any]]:
    """Use only existing normalised topics with valid, disjoint text spans."""
    text = requirement["text"]
    available = []
    for fact in requirement.get("structured", {}).get("facts", []):
        topic = fact.get("subject", {}).get("normalized", {}).get("topic")
        span = fact.get("evidence", {}).get("source_span", {})
        start, end = span.get("start"), span.get("end")
        if not topic or not isinstance(start, int) or not isinstance(end, int):
            continue
        if 0 <= start < end <= len(text):
            available.append({**_span(text, start, end), "topic": topic, "fact_id": fact["id"]})
    selected = []
    for span in sorted(available, key=lambda item: (item["end"], item["start"], item["fact_id"])):
        if any(item["topic"] == span["topic"] for item in selected):
            continue
        if selected and span["start"] < selected[-1]["end"]:
            continue
        selected.append(span)
    return selected


def analyse_text(requirement: dict[str, Any], profile: dict[str, Any]) -> dict[str, Any]:
    """Return measurements and independent signal families, without a verdict.

    ``direct`` identifies a concrete boundary to inspect, not confirmed damage.
    ``supporting`` needs another independent family for candidate selection.
    Multiple metrics or markers within a family are not independent evidence.
    """
    text = requirement["text"]
    context = is_source_context(requirement)
    lengths = _lengths(text)
    lists = _list_spans(text)
    sections = _section_spans(text)
    topics = _topic_spans(requirement)
    metrics = {
        **lengths,
        "line_breaks": len(re.findall(r"\r\n|\r|\n", text)),
        "list_items": len(lists),
        "internal_sections": len(sections),
        "fact_topics": len(topics),
    }
    signals: list[dict[str, Any]] = []

    def add(kind: str, family: str, description: str, evidence: dict[str, Any], strength: str = "supporting") -> None:
        signals.append({"kind": kind, "family": family, "description": description,
                        "evidence": evidence, "strength": strength})

    population = profile["populations"]["source_context" if context else "requirement"]
    exceeded = {
        metric: {"value": value, "p95": population[metric]["p95"], "p99": population[metric]["p99"]}
        for metric, value in lengths.items()
        if population[metric]["p95"] is not None and value > population[metric]["p95"]
    }
    if exceeded and not context:
        add("length_outlier", "length", "Text liegt im langen Rand der aktiven Auflagenpopulation; Länge belegt keinen Fehler.",
            {"exceeded": exceeded, "population_count": population["count"]})
    if len(lists) >= 2 and not context:
        add("multiple_list_items", "structure", "Mehrere Listenmarker können Alternativen, Beispiele oder selbstständige Bedingungen markieren.",
            {"count": len(lists), "spans": lists})
    if len(sections) >= 2 and not context:
        add("internal_sections", "structure", "Mehrere abschnittsartige Nummern nach Textgrenzen; keine fachliche Trennung abgeleitet.",
            {"count": len(sections), "spans": sections})
    trailing = []
    for section in sections:
        tail = text[section["end"]:].strip()
        if 0 < len(WORD.findall(tail)) <= MAX_HEADING_WORDS and not FINITE_VERB.search(tail):
            # "6.3 Form der Zuwendung: Zuschuss" is a populated label, not a
            # bare following heading. A colon at the very end remains open.
            if not re.search(r"[.!?;]|:\s*\S", tail):
                trailing.append(_span(text, section["start"], len(text)))
    empty_section = re.search(r"(?<=[.!?])\s+([A-Z]\s+\[nicht besetzt\])\s*$", text)
    if empty_section:
        trailing.append(_span(text, empty_section.start(1), empty_section.end(1)))
    if trailing:
        add("trailing_heading", "structure", "Am Textende steht ein kurzer nummerierter Nominaltitel nach einer Textgrenze; mögliche Folgeüberschrift.",
            {"spans": trailing, "max_heading_words": MAX_HEADING_WORDS}, "direct")
    incomplete = REFERENCE_END.search(text)
    if incomplete:
        add("incomplete_reference", "ending", "Text endet mit einer Verweisbezeichnung ohne Ziel; Originalfortsetzung prüfen.",
            {"spans": [_span(text, incomplete.start(), incomplete.end())]}, "direct")
    dangling = DANGLING_END.search(text)
    if dangling and not incomplete:
        add("dangling_ending", "ending", "Text endet mit einem Bindewort, Artikel oder einer Präposition; auch absichtlich getrennte Listen sind möglich.",
            {"spans": [_span(text, dangling.start(), dangling.end())]}, "direct")
    unclosed = []
    for opening, closing in (("(", ")"), ("[", "]")):
        stack = []
        for position, character in enumerate(text):
            if character == opening:
                stack.append(position)
            elif character == closing and stack:
                stack.pop()
        unclosed.extend(_span(text, position, position + 1) for position in stack)
    if unclosed:
        add("unclosed_delimiter", "ending", "Eine öffnende Klammer bleibt ohne Abschluss; mögliche Textgrenze oder reine Interpunktionsabweichung.",
            {"spans": sorted(unclosed, key=lambda item: item["start"])}, "direct")
    if len(topics) >= MIN_DISTINCT_TOPICS and not context:
        add("multiple_fact_topics", "subjects", "Mindestens drei bereits normalisierte Fachthemen haben getrennte Belegspannen; Voraussetzungen und Nachweise können trotzdem zusammengehören.",
            {"count": len(topics), "spans": topics, "minimum": MIN_DISTINCT_TOPICS})
    return {"metrics": metrics, "signals": signals, "source_context": context,
            "lifecycle_status": requirement.get("lifecycle", {}).get("status", "active")}
