/** Shared lifecycle for optional Playwright checks; no application dependency. */
import fs from 'node:fs/promises';
import path from 'node:path';
import {createRequire} from 'node:module';

const require = createRequire(import.meta.url);

function loadPlaywright() {
  try {
    return require('playwright');
  } catch (cause) {
    throw new Error('Browser checks require Playwright. Install it with npm install --no-save playwright and npx playwright install chromium.', {cause});
  }
}

export async function runBrowserSuite({name, url, output, viewport, run}) {
  const {chromium} = loadPlaywright();
  const launch = {headless: true};
  if (process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE) {
    launch.executablePath = process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE;
  }
  if (process.env.ATLAS_CHROMIUM_ARGS_FILE) {
    launch.args = JSON.parse(await fs.readFile(process.env.ATLAS_CHROMIUM_ARGS_FILE, 'utf8'));
  }
  await fs.mkdir(output, {recursive: true});
  const browser = await chromium.launch(launch);
  const report = {
    suite: name, browser: browser.version(), url, date: new Date().toISOString(),
    checks: [], screenshots: [], pageErrors: [], failedResponses: [], externalRequests: [],
    limitations: ['Results describe the configured Chromium renderer, not every browser or graphics device.'],
  };
  let page;
  const observed = [];
  const screenshot = async (file, target = page) => {
    await target.screenshot({path: path.join(output, file + '.png')});
    report.screenshots.push(file + '.png');
  };
  const check = async (title, test) => {
    const started = Date.now();
    try {
      const details = await test();
      report.checks.push({name: title, status: 'passed', ms: Date.now() - started, ...(details ? {details} : {})});
      console.log('PASS', title);
    } catch (error) {
      report.checks.push({name: title, status: 'failed', ms: Date.now() - started, error: error.message});
      console.error('FAIL', title, error.message);
      await screenshot('failure-' + report.checks.length).catch(() => {});
    }
  };
  try {
    const context = await browser.newContext({viewport, deviceScaleFactor: 1, acceptDownloads: true});
    page = await context.newPage();
    page.on('pageerror', error => report.pageErrors.push(error.message));
    page.on('request', request => {
      const target = request.url();
      observed.push(target);
      if (/^https?:/.test(target) && new URL(target).origin !== new URL(url).origin) {
        report.externalRequests.push(target);
      }
    });
    page.on('response', response => {
      if (response.status() >= 400) report.failedResponses.push({url: response.url(), status: response.status()});
    });
    await run({browser, context, page, url, output, report, check, screenshot, observed});
  } catch (error) {
    report.checks.push({name: 'Browser setup or suite', status: 'failed', error: error.stack});
    console.error(error);
  } finally {
    report.passed = report.checks.filter(check => check.status === 'passed').length;
    report.failed = report.checks.filter(check => check.status === 'failed').length;
    try {
      await fs.writeFile(path.join(output, 'report.json'), JSON.stringify(report, null, 2) + '\n');
    } finally {
      await browser.close();
    }
  }
  console.log(`${name}: ${report.passed} passed, ${report.failed} failed. ${output}`);
  return report;
}
