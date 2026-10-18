#!/usr/bin/env node
/** Reuse the established full-detail check; preserve its historical V8 report. */
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../',import.meta.url));
const result=spawnSync(process.execPath,['tools/verify_ui_v8.mjs','--release','9.0.0','--report','docs/audit_v9/all_detail_render_review.json'],{cwd:root,stdio:'inherit'});
if(result.error)throw result.error;
process.exitCode=result.status??1;
