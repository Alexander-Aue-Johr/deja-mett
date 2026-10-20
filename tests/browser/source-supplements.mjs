import assert from 'node:assert/strict';
import fs from 'node:fs/promises';

export async function checkSourceSupplements({page,url,check,screenshot,report}){
 const data=JSON.parse(await fs.readFile(new URL('../../web/data/catalog.json',import.meta.url),'utf8'));
 const sources=data.source_supplements?.sources||[];
 const questions=data.classification_review?.open_contexts||[];
 async function hook(){await page.evaluate(async()=>{
  const {SourceWorkspace}=await import('./js/source-workspace.js');
  for(const method of ['open','openJson']){
   const original=SourceWorkspace.prototype[method];
   SourceWorkspace.prototype[method]=function(...args){window.__supplementWorkspace=this;return original.apply(this,args);};
  }
 });}
 async function closeSource(){
  const button=page.locator('[data-source-ui="close"]');
  if(await button.isVisible())await button.click();
 }
 async function value(){return page.evaluate(()=>{
  const json=window.__supplementWorkspace?.json;let result=json?.root;
  if(result!==undefined)for(const key of json.descriptor.pointer.split('/').slice(1))result=result[key.replaceAll('~1','/').replaceAll('~0','~')];
  return {file:json?.descriptor.file,value:result};
 });}
 await check('Navigation exposes every added source and only current open questions',async()=>{
  await page.goto(url+'/#measures?region=NW');await page.waitForSelector('.catalogue-toolbar');
  await hook();
  const resultURL=page.url(),resultCount=await page.locator('.catalogue-toolbar p strong').first().innerText();
  const preference=await page.evaluate(()=>localStorage.getItem('deja-mett.classification-labels'));
  await page.locator('.sidebar a[href="#source-supplements"]').click();
  await page.waitForSelector('.source-supplements');
  assert.equal(await page.locator('.supplement-source').count(),sources.length);
  assert.equal(await page.locator('.supplement-question').count(),questions.length);
  if(!questions.length)assert.ok((await page.locator('#main').innerText()).includes('Keine offenen Prüffelder'));
  for(const issue of questions){
   const text=await page.locator('#question-'+issue.id).innerText();
   assert.ok(text.includes(issue.secured));assert.ok(text.includes(issue.dependency));assert.ok(text.includes(issue.resolution));
  }
  await screenshot('01-source-supplements');
  await page.goBack();await page.waitForSelector('.catalogue-toolbar');
  assert.equal(page.url(),resultURL);
  assert.equal(await page.locator('.catalogue-toolbar p strong').first().innerText(),resultCount);
  assert.equal(await page.evaluate(()=>localStorage.getItem('deja-mett.classification-labels')),preference);
  await page.goForward();await page.waitForSelector('.source-supplements');
  return {sources:sources.length,questions:questions.length,searchStatePreserved:true};
 });
 if(sources.length)await check('Document, source inventory and PDF actions use the canonical source and physical page',async()=>{
  const source=sources[0],doc=data.documents.find(d=>d.id===source.document_id),card=page.locator('#source-'+doc.id);
  await card.locator('[data-json-field="'+doc.id+'"]').click();
  await page.waitForFunction(()=>window.__supplementWorkspace?.json.root!==undefined);
  let found=await value();assert.equal(found.file,'data/documents.json');assert.equal(found.value.sha256,doc.sha256);
  await closeSource();
  await card.locator('[data-json-field="source-supplement:'+doc.id+'"]').click();
  await page.waitForFunction(()=>window.__supplementWorkspace?.json.descriptor.file==='data/source_supplements.json'&&window.__supplementWorkspace.json.root!==undefined);
  found=await value();assert.deepEqual(found.value,source);await closeSource();
  const inventory=card.locator('.supplement-inventory-details');
  if(await inventory.count())await inventory.locator('summary').click();
  const button=card.locator('[data-open-doc]').last(),expected=Number(await button.getAttribute('data-doc-page'));
  await button.click();
  await page.waitForFunction(({doc,page})=>window.__supplementWorkspace?.pdf.documentId===doc&&window.__supplementWorkspace.pdf.renderedPages?.has(page),{doc:doc.id,page:expected},{timeout:45000});
  assert.equal(await page.locator('#pdf-original').getAttribute('href'),doc.url+'#page='+expected);
  await screenshot('02-supplement-original-pdf');await closeSource();
  return {document:doc.id,page:expected};
 });
 if(questions.length)await check('An open partial question opens its own evidence and saved decision',async()=>{
  const issue=questions[0],card=page.locator('#question-'+issue.id);
  await card.locator('[data-json-field]').click();
  await page.waitForFunction(()=>window.__supplementWorkspace?.json.descriptor.file==='data/classification_review.json'&&window.__supplementWorkspace.json.root!==undefined);
  assert.equal((await value()).value.id,issue.id);await closeSource();
  await card.locator('[data-sources]').click();
  const annotation=data.annotations.find(a=>a.id===issue.source_refs[0]);
  await page.waitForFunction(({doc,page})=>window.__supplementWorkspace?.pdf.documentId===doc&&window.__supplementWorkspace.pdf.renderedPages?.has(page),{doc:annotation.doc,page:annotation.page},{timeout:45000});
  assert.ok(await page.locator('.pdf-box.selected').count()>0);await closeSource();
 });
 await check('Narrow layout scrolls through both sections and supports keyboard source actions',async()=>{
  await page.setViewportSize({width:390,height:844});
  await page.locator('#supplement-questions-heading').scrollIntoViewIfNeeded();
  const size=await page.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth}));
  assert.ok(size.scroll<=size.width+1,'No horizontal page overflow');
  const button=page.locator('.source-supplements [data-open-doc]').first();
  if(await button.count()){
   await button.focus();await page.keyboard.press('Enter');await page.waitForSelector('#pdf-original');
   await page.keyboard.press('Escape');
   assert.equal(await page.locator('.source-workspace-host').isVisible(),false);
  }
  await page.locator('#supplement-questions-heading').scrollIntoViewIfNeeded();
  await screenshot('03-source-supplements-mobile');
 });
 await check('Source supplements cause no uncaught browser error',()=>assert.deepEqual(report.pageErrors,[]));
}
