#!/usr/bin/env node
import path from 'node:path';
import {runBrowserSuite} from '../tests/browser/browser-session.mjs';
import {checkNiNau2010} from '../tests/browser/ni-nau-2010.mjs';
const args = process.argv.slice(2);
const option = (key, fallback) => args.includes(key) ? args[args.indexOf(key) + 1] : fallback;
if (args.includes('--help')) {
  console.log('Usage: node tools/check_ni_nau_2010_browser.mjs [--url http://127.0.0.1:8765] [--output directory]');
  console.log('Requires built catalogue/SQL projection, original PDF, local browser dependencies, Playwright and Chromium.');
  process.exit(0);
}
const report = await runBrowserSuite({
  name: 'ni-nau-bau-2010', url: option('--url', 'http://127.0.0.1:8765').replace(/\/$/, ''),
  output: path.resolve(option('--output', 'test-results/ni-nau-bau-2010')),
  viewport: {width: 1440, height: 1000}, run: checkNiNau2010,
});
if (report.failed) process.exitCode = 1;
