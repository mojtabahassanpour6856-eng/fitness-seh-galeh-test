import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

const html=fs.readFileSync('offline-preview/index.html','utf8');
const sw=fs.readFileSync('offline-preview/sw.js','utf8');
const manifest=JSON.parse(fs.readFileSync('offline-preview/manifest.webmanifest','utf8'));

test('preview is isolated from Supabase and real user data',()=>{
 assert.doesNotMatch(html,/supabase\.co|service_role|trainee_payment_receipts/i);
 assert.match(html,/بدون اتصال به Supabase/);
 assert.match(html,/seh\.offline-safe-shell\.v1/);
});
test('offline UI hides demo private content without a valid marker',()=>{
 assert.match(html,/body\.limited #authDemo/);
 assert.match(html,/body\.limited \.private-nav/);
 assert.match(html,/version===1&&x\.view==='home'/);
});
test('online verification endpoint is never cached',()=>{
 assert.match(sw,/health\.txt/);
 assert.match(sw,/if\(url\.pathname\.endsWith\('\/health\.txt'\)\)return/);
});
test('service worker caches only the preview shell assets',()=>{
 assert.match(sw,/const ASSETS=\['\.\/','\.\/index\.html','\.\/manifest\.webmanifest','\.\/icon\.svg'\]/);
 assert.doesNotMatch(sw,/POST|background.?sync/i);
});
test('inline JavaScript and service worker parse cleanly',()=>{
 const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/gi)];
 assert.equal(scripts.length,1);
 assert.doesNotThrow(()=>new Function(scripts[0][1]));
 assert.doesNotThrow(()=>new Function(sw));
});
test('PWA scope is isolated to this preview folder',()=>{
 assert.equal(manifest.scope,'./');
 assert.equal(manifest.start_url,'./');
 assert.equal(manifest.display,'standalone');
});


const rootHtml=fs.readFileSync('index.html','utf8');
const rootSw=fs.readFileSync('sw.js','utf8');
const rootManifest=JSON.parse(fs.readFileSync('manifest.json','utf8'));

test('root test PWA identity, start URL and scope stay inside the test Pages path',()=>{
 assert.equal(rootManifest.id,'/fitness-seh-galeh-test/');
 assert.equal(rootManifest.start_url,'/fitness-seh-galeh-test/?appicon=gold20261018');
 assert.equal(rootManifest.scope,'/fitness-seh-galeh-test/');
 assert.ok(rootHtml.includes('<link rel="manifest" href="./manifest.json">'));
 assert.ok(rootHtml.includes("navigator.serviceWorker.register('./sw.js',{scope:'./'})"));
 assert.equal(rootHtml.includes('<base '),false);
});

test('root PWA manifest references an existing install icon',()=>{
 assert.equal(rootManifest.icons.length,1);
 assert.equal(rootManifest.icons[0].src,'icon.svg');
 assert.equal(rootManifest.icons[0].type,'image/svg+xml');
 assert.ok(fs.existsSync(rootManifest.icons[0].src));
 assert.ok(fs.readFileSync(rootManifest.icons[0].src,'utf8').includes('<svg'));
});

