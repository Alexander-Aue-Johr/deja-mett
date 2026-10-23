import test from 'node:test';
import assert from 'node:assert/strict';
import {pdfRepresentationLabel,pdfRepresentationNote,pdfResourceURL} from '../web/js/pdf-representation.js';
import {makePdfFixture} from './helpers/pdf-fixture.mjs';

test('derived PDFs are identified as working copies and use their byte hash for caching',()=>{
 const original={url:'pdf/source.pdf',sha256:'a'.repeat(64)};
 assert.equal(pdfRepresentationLabel(original),'Original-PDF');
 assert.equal(pdfRepresentationNote(original),'');
 assert.equal(pdfResourceURL(original,'https://example.org/deja-mett/').href,'https://example.org/deja-mett/pdf/source.pdf');
 const derived={...original,sha256:'b'.repeat(64),representation:{kind:'text_reconstruction'}};
 assert.equal(pdfRepresentationLabel(derived),'PDF-Arbeitsfassung');
 assert.match(pdfRepresentationNote(derived),/nichtamtliche/);
 assert.equal(pdfResourceURL(derived,'https://example.org/deja-mett/').searchParams.get('v'),derived.sha256);
});

test('switching between a working copy and an original updates viewer labels and links',async()=>{
 const f=makePdfFixture(),doc=f.data.byDoc.get('a');
 doc.sha256='b'.repeat(64);doc.representation={kind:'text_reconstruction'};
 await f.viewer.open({measureId:'m1',refs:['prefix'],label:'Source'});await f.flush();
 assert.equal(f.host.querySelector('#pdf-original').textContent,'PDF-Arbeitsfassung');
 assert.equal(f.host.querySelector('.pdf-representation-note').hidden,false);
 assert.match(f.host.querySelector('#pdf-original').href,/v=bbbb/);
 await f.viewer.loadDocument('b',1);await f.flush();
 assert.equal(f.host.querySelector('#pdf-original').textContent,'Original-PDF');
 assert.equal(f.host.querySelector('.pdf-representation-note').hidden,true);
 assert.equal(f.host.querySelector('#pdf-original').href,'b.pdf#page=1');
});

test('compressed fallback and preferred original describe the selected PDF, not the other variant',()=>{
 const doc={url:'pdf/source.pdf',sha256:'a'.repeat(64),pdf_variant:'source',pdf_files:{source:{kind:'compressed'},viewer:{kind:'original'}}};
 assert.equal(pdfRepresentationLabel(doc),'PDF-Arbeitsfassung');
 assert.match(pdfRepresentationNote(doc),/Bilddetails/);
 assert.equal(pdfResourceURL(doc,'https://example.org/').searchParams.get('v'),doc.sha256);
 doc.pdf_variant='viewer';doc.sha256='b'.repeat(64);
 assert.equal(pdfRepresentationLabel(doc),'Original-PDF');
 assert.equal(pdfRepresentationNote(doc),'');
 assert.equal(pdfResourceURL(doc,'https://example.org/').searchParams.get('v'),doc.sha256);
});

test('viewer links keep selected variant checksums and show compressed notices without reconstruction metadata',async()=>{
 const f=makePdfFixture(),original=f.data.byDoc.get('a'),small=f.data.byDoc.get('b');
 original.sha256='a'.repeat(64);original.pdf_variant='viewer';
 original.pdf_files={source:{kind:'compressed'},viewer:{kind:'original'}};
 small.sha256='b'.repeat(64);small.pdf_variant='source';small.pdf_files={source:{kind:'compressed'}};
 await f.viewer.open({measureId:'m1',refs:['prefix'],label:'Source'});await f.flush();
 assert.equal(f.host.querySelector('#pdf-original').textContent,'Original-PDF');
 assert.match(f.host.querySelector('#pdf-original').href,/v=aaaa/);
 await f.viewer.loadDocument('b',1);await f.flush();
 assert.equal(f.host.querySelector('.pdf-representation-note').hidden,false);
 assert.match(f.host.querySelector('.pdf-representation-note').textContent,/Bilddetails/);
 f.viewer.updatePageControl();
 assert.match(f.host.querySelector('#pdf-original').href,/v=bbbb/);
});
