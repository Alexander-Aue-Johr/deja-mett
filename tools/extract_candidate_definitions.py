"""Reproduce the separate retrieval transcription of the JRC primary tables.

The canonical taxonomy contains short excerpts. This command reads the already
registered original PDF and retains the complete table text, including page
continuations. It writes only the explicitly requested derived output file.
Regular candidate searches use explicitly prepared local JSON and do not
require PyMuPDF.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys


SOURCE_PATH = 'sources/pdf/doc-supp-csp-methodology.pdf'
SOURCE_SHA256 = 'b75dcda34c762e70beefbe0f5a3b0b4ebe11f59f12a6c6730601f26f39a38b35'
OUTPUT_PATH = 'var/classification-candidates/jrc-definitions.json'
TRANSCRIPTS_PATH = 'tools/taxonomy_sources/jrc_candidate_image_transcripts.json'
CODE = re.compile(r'\(\s*([A-Z0-9][A-Z0-9\s]{1,9})\s*\)')
HEADERS = {'section', 'farmingpracticestier1', 'farmingpracticestier2', 'farmingpracticestier3'}


def normalized(text):
    return ''.join(character.lower() for character in text if character.isalnum())


def overlap(first, second):
    """Overlap relative to the wider horizontal interval, not a class relation."""
    width = max(first[1] - first[0], second[1] - second[0])
    return max(0, min(first[1], second[1]) - max(first[0], second[0])) / width


def image_key(page_number, bbox):
    return (page_number, tuple(round(coordinate, 3) for coordinate in bbox))


def supplement_image_text(page, page_number, rectangle, value, transcripts):
    """Insert independently transcribed image lines at their printed positions.

    Some source lines are raster fragments and absent from both PyMuPDF's and
    Poppler's text layers. A bounding-box match identifies the exact fragment;
    no class, topic, expected answer or retrieval score is consulted.
    """
    fragments = []
    for image in page.get_image_info():
        x0, y0, x1, y1 = image['bbox']
        centre_x, centre_y = (x0 + x1) / 2, (y0 + y1) / 2
        if rectangle[0] <= centre_x < rectangle[2] and rectangle[1] <= centre_y < rectangle[3]:
            key = image_key(page_number, image['bbox'])
            if key not in transcripts:
                raise ValueError(f'Untranscribed image text inside a table cell: {key}')
            fragments.append((image['bbox'], transcripts[key]))
    words = page.get_text('words') if fragments else []
    lines = value.splitlines()
    inserted, references = 0, []
    for bbox, transcript in sorted(fragments, key=lambda item: item[0][1]):
        preceding_lines = {
            (word[5], word[6]) for word in words
            if rectangle[0] <= (word[0] + word[2]) / 2 < rectangle[2]
            and rectangle[1] <= (word[1] + word[3]) / 2 < (bbox[1] + bbox[3]) / 2
        }
        lines.insert(len(preceding_lines) + inserted, transcript['text'])
        inserted += 1
        references.append({
            'resource': TRANSCRIPTS_PATH, 'physical_page': page_number,
            'bbox': list(image_key(page_number, bbox)[1]),
            'verification': transcript['verification'],
        })
    return '\n'.join(lines), references


def column_streams(pdf, pages, transcripts):
    """Join adjoining-page table cells by their printed column geometry.

    PyMuPDF occasionally splits one printed cell into individual text lines.
    Those fragments have nearly identical horizontal bounds. Combining them
    before identifying headings avoids dropping label/definition fragments.
    """
    streams, previous = [], []
    for page_number in pages:
        page = pdf[page_number - 1]
        zones = []
        for table in page.find_tables():
            values = table.extract()
            for row_number, row in enumerate(table.rows):
                for column_number, rectangle in enumerate(row.cells):
                    value = values[row_number][column_number]
                    if not rectangle or not value or normalized(value) in HEADERS:
                        continue
                    original_hash = hashlib.sha256(value.encode('utf-8')).hexdigest()
                    value, image_refs = supplement_image_text(
                        page, page_number, rectangle, value, transcripts,
                    )
                    interval = (rectangle[0], rectangle[2])
                    zone = next((zone for zone in zones if overlap(zone['interval'], interval) > .8), None)
                    if zone is None:
                        zone = {'interval': interval, 'pieces': []}
                        zones.append(zone)
                    zone['pieces'].append({
                        'text': value, 'bbox': list(rectangle), 'physical_page': page_number,
                        'native_cell_text_sha256': original_hash, 'image_transcripts': image_refs,
                    })
        current = []
        for zone in zones:
            matches = [stream for stream in previous if overlap(stream['interval'], zone['interval']) > .8]
            if matches:
                stream = max(matches, key=lambda item: overlap(item['interval'], zone['interval']))
            else:
                stream = {'interval': zone['interval'], 'pieces': []}
                streams.append(stream)
            stream['pieces'].extend(sorted(zone['pieces'], key=lambda piece: piece['bbox'][1]))
            current.append(stream)
        previous = current
    return streams


def class_boundaries(text, pieces, nodes):
    """Recognise original title/code positions without a class-specific rule."""
    indices = [position for position, character in enumerate(text) if character.isalnum()]
    found, seen = [], set()
    for match in CODE.finditer(text):
        code = re.sub(r'\s', '', match[1])
        if code not in nodes:
            continue
        piece = next(piece for piece in pieces if piece['start'] <= match.start() < piece['end'])
        # P12, for example, prints its code twice in the same cell.
        if (code, piece['start']) in seen:
            continue
        seen.add((code, piece['start']))
        title = normalized(nodes[code]['original_label'])
        before = normalized(text[:match.start()])
        within_cell = normalized(text[piece['start']:match.start()])
        if before.endswith(title):
            start = indices[len(before) - len(title)]
            method = 'title_then_code'
        elif within_cell.startswith(title):
            start = piece['start']
            method = 'title_first_code_at_definition_end'
        elif len(within_cell) > 10 and title.startswith(within_cell):
            start = piece['start']
            method = 'title_suffix_after_code'
        else:
            raise ValueError(f'Unresolved heading for {code}, physical page {piece["physical_page"]}')
        found.append({'start': start, 'code': code, 'method': method})
    return found


def extract_definitions(streams, nodes):
    """Fail on missing/duplicate classes or unassigned text before a heading."""
    records = {}
    for stream in streams:
        text, pieces = '', []
        for piece in stream['pieces']:
            pieces.append({**piece, 'start': len(text), 'end': len(text) + len(piece['text'])})
            text += piece['text'] + '\n\n'
        boundaries = class_boundaries(text, pieces, nodes)
        if boundaries and text[:boundaries[0]['start']].strip():
            raise ValueError('Unassigned text before first class heading: ' + text[:120])
        for index, boundary in enumerate(boundaries):
            code, start = boundary['code'], boundary['start']
            end = boundaries[index + 1]['start'] if index + 1 < len(boundaries) else len(text)
            used = [piece for piece in pieces if piece['end'] > start and piece['start'] < end]
            if code in records:
                raise ValueError('Duplicate extracted class ' + code)
            records[code] = {
                'class_id': nodes[code]['id'], 'code': code,
                'definition': text[start:end].strip(),
                'status': 'primary_pdf_table_text', 'heading_method': boundary['method'],
                'physical_pages': sorted({piece['physical_page'] for piece in used}),
                'source_cells': [{
                    'physical_page': piece['physical_page'],
                    'bbox': [round(coordinate, 3) for coordinate in piece['bbox']],
                    'cell_text_sha256': hashlib.sha256(piece['text'].encode('utf-8')).hexdigest(),
                    'native_cell_text_sha256': piece.get('native_cell_text_sha256'),
                    'image_transcripts': piece.get('image_transcripts', []),
                } for piece in used],
            }
    missing = sorted(set(nodes) - set(records))
    if missing:
        raise ValueError('Missing primary definitions: ' + ', '.join(missing))
    return [records[code] for code in sorted(records)]


def build(root):
    """Read the pinned original and current class identities; never download."""
    try:
        import fitz
    except ImportError as error:
        raise ValueError('Regeneration requires PyMuPDF; install pymupdf==1.26.6 explicitly.') from error
    root = Path(root)
    content = (root / SOURCE_PATH).read_bytes()
    if hashlib.sha256(content).hexdigest() != SOURCE_SHA256:
        raise ValueError('Primary PDF differs from the pinned JRC133862 original; review the source first.')
    taxonomy_path = root / 'data/taxonomies.json'
    registry = json.loads(taxonomy_path.read_text(encoding='utf-8'))
    transcript_bytes = (root / TRANSCRIPTS_PATH).read_bytes()
    transcript_resource = json.loads(transcript_bytes.decode('utf-8'))
    if transcript_resource.get('source_sha256') != SOURCE_SHA256:
        raise ValueError('Image transcriptions refer to a different primary PDF')
    transcripts = {
        image_key(row['physical_page'], row['bbox']): row
        for row in transcript_resource['fragments']
    }
    if len(transcripts) != len(transcript_resource['fragments']):
        raise ValueError('Duplicate image transcription geometry')
    nodes = {node['code']: node for node in registry['schemes']['jrc']['nodes'] if node['kind'] == 'class'}
    # The table span is taken from all existing class locators, with the final
    # continuation page included. It is not restricted to evaluation cases.
    first = min(page for node in nodes.values() for page in node['pages'])
    last = max(page for node in nodes.values() for page in node['pages'])
    with fitz.open(stream=content, filetype='pdf') as pdf:
        records = extract_definitions(
            column_streams(pdf, range(first, min(len(pdf), last + 1) + 1), transcripts), nodes,
        )
    return {
        'schema_version': '1', 'purpose': 'Derived retrieval definitions; no canonical taxonomy changes.',
        'source': {
            'document_id': 'doc-supp-csp-methodology', 'path': SOURCE_PATH, 'sha256': SOURCE_SHA256,
            'bytes': len(content), 'title': 'A classification scheme based on farming practices',
            'report_id': 'JRC133862', 'year': 2024,
            'url': 'https://publications.jrc.ec.europa.eu/repository/bitstream/JRC133862/JRC133862_01.pdf',
            'license': 'CC BY 4.0', 'attribution': '© European Union, 2024. Angileri, V., Guerrero, I., Weiss, F.',
        },
        'extraction': {
            'generator': 'tools/extract_candidate_definitions.py', 'pymupdf': fitz.VersionBind,
            'generator_sha256': hashlib.sha256((root / 'tools/extract_candidate_definitions.py').read_bytes()).hexdigest(),
            'method': 'Table cells joined by column geometry across consecutive pages; original title and code boundaries.',
            'changes': 'PDF text extraction; cell/page boundaries separated by blank lines. Source spelling and class codes retained.',
            'image_transcripts': {'resource': TRANSCRIPTS_PATH,
                                  'sha256': hashlib.sha256(transcript_bytes).hexdigest(),
                                  'fragments': len(transcripts)},
            'scope': 'All existing JRC class identities; no added classes and no hand-written definitions.',
            'limitations': 'Detected cell sequences plus explicitly sourced image-line transcriptions. The whole text layer has not been manually checked against every page image; inspect original layout for ambiguous or missing source wording. No human taxonomic approval.',
        },
        'classes': records,
    }


def derived_output_path(root, output):
    """Allow the disposable var tree or an explicitly selected external path."""
    root, output = Path(root).resolve(), Path(output).resolve()
    if output.is_relative_to(root):
        relative = output.relative_to(root)
        if not relative.parts or relative.parts[0] != 'var':
            raise ValueError('Output inside the project must be under var/; canonical/source files are read-only.')
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, required=True, help='Explicit destination for derived JSON')
    args = parser.parse_args(argv)
    try:
        output = derived_output_path(args.root, args.output)
        result = build(args.root)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    except (OSError, ValueError) as error:
        parser.exit(2, 'JRC extraction failed: ' + str(error) + '\n')
    print(f'{len(result["classes"])} primary definitions written.', file=sys.stderr)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
