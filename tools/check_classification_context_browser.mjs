#!/usr/bin/env node
/** Repeatable browser checks for the shared assertion context and label policy. */
import path from 'node:path';
import {runBrowserSuite} from '../tests/browser/browser-session.mjs';
import {checkClassificationContext} from '../tests/browser/classification-context.mjs';

const args=process.argv.slice(2);
const option=(key,fallback)=>args.includes(key)?args[args.indexOf(key)+1]:fallback;
if(args.includes('--help')){
  console.log('Usage: node tools/check_classification_context_browser.mjs [--url http://127.0.0.1:8765] [--output directory]');
  console.log('Requires a built catalogue, a running local dashboard, Playwright and Chromium. Missing original PDFs are reported as a rendering limitation, never as a completed source review.');
  process.exit(0);
}
const result=await runBrowserSuite({
  name:'classification-context',url:option('--url','http://127.0.0.1:8765').replace(/\/$/,''),
  output:path.resolve(option('--output','test-results/classification-context')),
  viewport:{width:1440,height:1000},run:checkClassificationContext,
});
if(result.failed)process.exitCode=1;
