#!/usr/bin/env node
/** Run the animal filter and atlas checks against a local dashboard. */
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {runBrowserSuite} from '../tests/browser/browser-session.mjs';
import {checkAnimalFilters} from '../tests/browser/animal-filters.mjs';
import {checkAnimalAtlas} from '../tests/browser/animal-atlas.mjs';

const args = process.argv.slice(2);
const option = (name, fallback) => args.includes(name) ? args[args.indexOf(name) + 1] : fallback;
if (args.includes('--help')) {
  console.log('Usage: node tools/check_animals_browser.mjs [--url http://127.0.0.1:8765] [--suite all|filters|atlas] [--output directory]');
  console.log('Requires Playwright and Chromium. PLAYWRIGHT_CHROMIUM_EXECUTABLE can select an installed browser.');
  process.exit(0);
}
const suite = option('--suite', 'all');
if (!['all', 'filters', 'atlas'].includes(suite)) throw new Error('Unknown suite: ' + suite);
const url = option('--url', 'http://127.0.0.1:8765').replace(/\/$/, '');
const root = fileURLToPath(new URL('../', import.meta.url));
const output = path.resolve(option('--output', path.join(root, 'docs/qa/animals')));
const suites = {
  filters: {run: checkAnimalFilters, viewport: {width: 1536, height: 1024}},
  atlas: {run: checkAnimalAtlas, viewport: {width: 1600, height: 1000}},
};
for (const name of suite === 'all' ? Object.keys(suites) : [suite]) {
  const result = await runBrowserSuite({name, url, output: path.join(output, name), ...suites[name]});
  if (result.failed) process.exitCode = 1;
}