test('root service worker caches only same-origin static shell assets and handles notifications',()=>{
 assert.match(rootSw,/const\s+SHELL_ASSETS\s*=/);
 assert.match(rootSw,/SHELL_ASSET_PATHS\.has\(relativePath\)/);
 assert.match(rootSw,/if\s*\(\s*!isInAppScope\(url\)\s*\)\s*return/);
 assert.match(rootSw,/addEventListener\('push'/);
 assert.match(rootSw,/addEventListener\('notificationclick'/);
 assert.doesNotMatch(rootSw,/\/rest\/v1\/|\/functions\/v1\/|Authorization|service_role/i);
});


test('root app is isolated to the TEST Supabase project and exposes no privileged key',()=>{
 assert.ok(rootHtml.includes('https://udptdznbvewkublvzmtm.supabase.co'));
 assert.doesNotMatch(rootHtml,/qfakyudgidsumeuoqoot/i);
 assert.doesNotMatch(rootHtml,/service_role|sb_secret_[A-Za-z0-9_-]+/i);
});

test('every root service-worker shell asset exists in the test repository',()=>{
 const start=rootSw.indexOf('const SHELL_ASSETS = [');
 assert.ok(start>=0,'root service-worker shell asset list should be present');
 const end=rootSw.indexOf('];',start);
 assert.ok(end>start,'root service-worker shell asset list should close');
 const block=rootSw.slice(start,end);
 const assets=[...block.matchAll(/'([^']+)'/g)].map(item=>item[1]);
 assert.ok(assets.length>=10,'full test app shell should include its supporting assets');
 for(const asset of assets) assert.ok(fs.existsSync(asset),`missing test shell asset: ${asset}`);
});


const workoutHtml=fs.readFileSync('index.html','utf8');

test('active workout loader selects one plan and never mixes movements across plans',()=>{
 const marker='window.loadWorkoutForClient=async function(){';
 const start=workoutHtml.lastIndexOf(marker);
 assert.ok(start>0,'final guarded workout loader should exist');
 const end=workoutHtml.indexOf('window.saveWorkoutPlan=async function(){',start);
 assert.ok(end>start,'loader should end before the guarded save function');
 const loader=workoutHtml.slice(start,end);
 assert.match(loader,/limit=10/);
 assert.match(loader,/for\s*\(const candidate of plans\)/);
 assert.match(loader,/workout_plan_id=eq\.\x27\+encodeURIComponent\(candidate\.id\)/);
 assert.match(loader,/if\(candidateRows\.length\)\{plan=candidate;rows=candidateRows;break;\}/);
 assert.match(loader,/workoutPlanOwnerId=traineeId/);
 assert.match(loader,/requestId!==workoutRequestSeq/);
 assert.doesNotMatch(loader,/Promise\.all\(/);
});

test('workout plan save blocks double taps and verifies the saved row',()=>{
 const start=workoutHtml.lastIndexOf('window.saveWorkoutPlan=async function(){');
 const end=workoutHtml.indexOf('window.addWorkoutExercise=async function(){',start);
 assert.ok(start>0&&end>start,'final guarded workout save function should exist');
 const save=workoutHtml.slice(start,end);
 assert.match(save,/if\(window\.__sehWorkoutPlanSaving\)return/);
 assert.match(save,/window\.__sehWorkoutPlanSaving=true/);
 assert.match(save,/window\.__sehWorkoutPlanSaving=false/);
 assert.match(save,/finally\s*\{/);
 assert.match(save,/savedRow\.plan_date/);
 assert.match(save,/savedRow\.trainee_id/);
});

test('session saves are scoped to one plan and one training day, verified before cleanup',()=>{
 const start=workoutHtml.indexOf('async function validateAndSaveSession');
 assert.ok(start>0,'session save routine should exist');
 const end=workoutHtml.indexOf(' function install(){',start);
 assert.ok(end>start,'session save routine should have a bounded end');
 const save=workoutHtml.slice(start,end);
 assert.match(save,/const sessionIndex=active/);
 assert.match(save,/const sessionName=names\[sessionIndex\]/);
 assert.match(save,/allRows\.filter\(r=>String\(r\.training_day\|\|''\)===sessionName\)/);
 assert.match(save,/workout_plan_id=eq\.\x27\+encodeURIComponent\(planId\)/);
 const verify=save.indexOf('const verifiedBeforeCleanup=await sbGet');
 const cleanup=save.indexOf('for(const old of stale)');
 assert.ok(verify>0&&cleanup>verify,'database read-back must happen before stale rows are deleted');
 assert.match(save,/verifiedBeforeCleanup\.some/);
 assert.match(save,/training_day=eq\.\x27\+encodeURIComponent\(sessionName\)/);
 assert.match(save,/if\(saveInFlight\)/);
});
