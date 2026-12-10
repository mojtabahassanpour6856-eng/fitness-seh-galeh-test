'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const html = fs.readFileSync(path.resolve(__dirname, '../../index.html'), 'utf8');
const plannerStart = html.indexOf('<script id="seh-six-session-workout-planner">');
assert.ok(plannerStart >= 0, 'six-session planner exists');
const plannerEnd = html.indexOf('</script>', plannerStart);
assert.ok(plannerEnd > plannerStart, 'six-session planner script closes');
const planner = html.slice(plannerStart, plannerEnd);

const ensureStart = planner.indexOf('function ensureDay()');
const ensureEnd = planner.indexOf('function renderTabs()', ensureStart);
assert.ok(ensureStart >= 0 && ensureEnd > ensureStart, 'ensureDay helper exists');
const ensureDay = planner.slice(ensureStart, ensureEnd);

// The six-session planner may reuse the legacy hidden select as an internal
// value, but the legacy session/system/group controls must not remain visible.
assert.match(ensureDay, /day\.hidden\s*=\s*true/);
assert.match(ensureDay, /day\.style\.display\s*=\s*'none'/);
assert.match(ensureDay, /day\.setAttribute\('aria-hidden','true'\)/);
assert.match(ensureDay, /legacyGrid\.querySelector\('#workoutSystem'\)/);
assert.match(ensureDay, /legacyGrid\.querySelector\('#workoutGroup'\)/);
assert.match(ensureDay, /legacyGrid\.hidden\s*=\s*true/);
assert.match(ensureDay, /legacyGrid\.setAttribute\('aria-hidden','true'\)/);

// Preserve the compatibility element and the six-session selector logic.
assert.match(ensureDay, /day\.value\s*=\s*names\[active\]/);
assert.match(planner, /const names=\['جلسه اول','جلسه دوم','جلسه سوم','جلسه چهارم','جلسه پنجم','جلسه ششم'\]/);

console.log('PASS: legacy session/system/group controls are hidden while the six-session planner retains its internal session value.');
