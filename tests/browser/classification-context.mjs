import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import {prepareCatalogue,filterMeasures,classificationEvidence} from '../../web/js/model.js';
import {selectClassificationLabels,defaultClassificationLabelPreferences,compareClassificationEvidence} from '../../web/js/classification-labels.js';

/** Real DOM, persistence, query and source-navigation checks. No source loader
 * is replaced. Missing PDF files remain an explicit rendering limitation.
 */
export async function checkClassificationContext({page,url,report,check,screenshot}){
  const raw=JSON.parse(await fs.readFile(new URL('../../web/data/catalog.json',import.meta.url),'utf8'));
  const data=prepareCatalogue(raw),live=data.measures.filter(m=>!['placeholder','external'].includes(m.status));
  const systems=['capri','jrc','jrc_csp','eurostat_animals'];
  const ids=rows=>rows.map(m=>m.id).sort();
  const query=state=>new URLSearchParams(Object.entries(state).flatMap(([k,v])=>Array.isArray(v)?v.map(x=>[k,x]):[[k,typeof v==='object'?JSON.stringify(v):v]])).toString();
  async function load(route='measures',state={}){
    await page.goto(url+'/#'+route+(Object.keys(state).length?'?'+query(state):''));
    await page.waitForSelector('[data-class-label-settings]',{timeout:45000});
    if(route==='measures')await page.waitForSelector('#catalogue-results .catalogue-toolbar');
    if(route==='combinations')await page.waitForSelector('#combo-body .catalogue-toolbar');
  }
  const count=()=>page.locator('.catalogue-toolbar p strong').first().innerText().then(s=>Number(s.match(/[\d.]+/)[0].replaceAll('.','')));
  const settings=()=>page.locator('[data-class-label-settings]');
  async function openSettings(){if(!await settings().evaluate(el=>el.open))await settings().locator('summary').click();}
  async function closeSettings(){if(await settings().evaluate(el=>el.open))await settings().locator('[data-class-label-close]').click();}
  async function reset(){await openSettings();await settings().locator('[data-class-label-preset="reset"]').click();await closeSettings();}
  async function hookSources(){
    await page.evaluate(async()=>{
      const {SourceWorkspace}=await import('./js/source-workspace.js');
      for(const name of ['open','openJson']){
        const original=SourceWorkspace.prototype[name];
        SourceWorkspace.prototype[name]=function(...args){window.__contextSource=this;return original.apply(this,args);};
      }
    });
  }
  async function sourceState(){return page.evaluate(()=>{
    const s=window.__contextSource,j=s?.json;let value=j?.root;
    if(value!==undefined)for(const key of j.descriptor.pointer.slice(1).split('/').filter(Boolean))value=value[key.replaceAll('~1','/').replaceAll('~0','~')];
    return {json:j&&{file:j.descriptor.file,pointer:j.descriptor.pointer,value},pdf:s?.pdf&&{document:s.pdf.documentId,page:s.pdf.pageNo,refs:s.pdf.selectedIds}};
  });}
  async function closeSource(){
    for(const selector of ['[data-json="close"]','[data-pdf="close"]']){
      const button=page.locator(selector).first();if(await button.isVisible())await button.click();
    }
  }
  async function csv(){
    const pending=page.waitForEvent('download');await page.locator('[data-action="export-csv"]').click();
    const file=await pending;return fs.readFile(await file.path(),'utf8');
  }
  await check('Default labels use supported characteristic statements; U06 has no poultry husbandry label',async()=>{
    await load();await reset();assert.equal(await count(),live.length);
    const u06=data.byId.get('by-2014-u06-2015');
    assert.ok(u06,'The actual U06 document edition is required');
    const labels=selectClassificationLabels(systems.flatMap(s=>classificationEvidence(u06,s)),defaultClassificationLabelPreferences());
    assert.ok(labels.length>0);assert.ok(labels.every(r=>r.context.default_visible));
    const visible=await page.locator('#catalogue-results [data-class-action="json"][data-measure="'+u06.id+'"]').evaluateAll(nodes=>nodes.map(n=>n.dataset.classId));
    assert.deepEqual(visible.sort(),labels.map(r=>r.class_id).sort());
    assert.ok(!visible.some(id=>id?.startsWith('eurostat:animals:A5')));
    await screenshot('01-measures-default');return {visibleMeasures:await count(),u06Labels:visible};
  });
  await check('Label systems are independent of result IDs, URL and CSV; preference survives reload',async()=>{
    const before={url:page.url(),count:await count(),csv:await csv()};
    await openSettings();
    for(const scheme of systems)await settings().locator('[data-class-label-setting="systems"][value="'+scheme+'"]').uncheck();
    assert.equal(await page.locator('#catalogue-results .classification-chip').count(),0);
    assert.equal(await count(),before.count);assert.equal(page.url(),before.url);await closeSettings();
    assert.equal(await csv(),before.csv);
    await page.reload();await page.waitForSelector('#catalogue-results .catalogue-toolbar');
    assert.equal(await page.locator('#catalogue-results .classification-chip').count(),0);assert.equal(await count(),before.count);
    await openSettings();assert.equal(await settings().locator('[data-class-label-setting="systems"]:checked').count(),0);
    await settings().locator('[data-class-label-preset="characteristic"]').click();await closeSettings();
    assert.ok(await page.locator('#catalogue-results .classification-chip').count()>0);
    return {unchangedMeasures:before.count,persistence:true,csvUnchanged:true};
  });
  await check('Shared input origins are explicit opt-in and remain marked; one class produces one label',async()=>{
    await openSettings();
    await settings().locator('[data-class-label-setting="origins"][value="shared_rule"]').check();
    await settings().locator('[data-class-label-setting="contexts"][value="input_origin"]').check();
    await screenshot('02-label-settings');await closeSettings();
    const classes=await page.locator('#catalogue-results [data-class-action="json"][data-measure="by-2014-u06-2015"]').evaluateAll(nodes=>nodes.map(n=>({scheme:n.dataset.classScheme,id:n.dataset.classId,text:n.closest('.classification-chip').innerText})));
    assert.equal(new Set(classes.map(c=>c.scheme+'\0'+c.id)).size,classes.length);
    assert.ok(classes.some(c=>c.scheme==='eurostat_animals'&&c.text.includes('Gemeinsam')&&c.text.includes('Betriebsmittel')));
    assert.equal(await count(),live.length);await reset();return {u06ExpandedClasses:classes};
  });
  await check('All assertion details remain available when the corresponding card labels are hidden',async()=>{
    await load('measure',{id:'by-2014-u06-2015'});
    await page.waitForSelector('.classification-assertion',{state:'attached'});
    for(const summary of await page.locator('.classification-code-evidence>summary .classification-evidence-count').all())await summary.click();
    const expected=systems.flatMap(s=>classificationEvidence(data.byId.get('by-2014-u06-2015'),s)).length;
    assert.equal(await page.locator('.classification-assertion').count(),expected);
    assert.ok((await page.locator('#classifications').innerText()).includes('Herkunft eines Betriebsmittels'));
    await page.locator('.classification-evidence-detail summary').first().click();
    assert.ok((await page.locator('#classifications').innerText()).includes('Nicht menschlich freigegeben'));
    await page.locator('#classifications').scrollIntoViewIfNeeded();
    await screenshot('03-u06-classification-details');return {assertionDetails:expected};
  });
  const facetState={classFacets:{capri:{contextOrigin:['measure'],contextRole:['management'],contextMeaning:['prohibition']}}};
  await check('Code-independent context facets bind origin, role and meaning to one assertion',async()=>{
    await load();
    const panel=page.locator('[data-class-facets="capri"] .classification-context-filters');await panel.locator('summary').click();
    for(const [facet,value]of [['contextOrigin','measure'],['contextRole','management'],['contextMeaning','prohibition']]){
      await page.locator('[data-class-scheme="capri"][data-class-facet="'+facet+'"][value="'+value+'"]').check();
    }
    const expected=filterMeasures(live,facetState);assert.ok(expected.length>0&&expected.length<live.length);assert.equal(await count(),expected.length);
    const saved=page.url();await page.reload();await page.waitForSelector('#catalogue-results .catalogue-toolbar');
    assert.equal(await count(),expected.length);assert.equal(page.url(),saved);
    const body=await csv();for(const mid of ids(expected))assert.ok(body.includes(mid));
    await openSettings();await settings().locator('[data-class-label-setting="systems"][value="capri"]').uncheck();await closeSettings();
    assert.equal(await count(),expected.length);assert.equal(page.url(),saved);await reset();
    return {matchingMeasures:expected.length,urlRestored:true};
  });
  const matrixState={region:'BY',period:'p2023',eurostat_animals:['eurostat:animals:A4100'],classFacets:{eurostat_animals:{contextOrigin:['measure']}}};
  await check('Combination matrix and CSV keep the context-filtered measure set independently of label preferences',async()=>{
    await load('combinations',matrixState);const expected=ids(filterMeasures(live,matrixState));assert.equal(await count(),expected.length);
    const matrixIds=selector=>page.locator(selector).evaluateAll(nodes=>nodes.map(n=>new URLSearchParams(n.getAttribute('href').split('?')[1]).get('id')).sort());
    assert.deepEqual(await matrixIds('.combo-table thead th a'),expected);assert.deepEqual(await matrixIds('.combo-table tbody th a'),expected);
    const before=await csv(),saved=page.url();await openSettings();await settings().locator('[data-class-label-setting="systems"][value="eurostat_animals"]').uncheck();await closeSettings();
    assert.equal(await csv(),before);assert.equal(page.url(),saved);assert.deepEqual(await matrixIds('.combo-table thead th a'),expected);await reset();
    return {rows:expected.length,columns:expected.length};
  });
  for(const scheme of systems){
    await check(scheme+': visible label uses the same exact assertion for JSON, taxonomy and PDF target',async()=>{
      const candidate=live.map(m=>({m,label:selectClassificationLabels(classificationEvidence(m,scheme),defaultClassificationLabelPreferences())[0]})).find(x=>x.label?.source_refs?.length);
      assert.ok(candidate);const {m,label}=candidate;
      await load('measure',{id:m.id});await hookSources();
      // Select the hero label, whose chosen source must match the current policy.
      const selector='.detail-hero [data-class-action="json"][data-class-scheme="'+scheme+'"][data-class-id="'+label.class_id+'"]';
      let button=page.locator(selector).first();
      if(!await button.count())button=page.locator('[data-measure-classifications] [data-class-action="json"][data-class-scheme="'+scheme+'"][data-class-id="'+label.class_id+'"]').first();
      if(!await button.count())button=page.locator('[data-class-action="json"][data-class-scheme="'+scheme+'"][data-class-id="'+label.class_id+'"]').first();
      const field=await button.getAttribute('data-class-field');assert.equal(field,label.fieldId);
      await button.click();await page.waitForFunction(()=>window.__contextSource?.json.root!==undefined);
      const found=(await sourceState()).json;assert.equal(found.file,'data/classification_assertions.json');assert.equal(found.value.id,label.id);assert.deepEqual(found.value.source_refs,label.source_refs);
      await closeSource();
      await page.evaluate(s=>localStorage.setItem('deja-mett.taxonomy-dimension.'+s,'2d'),scheme);
      await page.locator('[data-class-action="taxonomy"][data-class-field="'+field+'"]').first().click();await page.waitForSelector('.taxonomy-dialog[open]');
      assert.ok((await page.locator('.taxonomy-selection').innerText()).includes('Nicht menschlich freigegeben'));
      const selected=page.locator('.taxonomy-dialog[open] .taxonomy-evidence');
      assert.equal(await selected.count(),1,'The opened class must expose its selected source statement.');
      // Option values are indices into this class's ordered evidence, not IDs.
      // Resolve that public select contract back to the actual visible label.
      const choices=classificationEvidence(m,scheme).filter(row=>row.class_id===label.class_id).sort(compareClassificationEvidence);
      const selectedValue=await selected.inputValue();assert.match(selectedValue,/^(0|[1-9]\d*)$/,'A source option must actually be selected.');
      const selectedIndex=Number(selectedValue);
      assert.ok(Number.isInteger(selectedIndex)&&selectedIndex>=0&&selectedIndex<choices.length);
      assert.equal(choices[selectedIndex].fieldId,label.fieldId,'Taxonomy must select the exact field opened from the visible label.');
      assert.equal(choices[selectedIndex].id,label.id,'A different statement for the same class is not an equivalent source selection.');
      // Check the resulting user action as well: a correct option caption or
      // index alone must not hide an unrelated JSON source target.
      await page.evaluate(()=>{window.__contextSource=null;});
      await page.locator('.taxonomy-dialog[open] [data-tax-action="json"]').click();
      await page.waitForFunction(()=>window.__contextSource?.json.root!==undefined);
      const taxonomyJson=(await sourceState()).json;
      assert.equal(taxonomyJson.file,'data/classification_assertions.json');
      assert.equal(taxonomyJson.value.id,label.id);
      assert.deepEqual(taxonomyJson.value.source_refs,label.source_refs);
      await closeSource();
      await page.locator('[data-class-action="pdf"][data-class-field="'+field+'"]').first().click();
      await page.waitForSelector('#pdf-original');const pdf=(await sourceState()).pdf,first=data.annotationById.get(label.source_refs[0]);
      assert.equal(pdf.document,first.doc);assert.equal(pdf.page,first.page);assert.deepEqual(pdf.refs,label.source_refs);
      const target=await page.locator('#pdf-original').getAttribute('href');assert.ok(target.includes(data.byDoc.get(first.doc).url));assert.ok(target.endsWith('#page='+first.page));
      const coverage=raw.classification_coverage.documents.find(d=>d.document_id===first.doc);
      if(coverage?.source_status==='missing_original'){
        await page.waitForSelector('.pdf-pages .error-banner');
        report.limitations.push(scheme+': exact PDF target and source references checked, original '+first.doc+' missing; page rendering and highlight layout were not checked.');
      }else{
        await page.waitForFunction(p=>window.__contextSource?.pdf.renderedPages?.has(p),first.page,{timeout:45000});
        assert.ok(await page.locator('.pdf-box.selected').count()>0);
      }
      await closeSource();return {measure:m.id,assertion:label.id,document:first.doc,page:first.page,pdfTarget:target};
    });
  }
  await check('An overview row keeps its own table heading and exact original-PDF highlight',async()=>{
    const mid='by-2007-e22-2012-2016',header='a-context-doc03-43-meadow';
    const measure=data.byId.get(mid),annotation=data.annotationById.get(header);
    assert.ok(measure.title_source_refs.includes(header));
    assert.equal(annotation.doc,'doc-03');assert.equal(annotation.page,43);
    const labels=selectClassificationLabels(systems.flatMap(s=>classificationEvidence(measure,s)),defaultClassificationLabelPreferences());
    assert.ok(labels.some(r=>r.class_id==='capri:landuse_aggregate:GRAS'&&r.context.origin==='measure'));
    await load('measure',{id:mid});await hookSources();
    await page.locator('.detail-hero h1.fact-click').click();
    await page.waitForSelector('#pdf-original');
    const selected=(await sourceState()).pdf;assert.equal(selected.document,'doc-03');
    assert.ok(selected.refs.includes(header));
    await page.waitForFunction(()=>window.__contextSource?.pdf.renderedPages?.has(43),null,{timeout:45000});
    const markers=await page.locator('.pdf-box.selected').evaluateAll(nodes=>nodes.flatMap(n=>n.dataset.annotations.split(',')));
    assert.ok(markers.includes(header),'The real column heading is highlighted, not just recorded in JSON.');
    await screenshot('04-original-table-context');await closeSource();
    return {measure:mid,document:'doc-03',page:43,heading:header};
  });
  await check('Every mobile label option remains clickable with an open source dock; Escape restores trigger focus',async()=>{
    await page.setViewportSize({width:390,height:844});await load();await hookSources();
    // Open an actual source explicitly. A closed or empty dock must not make
    // this regression pass by leaving more vertical space to the dashboard.
    await page.locator('#catalogue-results [data-class-action="pdf"]:not([disabled])').first().click();
    await page.waitForFunction(()=>window.__contextSource?.pdf.renderedPages?.has(window.__contextSource.pdf.pageNo),null,{timeout:45000});
    const sourceDock=page.locator('body.source-open #source-host');
    assert.equal(await sourceDock.isVisible(),true,'The source dock is open before changing labels');
    const sourceBefore=(await sourceState()).pdf;
    const sourceLayout=await page.locator('.source-stages').getAttribute('data-layout');
    const trigger=settings().locator('summary');
    await trigger.focus();await page.keyboard.press('Enter');
    assert.equal(await settings().evaluate(el=>el.open),true);
    const popover=settings().locator('.classification-label-popover');
    const size=await popover.boundingBox(),dockSize=await sourceDock.boundingBox();
    assert.ok(size.x>=0&&size.x+size.width<=392);
    assert.ok(size.y+size.height<=dockSize.y,'The popover fits above the open mobile source dock');
    assert.ok(await settings().locator('[data-class-label-setting="systems"]').first().isVisible());
    const last=settings().locator('[data-class-label-setting="contexts"]').last();
    await last.scrollIntoViewIfNeeded();
    const hit=await last.evaluate(input=>{
      const rect=input.getBoundingClientRect(),top=document.elementFromPoint(rect.x+rect.width/2,rect.y+rect.height/2);
      return {receivesPointer:top===input,top:top?.tagName,withinViewport:rect.top>=0&&rect.bottom<=innerHeight};
    });
    assert.equal(hit.withinViewport,true);assert.equal(hit.receivesPointer,true,'The last context checkbox receives the pointer, not the source dock');
    const wasChecked=await last.isChecked();await last.click();
    assert.equal(await last.isChecked(),!wasChecked,'A normal pointer click changes the last context option');
    assert.ok(await popover.evaluate(el=>el.scrollTop>0),'The last option is reached through the popover scrollbar');
    assert.equal(await sourceDock.isVisible(),true,'Clicking a label option keeps the source dock open');
    assert.equal(await page.locator('.source-stages').getAttribute('data-layout'),sourceLayout);
    assert.deepEqual((await sourceState()).pdf,sourceBefore,'Changing labels preserves the open PDF and its selected sources');
    await screenshot('05-mobile-label-settings');
    await page.keyboard.press('Escape');assert.equal(await settings().evaluate(el=>el.open),false);
    assert.equal(await trigger.evaluate(el=>el===document.activeElement),true,'Escape returns focus to the label control');
    assert.equal(await sourceDock.isVisible(),true,'The first Escape closes only the open label popover');
    assert.deepEqual((await sourceState()).pdf,sourceBefore,'Closing label settings preserves the selected PDF evidence');
    await page.keyboard.press('Escape');
    assert.equal(await sourceDock.isVisible(),false,'A second Escape retains the existing source-dock close action');
    await page.setViewportSize({width:1440,height:1000});
    return {lastContext:await last.getAttribute('value'),sourceDocument:sourceBefore.document,sourcePage:sourceBefore.page,pointerReached:true,escapeFocus:true,secondEscapeClosesSource:true};
  });
  await check('Sources page discloses the actual current original-page review coverage for every document',async()=>{
    await load('sources');const text=await page.locator('body').innerText();
    assert.ok(text.includes('Aktuelle Klassifikationsprüfung'));
    assert.equal(await page.locator('.doc-card').count(),raw.documents.length);
    for(const [index,document]of raw.documents.entries()){
      const coverage=raw.classification_coverage.documents.find(d=>d.document_id===document.id);
      assert.ok(coverage,document.id);
      const card=await page.locator('.doc-card').nth(index).innerText();
      assert.ok(card.includes(coverage.pdf_reviewed_pages+' von '+coverage.expected_pages+' Originalseiten'),document.id);
      if(coverage.source_status==='available_original')assert.ok(card.includes('Original-PDF verfügbar'),document.id);
    }
  });
  await check('Tested classification flows have no uncaught JavaScript error',async()=>assert.deepEqual(report.pageErrors,[]));
}
