#!/usr/bin/env node
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {checkNiNib2021,projectRoot} from '../tests/browser/ni-nib-2021.mjs';
const {runBrowserSuite}=await import(pathToFileURL(path.join(projectRoot,'tests/browser/browser-session.mjs')));
const args=process.argv.slice(2);
const option=(key,fallback)=>args.includes(key)?args[args.indexOf(key)+1]:fallback;
if(args.includes('--help')){
 console.log('Usage: node tools/check_ni_nib_2021_browser.mjs [--url http://127.0.0.1:8765] [--output directory]');
 console.log('DEJA_METT_PROJECT may point to the current SCE project. Requires built catalogue/SQL, local original PDFs and Playwright/Chromium.');
 process.exit(0);
}
const report=await runBrowserSuite({name:'ni-nib-aum-2021-complete',url:option('--url','http://127.0.0.1:8765').replace(/\/$/,''),output:path.resolve(option('--output',path.join(projectRoot,'test-results/ni-nib-aum-2021'))),viewport:{width:1440,height:1000},run:checkNiNib2021});
if(report.failed)process.exitCode=1;
