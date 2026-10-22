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
