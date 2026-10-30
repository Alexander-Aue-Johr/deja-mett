"""Read source evidence for requirement review without changing its anchors.

Stored text runs and locally verified PDF extraction are separate evidence layers.
Neither establishes the legal reading order of columns, tables or page breaks.
"""
from __future__ import annotations

from contextlib import redirect_stdout
import sys

import hashlib
import importlib
import math
import re
import unicodedata
from collections import OrderedDict
from pathlib import Path

try:
    from .anchor_semantic_facts import collect_runs, source_refs_in
    from .pdf_files import pdf_metadata, source_path
except ImportError:
    if __package__:
        raise
    from anchor_semantic_facts import collect_runs, source_refs_in
    from pdf_files import pdf_metadata, source_path


ABBREVIATION_END = re.compile(
    r"(?:\b(?:Nr|Nrn|Abs|Ziff|Zf|gem|bzw|ca|ggf)|\bz\s*\.\s*B|\bu\s*\.\s*a|\bv\s*\.\s*H)\.$",
    re.IGNORECASE,
)
ORDER_WARNING = (
    "PDF-Extraktionsreihenfolge; Nachbarzeilen sind kein Nachweis des fachlichen "
    "Anschlusses. Spalten, Tabellen, Kopf-/Fußzeilen und Seitenwechsel prüfen."
)


def _normalised_with_positions(text):
    """Ignore layout whitespace, preserving punctuation and original offsets.

    A visible hyphen is removed only at an actual line break between letters.
    Thus section numbers such as 1.1 never become the number 11. Stored PDF
    transcriptions that flatten a hyphenated line into '- ' may remain unmatched.
    """
    breaks = {
        match.start() + 1
        for match in re.finditer(r"[A-Za-zÄÖÜäöüß]-[ \t]*\r?\n[ \t]*[a-zäöüß]", text)
    }
    result, positions = [], []
    for index, character in enumerate(text):
        if index in breaks or character == "\u00ad":
            continue
        for normal in unicodedata.normalize("NFKC", character):
            if not normal.isspace():
                result.append(normal)
                positions.append(index)
    return "".join(result), positions


def _complete_ending(text):
    text = text.rstrip().rstrip('"“”»›) ]')
    return bool(text and text[-1] in ".!?" and not ABBREVIATION_END.search(text))


def source_boundary_signals(requirement, annotations_by_id):
    """Find a stored segment ending before words in the very same source run.

    Only a unique, contiguous full-segment match is used. No fuzzy alignment,
    adjacent-line assumption or inferred PDF coordinate can create a signal.
    Single-word labels/cell values are excluded; they are not sentence fragments.
    """
    text = requirement.get("text", "")
    segments = requirement.get("source_segments") or [{
        "start": 0, "end": len(text), "source_refs": requirement.get("source_refs", []),
    }]
    signals = []
    for index, segment in enumerate(segments):
        start, end = segment.get("start"), segment.get("end")
        if not isinstance(start, int) or not isinstance(end, int) or not 0 <= start < end <= len(text):
            continue
        stored = text[start:end]
        if _complete_ending(stored) or len(re.findall(r"[^\W\d_]+", stored)) < 2:
            continue
        runs = collect_runs({"source_refs": segment.get("source_refs", [])}, annotations_by_id)
        joined = "\n".join(run["text"] for run in runs)
        target, _ = _normalised_with_positions(stored)
        original, positions = _normalised_with_positions(joined)
        offset = original.find(target) if target else -1
        if offset < 0 or original.find(target, offset + 1) >= 0:
            continue
        source_end = positions[offset + len(target) - 1] + 1
        run_start = 0
        for run in runs:
            run_end = run_start + len(run["text"])
            if run_start < source_end <= run_end:
                remainder = joined[source_end:run_end]
                # Trailing punctuation or a new sentence is not a cut sentence.
                if re.match(r"\s*[.!?]", remainder) or not re.search(r"\w", remainder):
                    break
                # A source-segment boundary can be purely technical. If its
                # complete same-line continuation is already stored immediately
                # afterwards, the requirement has not lost that continuation.
                remaining_text, _ = _normalised_with_positions(remainder)
                stored_continuation, _ = _normalised_with_positions(text[end:])
                if stored_continuation.startswith(remaining_text):
                    break
                signals.append({
                    "kind": "source_segment_continues", "family": "source_boundary",
                    "strength": "direct",
                    "description": "Ein gespeichertes Textsegment endet innerhalb eines zugeordneten Quelltextlaufs.",
                    "evidence": {
                        "source_segment_index": index,
                        "requirement_span": {"start": start, "end": end},
                        "source_ref": run["parent"], "document_id": run["doc"],
                        "physical_page": run["page"], "source_run": {
                            "text": run["text"], "box": run["box"],
                        },
                        "stored_segment_end": stored[-160:],
                        "remaining_same_line": remainder,
                        "match_method": "unique_full_segment_layout_normalisation",
                        "evidence_layer": "stored_text_runs_not_independent_pdf_verification",
                    },
                })
                break
            run_start = run_end + 1
    return signals


