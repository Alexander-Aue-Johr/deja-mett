#!/usr/bin/env python3
"""Extract page geometry and word/line boxes for authoring new PDF annotations.
Optional authoring dependency: PyMuPDF. Runtime dashboard needs no packages.
"""
import argparse,json
from pathlib import Path

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf',type=Path)
    parser.add_argument('output',type=Path,help='New JSON file; an existing file is never overwritten')
    args=parser.parse_args()
    if args.output.exists():parser.error('Output exists. Choose a new output filename.')
    try:import fitz
    except ImportError:parser.error('Optional dependency missing. Install with: python -m pip install pymupdf')
    document=fitz.open(args.pdf);pages=[]
    for index,page in enumerate(document):
        lines=[]
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines',[]):
                text=''.join(span['text'] for span in line['spans']).strip()
                if text:lines.append({'text':text,'bbox':list(line['bbox'])})
        pages.append({'number':index+1,'width':page.rect.width,'height':page.rect.height,'rotation':page.rotation,'lines':lines,'words':[list(word) for word in page.get_text('words')]})
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(pages,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(len(pages),'pages written:',args.output)
    print('Text extraction does not establish measure boundaries or classification. Review the PDF and create source annotations deliberately.')
if __name__=='__main__':main()
