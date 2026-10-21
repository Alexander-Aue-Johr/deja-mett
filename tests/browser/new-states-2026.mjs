import assert from 'node:assert/strict';
import fs from 'node:fs/promises';

/** Integration of both source-reviewed rounds of 2026 state additions. */
export async function checkNewStates2026({page, url, check, screenshot, report}) {
  const raw = JSON.parse(await fs.readFile(new URL('../../web/data/catalog.json', import.meta.url), 'utf8'));
  const expected = {BB: 5, BW: 63, BY: 374, HE: 30, MV: 7, NI: 24, NW: 79, SH: 5, SN: 44, ST: 8};
  const samples = {BB: 'FP3110', MV: '6.2', NI: 'BV1', SH: 'FP6137', SN: 'AL2', ST: 'MS10'};
  const normalizeCode = code => code.replaceAll(/\s/g, '');
  const closeSource = async () => {
    const close = page.locator('[data-source-ui="close"]');
    if (await close.isVisible()) await close.click();
  };
  const hook = () => page.evaluate(async () => {
    const {SourceWorkspace} = await import('./js/source-workspace.js');
    for (const name of ['open', 'openJson']) {
      const original = SourceWorkspace.prototype[name];
      SourceWorkspace.prototype[name] = function (...args) {
        window.__newStatesSource = this;
        return original.apply(this, args);
      };
    }
  });
  const readJson = () => page.evaluate(() => {
    const json = window.__newStatesSource.json;
    let value = json.root;
    for (const key of json.descriptor.pointer.split('/').slice(1)) {
      value = value[key.replaceAll('~1', '/').replaceAll('~0', '~')];
    }
    return {file: json.descriptor.file, value};
  });

  await check('The state overview reports ten populated states and preserves the previous state counts', async () => {
    await page.goto(url + '/#regions');
    await page.locator('.state-card').first().waitFor();
    assert.equal(await page.locator('.state-card').count(), 16);
    assert.equal(await page.locator('.state-card:not(.missing)').count(), 10);
    for (const [region, count] of Object.entries(expected)) {
      assert.equal(await page.locator(`.state-card[href="#measures?region=${region}"] .state-count`).innerText(), String(count));
    }
    await screenshot('01-ten-states');
  });

  for (const region of Object.keys(samples)) {
    await check(`${region}: every new measure is reachable through the paginated state filter`, async () => {
      await page.goto(url + '/#measures?region=' + region);
      await page.locator('.catalogue-toolbar').waitFor();
      assert.equal(await page.locator('[data-filter="region"]').inputValue(), region);
      assert.equal(await page.locator('.catalogue-toolbar p strong').innerText(), expected[region] + ' Maßnahmenfassungen');
      const ids = [];
      while (true) {
        const links = await page.locator('#catalogue-results .measure-title').evaluateAll(elements => elements.map(element => element.getAttribute('href')));
        ids.push(...links.map(link => new URLSearchParams(link.split('?')[1]).get('id')));
        const next = page.locator('.pages button').last();
        if (await next.isDisabled()) break;
        await next.click();
      }
      assert.equal(new Set(ids).size, expected[region]);
      assert.deepEqual(ids.sort(), raw.measures.filter(measure => measure.region === region).map(measure => measure.id).sort());
      return {region, reachableMeasures: ids.length};
    });

    await check(`${region}: measure, original PDF highlight and canonical fact JSON remain connected`, async () => {
      const measure = raw.measures.find(item => item.region === region && normalizeCode(item.code) === samples[region]);
      assert.ok(measure, 'The independently chosen representative measure exists.');
      await page.goto(url + '/#measure?id=' + measure.id);
      await page.locator('.detail-hero h1').waitFor();
      await hook();
      assert.equal(await page.locator('.detail-hero h1').innerText(), measure.title);
      assert.equal(await page.locator('.payment-card').count(), measure.payments.length);
      const source = page.locator('.hero-source-actions [data-sources]').first();
      const firstRef = (await source.getAttribute('data-sources')).split(',')[0];
      assert.equal(firstRef, measure.title_source_refs[0]);
      const annotation = raw.annotations.find(item => item.id === firstRef);
      const document = raw.documents.find(item => item.id === annotation.doc);
      await source.click();
      await page.waitForFunction(({doc, number}) => window.__newStatesSource?.pdf.documentId === doc && window.__newStatesSource.pdf.renderedPages?.has(number), {doc: document.id, number: annotation.page}, {timeout: 45000});
      // A previous document can retain its page-number cache while the next PDF loads.
      // The connected highlighted DOM is the actual readiness condition for this check.
      await page.locator('.pdf-page.rendered .pdf-box.selected').first().waitFor({state: 'visible', timeout: 45000});
      assert.equal(await page.locator('#pdf-original').getAttribute('href'), document.url + '#page=' + annotation.page);
      assert.ok(await page.locator('.pdf-box.selected').count() > 0);
      await screenshot('02-' + region.toLowerCase() + '-source');
      await closeSource();

      const chip = page.locator('.constraints [data-fact-json-field]').first();
      assert.ok(await chip.count(), 'A structured source fact is visible.');
      const factId = await chip.getAttribute('data-fact-json-field');
      const fact = raw.requirements.flatMap(requirement => requirement.structured?.facts || []).find(item => item.id === factId);
      assert.ok(fact, 'The fact comes from the canonical requirements table.');
      await chip.click();
      await page.waitForFunction(expected => {
        const json = window.__newStatesSource?.json;
        if (json?.descriptor?.file !== 'data/requirements.json' || json.root === undefined) return false;
        let value = json.root;
        for (const key of json.descriptor.pointer.split('/').slice(1)) {
          value = value?.[key.replaceAll('~1', '/').replaceAll('~0', '~')];
        }
        return value?.id === expected;
      }, factId);
      const found = await readJson();
      assert.equal(found.file, 'data/requirements.json');
      assert.deepEqual(found.value, fact);
      await closeSource();
      return {measure: measure.id, document: document.id, physicalPage: annotation.page, fact: factId};
    });
  }

  await check('The real SQLite query projection includes all six added state datasets', async () => {
    await page.goto(url + '/#query');
    const ready = () => page.waitForFunction(() => document.querySelector('[data-ql-action="run"]') && !document.querySelector('[data-ql-action="run"]').disabled, null, {timeout: 60000});
    await ready();
    await page.locator('[data-ql-action="mode-sql"]').first().click();
    await page.locator('[data-ql-sql]').fill("SELECT region, COUNT(*) AS measures FROM measures WHERE region IN ('BB', 'MV', 'NI', 'SH', 'SN', 'ST') GROUP BY region ORDER BY region");
    await page.locator('[data-ql-sql]').press('Escape');
    await page.locator('[data-ql-action="run"]').click();
    await ready();
    const rows = await page.locator('.ql-result-table tbody tr').evaluateAll(elements => elements.map(element => [...element.querySelectorAll('td')].map(cell => cell.textContent)));
    assert.deepEqual(rows, [['BB', '5'], ['MV', '7'], ['NI', '24'], ['SH', '5'], ['SN', '44'], ['ST', '8']]);
    await screenshot('03-new-state-sql-counts');
  });

  await check('Each new state retains its source inventory and explicitly unresolved questions', async () => {
    await page.goto(url + '/#source-supplements');
    await page.locator('.source-supplements').waitFor();
    for (const region of Object.keys(samples).map(region => region.toLowerCase())) {
      const docs = raw.documents.filter(item => item.id.startsWith('doc-supp-' + region + '-'));
      assert.ok(docs.length > 0);
      for (const doc of docs) assert.equal(await page.locator('#source-' + doc.id).count(), 1);
      const questions = raw.classification_review.open_contexts.filter(item => item.measure_ids.some(id => id.startsWith(region + '-')));
      assert.ok(questions.length > 0);
      for (const issue of questions) {
        const text = await page.locator('#question-' + issue.id).innerText();
        assert.ok(text.includes(issue.secured));
        assert.ok(text.includes(issue.dependency));
        assert.ok(text.includes(issue.resolution));
      }
    }
  });

  await check('New state overview and representative details fit a 390px viewport', async () => {
    await page.setViewportSize({width: 390, height: 844});
    const targets = ['#regions', ...Object.entries(samples).map(([region, code]) => '#measure?id=' + raw.measures.find(item => item.region === region && normalizeCode(item.code) === code).id)];
    for (const target of targets) {
      await page.goto(url + '/' + target);
      await page.locator(target === '#regions' ? '.state-card' : '.detail-hero').first().waitFor();
      const dimensions = await page.evaluate(() => ({width: innerWidth, scroll: document.documentElement.scrollWidth}));
      assert.ok(dimensions.scroll <= dimensions.width + 1, target + ' has no horizontal page overflow.');
    }
    await screenshot('04-new-state-mobile');
  });

  await check('The tested data and source flows have no browser errors or failed local requests', async () => {
    assert.deepEqual(report.pageErrors, []);
    assert.deepEqual(report.failedResponses, []);
    assert.deepEqual(report.externalRequests, []);
  });
}
