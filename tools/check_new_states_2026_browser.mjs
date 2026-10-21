#!/usr/bin/env node
import path from 'node:path';
import {runBrowserSuite} from '../tests/browser/browser-session.mjs';
import {checkNewStates2026} from '../tests/browser/new-states-2026.mjs';

const args = process.argv.slice(2);
const option = (key, fallback) => args.includes(key) ? args[args.indexOf(key) + 1] : fallback;
if (args.includes('--help')) {
  console.log('Usage: node tools/check_new_states_2026_browser.mjs [--url http://127.0.0.1:8765] [--output directory]');
  console.log('Requires the built catalogue, original PDFs, local browser dependencies, Playwright and Chromium.');
  process.exit(0);
}
const result = await runBrowserSuite({
  name: 'new-states-2026',
  url: option('--url', 'http://127.0.0.1:8765').replace(/\/$/, ''),
  output: path.resolve(option('--output', 'test-results/new-states-2026')),
  viewport: {width: 1440, height: 1000},
  run: checkNewStates2026,
});
if (result.failed) process.exitCode = 1;
