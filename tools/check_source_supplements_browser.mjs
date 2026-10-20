#!/usr/bin/env node
import path from 'node:path';
import {runBrowserSuite} from '../tests/browser/browser-session.mjs';
import {checkSourceSupplements} from '../tests/browser/source-supplements.mjs';

const args=process.argv.slice(2);
const option=(key,fallback)=>args.includes(key)?args[args.indexOf(key)+1]:fallback;
if(args.includes('--help')){
 console.log('Usage: node tools/check_source_supplements_browser.mjs [--url http://127.0.0.1:8766] [--output directory]');
 process.exit(0);
}
const result=await runBrowserSuite({name:'source-supplements',url:option('--url','http://127.0.0.1:8766').replace(/\/$/,''),
 output:path.resolve(option('--output','test-results/source-supplements')),viewport:{width:1440,height:1000},run:checkSourceSupplements});
if(result.failed)process.exitCode=1;