def _overlaps_marker(line, marker):
    """Require overlap over half the narrower rectangle on each axis.

    PDF font ascenders often overlap the next line. A mere nonempty intersection
    would therefore silently attach an adjacent line to the existing highlight.
    """
    for axis in (0, 1):
        width = min(line[axis + 2] - line[axis], marker[axis + 2] - marker[axis])
        overlap = min(line[axis + 2], marker[axis + 2]) - max(line[axis], marker[axis])
        if width <= 0 or overlap < width / 2:
            return False
    return True


class SourceContextReader:
    """Bounded, per-run cache of verified document metadata and PDF page lines.

    Use :meth:`context` for several candidates to hash each document only once.
    There are no persistent caches, generated files, network calls or open PDF
    handles between calls. The 32-page LRU bound limits memory, not confidence.
    """

    def __init__(self, root, annotations_by_id, documents_by_id, *, pdf=False, context_lines=2):
        if not 0 <= context_lines <= 10:
            raise ValueError("context_lines must be between 0 and 10")
        self.root = Path(root)
        self.annotations = annotations_by_id
        self.documents = documents_by_id
        self.pdf = pdf
        self.context_lines = context_lines
        self._verified = {}
        self._pages = OrderedDict()

    def _document(self, document_id):
        if document_id in self._verified:
            return self._verified[document_id]
        document = self.documents[document_id]
        keys = (
            "id", "title", "short_title", "region", "region_ids", "period_id", "page_count",
            "source_version_date", "versions", "legal_metadata", "provenance", "audit",
            "notes", "representation", "pdf_files",
        )
        result = {key: document[key] for key in keys if key in document}
        availability = {"status": "unverified"}
        result["availability"] = availability
        try:
            path = source_path(self.root, document)
            metadata = pdf_metadata(document)
            availability.update({
                "path": str(path.relative_to(self.root.resolve())).replace("\\", "/"),
                "representation_kind": metadata.get("kind"),
                "expected_sha256": metadata.get("sha256"),
            })
            if not path.is_file():
                availability["status"] = "missing_local_pdf"
            else:
                actual = hashlib.sha256(path.read_bytes()).hexdigest()
                availability.update({"actual_sha256": actual, "bytes": path.stat().st_size})
                if not metadata.get("sha256"):
                    availability["status"] = "missing_declared_checksum"
                elif actual != metadata["sha256"] or (
                    metadata.get("bytes") is not None and path.stat().st_size != metadata["bytes"]
                ):
                    availability["status"] = "source_integrity_mismatch"
                else:
                    availability["status"] = "verified_local_source"
        except (ValueError, KeyError) as error:
            availability.update({"status": "invalid_source_metadata", "reason": str(error)})
        except OSError as error:
            availability.update({"status": "unreadable_local_pdf", "reason": error.strerror})
        self._verified[document_id] = result
        return result

    def _page(self, document_id, number):
        key = (document_id, number)
        if key in self._pages:
            self._pages.move_to_end(key)
            return self._pages[key]
        result = self._read_page(document_id, number)
        self._pages[key] = result
        if len(self._pages) > 32:
            self._pages.popitem(last=False)
        return result

    def _read_page(self, document_id, number):
        availability = self._document(document_id)["availability"]
        if availability["status"] != "verified_local_source":
            return {"status": availability["status"]}
        try:
            # Optional-library diagnostics must not corrupt the JSON stream.
            with redirect_stdout(sys.stderr):
                try:
                    fitz = importlib.import_module("pymupdf")
                except ImportError:
                    fitz = importlib.import_module("fitz")
        except ImportError:
            return {"status": "dependency_missing", "dependency": "PyMuPDF (fitz)"}
        document = self.documents[document_id]
        if not isinstance(number, int) or number < 1:
            return {"status": "invalid_physical_page"}
        try:
            with fitz.open(source_path(self.root, document)) as pdf:
                if number > len(pdf):
                    return {"status": "invalid_physical_page", "actual_page_count": len(pdf)}
                page = pdf[number - 1]
                geometry = next((p for p in document.get("pages", []) if p.get("number") == number), None)
                if not geometry or not all(math.isclose(
                    float(geometry.get(name, 0)), actual, rel_tol=1e-6, abs_tol=0.01,
                ) for name, actual in (("width", page.rect.width), ("height", page.rect.height))):
                    return {"status": "page_geometry_unverified", "actual_size": [page.rect.width, page.rect.height]}
                if page.rotation:
                    return {"status": "rotated_page_not_evaluated", "rotation": page.rotation}
                lines = []
                for block_index, block in enumerate(page.get_text("dict", sort=False)["blocks"]):
                    for line in block.get("lines", []):
                        text = "".join(span["text"] for span in line["spans"]).strip()
                        if text:
                            lines.append({"physical_page": number, "line_index": len(lines),
                                          "block_index": block_index, "text": text,
                                          "box": list(line["bbox"]), "direction": list(line["dir"])})
                return {"status": "extracted" if lines else "no_extractable_text", "lines": lines,
                        "physical_page": number, "actual_page_count": len(pdf),
                        "width": page.rect.width, "height": page.rect.height}
        except (OSError, RuntimeError, ValueError) as error:
            return {"status": "pdf_read_error", "error_type": type(error).__name__}

    def _anchor_context(self, annotation):
        page = self._page(annotation["doc"], annotation.get("page"))
        if page["status"] != "extracted":
            return {key: value for key, value in page.items() if key != "lines"}
        boxes = annotation.get("boxes", [])
        if not boxes or any(not isinstance(box, list) or len(box) != 4 or not all(
            isinstance(value, (int, float)) and math.isfinite(value) for value in box
        ) or not (0 <= box[0] < box[2] <= page["width"] and 0 <= box[1] < box[3] <= page["height"])
                            for box in boxes):
            return {"status": "invalid_stored_boxes"}
        lines = page["lines"]
        selected = [i for i, line in enumerate(lines) if any(_overlaps_marker(line["box"], box) for box in boxes)]
        if not selected:
            return {"status": "stored_boxes_match_no_extracted_line", "reading_order": ORDER_WARNING}
        groups = []
        for index in selected:
            if not groups or groups[-1][-1] + 1 != index:
                groups.append([])
            groups[-1].append(index)
        windows = []
        for group in groups:
            first, last = group[0], group[-1]
            windows.append({
                "preceding_lines": lines[max(0, first - self.context_lines):first],
                "marked_lines": [lines[index] for index in group],
                "following_lines": lines[last + 1:last + 1 + self.context_lines],
            })
        result = {"status": "extracted", "windows": windows, "reading_order": ORDER_WARNING,
                  "matching": "majority_overlap_with_stored_boxes; extracted line boxes are not new anchors"}
        # Expose boundary material separately; never join across a physical page.
        edges = []
        for direction, number, needed in (
            ("preceding_page_end", annotation["page"] - 1, selected[0] < self.context_lines),
            ("following_page_start", annotation["page"] + 1, len(lines) - selected[-1] - 1 < self.context_lines),
        ):
            if needed and 1 <= number <= page["actual_page_count"]:
                neighbour = self._page(annotation["doc"], number)
                edge_lines = neighbour.get("lines", [])
                edges.append({"relation": direction, "physical_page": number, "status": neighbour["status"],
                              "lines": edge_lines[-self.context_lines:] if direction.startswith("preceding")
                              else edge_lines[:self.context_lines], "continuation": "not_established"})
        if edges:
            result["adjacent_page_edges"] = edges
        return result

    def context(self, requirement, *, source_refs=()):
        """Return complete stored anchors plus available, bounded PDF neighbours."""
        refs = sorted(source_refs_in(requirement) | set(source_refs))
        result = {"mode": "local_pdf_context" if self.pdf else "stored_anchors",
                  "documents": [], "anchors": [], "missing": [], "limitations": [ORDER_WARNING]}
        documents = set()
        for ref in refs:
            annotation = self.annotations.get(ref)
            if annotation is None:
                result["missing"].append({"source_ref": ref, "reason": "unknown_annotation"})
                continue
            item = {"source_ref": ref, "annotation": annotation}
            document_id = annotation.get("doc")
            if document_id not in self.documents:
                result["missing"].append({"source_ref": ref, "document_id": document_id, "reason": "unknown_document"})
            else:
                documents.add(document_id)
                if self.pdf:
                    item["pdf_context"] = self._anchor_context(annotation)
                    if item["pdf_context"]["status"] != "extracted":
                        result["missing"].append({"source_ref": ref, "reason": item["pdf_context"]["status"]})
            result["anchors"].append(item)
        for document_id in sorted(documents):
            document = self._document(document_id)
            result["documents"].append(document)
            availability = document["availability"]
            if availability["status"] != "verified_local_source":
                result["missing"].append({"document_id": document_id, "reason": availability["status"]})
            if availability.get("representation_kind") != "original":
                result["limitations"].append(
                    document_id + ": lokale Quelle ist eine technische Arbeitsfassung ("
                    + str(availability.get("representation_kind")) + "); kein unabhängiger Originalvergleich."
                )
        if not refs:
            result["missing"].append({"reason": "no_source_references"})
        return result


def source_context(root, requirement, annotations_by_id, documents_by_id, *, pdf=False,
                   context_lines=2, source_refs=()):
    """One-candidate convenience function; reuse SourceContextReader for a batch."""
    reader = SourceContextReader(root, annotations_by_id, documents_by_id,
                                 pdf=pdf, context_lines=context_lines)
    return reader.context(requirement, source_refs=source_refs)
