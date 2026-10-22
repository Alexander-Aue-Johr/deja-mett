import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import {prepareCatalogue, classificationEvidence} from '../../web/js/model.js';
import {selectClassificationLabels, defaultClassificationLabelPreferences} from '../../web/js/classification-labels.js';

/** Source-specific browser regressions. Original loaders and real SQLite stay in use. */
export async function checkNiNau2010({page, url, report, check, screenshot}) {
  const raw = JSON.parse(await fs.readFile(new URL('../../web/data/catalog.json', import.meta.url), 'utf8'));
  const data = prepareCatalogue(raw);
  const measures = data.measures.filter(m => /^ni-2007-nau-.*-2010$/.test(m.id));
  const expectedIds = measures.map(m => m.id).sort();
  const schemes = ['capri', 'jrc', 'jrc_csp', 'eurostat_animals'];
  const sourceDoc = 'doc-ni-nau-bau-2010-fassung-2010';
  const closeSource = async () => {
    const button = page.locator('[data-source-ui="close"]');
    if (await button.isVisible()) await button.click();
  };
  const hook = () => page.evaluate(async () => {
    if (window.__niNauHook) return;
    const {SourceWorkspace} = await import('./js/source-workspace.js');
    for (const name of ['open', 'openJson']) {
      const original = SourceWorkspace.prototype[name];
      SourceWorkspace.prototype[name] = function (...args) {
        window.__niNauSource = this;
        return original.apply(this, args);
      };
    }
    window.__niNauHook = true;
  });
  const jsonValue = () => page.evaluate(() => {
    const json = window.__niNauSource.json;
    let value = json.root;
    for (const key of json.descriptor.pointer.split('/').slice(1)) {
      value = value[key.replaceAll('~1', '/').replaceAll('~0', '~')];
    }
    return {file: json.descriptor.file, value};
  });
  const waitJson = (file, id) => page.waitForFunction(({file, id}) => {
    const json = window.__niNauSource?.json;
    if (json?.descriptor?.file !== file || json.root === undefined) return false;
    let value = json.root;
    for (const key of json.descriptor.pointer.split('/').slice(1)) {
      value = value?.[key.replaceAll('~1', '/').replaceAll('~0', '~')];
    }
    return value?.id === id;
  }, {file, id});
  const waitPdf = async annotation => {
    await page.waitForFunction(({doc, number}) => window.__niNauSource?.pdf.documentId === doc &&
      window.__niNauSource.pdf.renderedPages?.has(number), {doc: annotation.doc, number: annotation.page}, {timeout: 60000});
    await page.locator('.pdf-page.rendered .pdf-box.selected').first().waitFor({state: 'visible', timeout: 60000});
    assert.equal(await page.locator('#pdf-original').getAttribute('href'), data.byDoc.get(annotation.doc).url + '#page=' + annotation.page);
  };
  const detail = async measure => {
    await closeSource();
    await page.goto(url + '/#measure?id=' + measure.id);
    await page.locator('.detail-hero h1').waitFor({timeout: 90000});
    await hook();
    assert.equal(await page.locator('.detail-hero h1').innerText(), measure.title);
  };

  await check('NI and Bremen expose one shared historical edition and preserve the later NI edition', async () => {
    assert.equal(measures.length, 14);
    await page.goto(url + '/#regions');
    await page.locator('.state-card').first().waitFor({timeout: 90000});
    for (const region of ['NI', 'HB']) {
      const count = raw.measures.filter(m => !['placeholder', 'external'].includes(m.status) && (m.region_ids || [m.region]).includes(region)).length;
      assert.equal(await page.locator(`.state-card[href="#measures?region=${region}"] .state-count`).innerText(), String(count));
    }
    assert.equal(raw.measures.filter(m => m.region === 'NI' && m.period_id === 'p2023').length, 24);
    await screenshot('01-ni-hb-overview');
  });

  for (const region of ['NI', 'HB']) {
    await check(`${region}: the historical land filter reaches all fourteen exact measure IDs`, async () => {
      await page.goto(url + '/#measures?region=' + region + '&period=p2007');
      await page.locator('.catalogue-toolbar').waitFor();
      assert.equal(await page.locator('[data-filter="region"]').inputValue(), region);
      assert.equal(await page.locator('[data-filter="period"]').inputValue(), 'p2007');
      assert.equal(await page.locator('.catalogue-toolbar p strong').innerText(), '14 Maßnahmenfassungen');
      const ids = [];
      while (true) {
        const links = await page.locator('#catalogue-results .measure-title').evaluateAll(nodes => nodes.map(n => n.getAttribute('href')));
        ids.push(...links.map(link => new URLSearchParams(link.split('?')[1]).get('id')));
        const next = page.locator('.pages button').last();
        if (!await next.count() || await next.isDisabled()) break;
        await next.click();
      }
      assert.deepEqual(ids.sort(), expectedIds);
      assert.equal(new Set(ids).size, 14);
      await screenshot('02-filter-' + region.toLowerCase());
    });
  }

  for (const measure of measures) {
    await check(`${measure.code}: dated detail, original physical PDF highlight, canonical fact JSON and default labels`, async () => {
      await detail(measure);
      const edition = await page.locator('.detail-meta').innerText();
      assert.ok(edition.replaceAll(' ', '').includes('02.12.2010'));
      const regions = await page.locator('.detail-hero .tag.state').innerText();
      assert.ok(regions.includes('Niedersachsen') && regions.includes('Bremen'));
      assert.equal(await page.locator('.payment-card').count(), measure.payments.length);
      const defaults = selectClassificationLabels(schemes.flatMap(s => classificationEvidence(measure, s)), defaultClassificationLabelPreferences());
      assert.ok(defaults.every(row => row.context.default_visible && ['measure', 'direct_parent'].includes(row.context.origin)));
      const labels = await page.locator('.detail-hero [data-class-action="json"]').evaluateAll(nodes => nodes.map(n => n.dataset.classScheme + ':' + n.dataset.classId).sort());
      assert.deepEqual(labels, defaults.map(row => row.scheme + ':' + row.class_id).sort());
      assert.ok(!defaults.some(row => ['calculation', 'input_origin'].includes(row.context.role)));
      const titleSource = page.locator('.hero-source-actions [data-sources]').first();
      const ref = (await titleSource.getAttribute('data-sources')).split(',')[0];
      assert.equal(ref, measure.title_source_refs[0]);
      const annotation = data.annotationById.get(ref);
      assert.equal(annotation.doc, sourceDoc);
      await titleSource.click();
      await waitPdf(annotation);
      if (['A3', 'B3', 'C', 'W2'].includes(measure.code)) await screenshot('03-' + measure.code.toLowerCase() + '-pdf');
      await closeSource();
      const chip = page.locator('.constraints [data-fact-json-field]').first();
      assert.ok(await chip.count());
      const factId = await chip.getAttribute('data-fact-json-field');
      const fact = raw.requirements.flatMap(r => r.structured?.facts || []).find(f => f.id === factId);
      await chip.click();
      await waitJson('data/requirements.json', factId);
      const found = await jsonValue();
      assert.deepEqual(found.value, fact);
      await closeSource();
      return {measure: measure.id, page: annotation.page, fact: factId, defaultLabels: labels};
    });
  }

  for (const scheme of schemes) {
    await check(`${scheme}: classification detail retains its exact assertion through JSON, taxonomy and PDF actions`, async () => {
      const candidates = measures.flatMap(m => classificationEvidence(m, scheme).map(row => ({measure: m, row})));
      const candidate = candidates.find(x => x.row.class_id && x.row.source_refs.length && x.row.context.default_visible)
        || candidates.find(x => x.row.class_id && x.row.source_refs.length);
      assert.ok(candidate, 'The source-specific positive or explicitly limited class has evidence.');
      const {measure, row} = candidate;
      await detail(measure);
      const article = page.locator(`.classification-assertion[data-detail-anchor="${row.fieldId}"]`);
      assert.equal(await article.count(), 1);
      await article.evaluate(el => { for (let parent = el.parentElement; parent; parent = parent.parentElement) if (parent.tagName === 'DETAILS') parent.open = true; });
      await article.locator('.classification-evidence-detail summary').click();
      assert.ok((await article.innerText()).includes('Nicht menschlich freigegeben'));
      await article.locator('[data-class-action="json"]').click();
      await waitJson('data/classification_assertions.json', row.id);
      assert.deepEqual((await jsonValue()).value.source_refs, row.source_refs);
      await closeSource();
      await page.evaluate(s => localStorage.setItem('deja-mett.taxonomy-dimension.' + s, '2d'), scheme);
      await article.locator('[data-class-action="taxonomy"]').click();
      await page.locator('.taxonomy-dialog[open]').waitFor();
      assert.ok((await page.locator('.taxonomy-selection').innerText()).includes('Nicht menschlich freigegeben'));
      await page.locator('.taxonomy-dialog[open] [data-tax-action="json"]').click();
      await waitJson('data/classification_assertions.json', row.id);
      assert.equal((await jsonValue()).value.id, row.id);
      await closeSource();
      const dialog = page.locator('.taxonomy-dialog[open]');
      if (await dialog.count()) await page.keyboard.press('Escape');
      await article.locator('[data-class-action="pdf"]').last().click();
      await waitPdf(data.annotationById.get(row.source_refs[0]));
      const selected = await page.evaluate(() => window.__niNauSource.pdf.selectedIds);
      assert.deepEqual(selected, row.source_refs);
      await closeSource();
      return {measure: measure.id, assertion: row.id, class: row.class_id, role: row.context.role, origin: row.context.origin};
    });
  }

  await check('Linked animal conversion labels require opt-in and never alter the Bremen result set', async () => {
    await page.goto(url + '/#measures?region=HB&period=p2007');
    await page.locator('.catalogue-toolbar').waitFor();
    const initialCount = await page.locator('.catalogue-toolbar p strong').innerText();
    const settings = page.locator('[data-class-label-settings]');
    await settings.locator('summary').click();
    await settings.locator('[data-class-label-setting="origins"][value="linked_source"]').check();
    await settings.locator('[data-class-label-setting="contexts"][value="calculation"]').check();
    await settings.locator('[data-class-label-close]').click();
    assert.equal(await page.locator('.catalogue-toolbar p strong').innerText(), initialCount);
    assert.ok(await page.locator('#catalogue-results [data-class-action="json"][data-class-scheme="eurostat_animals"]').count() > 0);
    await screenshot('04-explicit-conversion-labels');
    await settings.locator('summary').click();
    await settings.locator('[data-class-label-preset="reset"]').click();
    await settings.locator('[data-class-label-close]').click();
    assert.equal(await page.locator('.catalogue-toolbar p strong').innerText(), initialCount);
  });

  await check('The real browser SQLite projection preserves shared regions, phases and the control-cost cap', async () => {
    await page.goto(url + '/#query');
    const ready = () => page.waitForFunction(() => document.querySelector('[data-ql-action="run"]') && !document.querySelector('[data-ql-action="run"]').disabled, null, {timeout: 90000});
    await ready();
    await page.locator('[data-ql-action="mode-sql"]').first().click();
    const query = async sql => {
      await page.locator('[data-ql-sql]').fill(sql);
      await page.locator('[data-ql-sql]').press('Escape');
      await page.locator('[data-ql-action="run"]').click();
      await ready();
      return page.locator('.ql-result-table tbody tr').evaluateAll(nodes => nodes.map(n => [...n.querySelectorAll('td')].map(td => td.textContent)));
    };
    assert.deepEqual(await query("SELECT region, COUNT(*) FROM measure_regions WHERE measure_id LIKE 'ni-2007-nau-%-2010' GROUP BY region ORDER BY region"), [['HB', '14'], ['NI', '14']]);
    assert.deepEqual(await query("SELECT COUNT(DISTINCT measure_id), COUNT(*) FROM measure_regions WHERE measure_id LIKE 'ni-2007-nau-%-2010'"), [['14', '28']]);
    assert.deepEqual(await query("SELECT amount, kind FROM payments WHERE measure_id='ni-2007-nau-c-2010' ORDER BY amount, kind"), [['35', 'addon'], ['137', 'variant'], ['262', 'variant'], ['271', 'variant'], ['530', 'cap'], ['662', 'variant'], ['693', 'variant'], ['1107', 'variant']]);
    await screenshot('05-sql-control-cost-and-phases');
    return {uniqueMeasures: 14, regionMemberships: 28, cPaymentRows: 8};
  });

  await check('The edition and limitations remain readable in 390px detail views', async () => {
    await page.setViewportSize({width: 390, height: 844});
    for (const code of ['A3', 'C', 'W2']) {
      await detail(measures.find(m => m.code === code));
      await page.waitForFunction(() => document.querySelector('.sidebar')?.getBoundingClientRect().right <= 1);
      const dimensions = await page.evaluate(() => ({width: innerWidth, scroll: document.documentElement.scrollWidth}));
      assert.ok(dimensions.scroll <= dimensions.width + 1, code + ' has no horizontal page overflow');
    }
    await screenshot('06-mobile-w2');
    await page.setViewportSize({width: 1440, height: 1000});
  });

  await check('The exercised data/source flows report no browser errors or failed requests', async () => {
    assert.deepEqual(report.pageErrors, []);
    assert.deepEqual(report.failedResponses, []);
    assert.deepEqual(report.externalRequests, []);
  });
}
