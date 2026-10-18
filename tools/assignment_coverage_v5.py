#!/usr/bin/env python3
"""Read-only geometric PDF assignment check; never equates highlighting with meaning.

Requires PyMuPDF only for this optional authoring/audit utility, not the app.
Outputs page counters and exact unmarked word/line candidates for human review.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(root=ROOT):
    import fitz
    root = Path(root)
    documents = json.loads((root/'data/documents.json').read_text(encoding='utf-8'))
    annotations = json.loads((root/'data/annotations.json').read_text(encoding='utf-8'))
    by_page = defaultdict(list)
    for a in annotations:
        if a.get('historical_only') or not a.get('owners'):
            continue
        by_page[(a['doc'],a['page'])].extend(a.get('boxes', []))
    pages, candidates = [], []
    for doc in documents:
        source = root/'web'/doc['url']
        assert hashlib.sha256(source.read_bytes()).hexdigest() == doc['sha256']
        pdf = fitz.open(source)
        assert len(pdf) == doc['page_count']
        for page_no, page in enumerate(pdf, 1):
            rows = defaultdict(list)
            for box in by_page[(doc['id'],page_no)]:
                for cell in range(int(box[1]//24), int(box[3]//24)+1):
                    rows[cell].append(box)
            words = [w for w in page.get_text('words', sort=True) if w[4].strip()]
            marked = []
            lines = defaultdict(list)
            for word in words:
                x, y = (word[0]+word[2])/2, (word[1]+word[3])/2
                found = any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for b in rows[int(y//24)])
                marked.append(found)
                lines[(word[5],word[6])].append((word,found))
            unmarked_lines = []
            for line in lines.values():
                missing = [w for w,found in line if not found]
                if not missing:
                    continue
                unmarked_lines.append({
                    'line_text':' '.join(w[4] for w,_ in line),
                    'unmarked_text':' '.join(w[4] for w in missing),
                    'box':[round(min(w[0] for w in missing),3),round(min(w[1] for w in missing),3),round(max(w[2] for w in missing),3),round(max(w[3] for w in missing),3)],
                    'entire_line_unmarked':len(missing)==len(line),
                })
            pages.append({'doc':doc['id'],'page':page_no,'text_words':len(words),
                          'word_centres_in_active_boxes':sum(marked),
                          'word_centres_outside_active_boxes':len(words)-sum(marked),
                          'lines_with_unmarked_words':len(unmarked_lines)})
            candidates.append({'doc':doc['id'],'page':page_no,'unmarked_lines':unmarked_lines})
        pdf.close()
    return {
        'method':'Centre of each nonempty PyMuPDF word rectangle inside at least one active annotation rectangle; includes headings, page numbers and legal boilerplate.',
        'meaning':'Geometric orientation only. A marked word is not proof of correct ownership, semantic extraction or complete substantive capture. Unmarked words require source-context review, not automatic assignment.',
        'pdf_hashes_verified':len(documents),'pages':pages,
        'totals':{key:sum(p[key] for p in pages) for key in ['text_words','word_centres_in_active_boxes','word_centres_outside_active_boxes','lines_with_unmarked_words']},
    }, candidates


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=ROOT)
    parser.add_argument('--summary',type=Path,required=True)
    parser.add_argument('--candidates',type=Path,required=True)
    args=parser.parse_args()
    summary,candidates=check(args.root)
    for path,value in [(args.summary,summary),(args.candidates,candidates)]:
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary['totals'],ensure_ascii=False))
