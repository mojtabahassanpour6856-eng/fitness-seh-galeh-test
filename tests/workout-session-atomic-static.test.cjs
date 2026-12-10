'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const migration = fs.readFileSync(
  path.join(root, 'supabase/migrations/20261208094831_atomic_workout_session_save_v1.sql'),
  'utf8'
);
const lockingMigration = fs.readFileSync(
  path.join(root, 'supabase/migrations/20261208095345_lock_workout_session_rows_before_snapshot.sql'),
  'utf8'
);
const aliasMigration = fs.readFileSync(
  path.join(root, 'supabase/migrations/20261208100500_preserve_legacy_workout_training_system_aliases.sql'),
  'utf8'
);

// Every inline script must remain syntactically valid.
const scripts = [...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)]
  .map(match => match[1])
  .filter(source => source.trim());
scripts.forEach((source, index) => {
  assert.doesNotThrow(() => new Function(source), `inline script ${index + 1} parses`);
});

// Exercise the exact row-grouping and legacy compatibility helpers used by the app.
const mapStart = html.indexOf('function rowGroups');
const mapEnd = html.indexOf('async function hydrateDrafts', mapStart);
assert.ok(mapStart >= 0 && mapEnd > mapStart, 'row mapping helpers are present');
const mapping = new Function(
  html.slice(mapStart, mapEnd) +
  '; return { rowGroups, legacyCompactRowIndexes };'
)();

const singletonGroups = orders => orders.map(sort_order => [{ sort_order, group_key: null }]);
assert.deepEqual(mapping.legacyCompactRowIndexes(singletonGroups([1, 2, 3])), [0, 1, 2]);
assert.equal(mapping.legacyCompactRowIndexes(singletonGroups([2, 3])), null);
assert.equal(mapping.legacyCompactRowIndexes(singletonGroups([1, 3])), null);
assert.equal(mapping.legacyCompactRowIndexes(singletonGroups([1, 1])), null);
assert.equal(mapping.legacyCompactRowIndexes([[{ sort_order: 1, group_key: 'g' }, { sort_order: 2, group_key: 'g' }]]), null);
assert.equal(mapping.legacyCompactRowIndexes(singletonGroups([10, 20])), null);

const grouped = mapping.rowGroups([
  { id: 2, sort_order: 10, group_key: 'superset-a' },
  { id: 1, sort_order: 10, group_key: 'superset-a' },
  { id: 3, sort_order: 20, group_key: null }
]);
assert.equal(grouped.length, 2);
assert.equal(grouped[0].length, 2);

// Test the exact multiset verifier used before and after the atomic RPC.
const saveStart = html.indexOf('async function validateAndSaveSession');
const signatureStart = html.indexOf('const rowSignature=row=>', saveStart);
const helpersEnd = html.indexOf('if(!same(currentClient?.id,traineeId)', signatureStart);
assert.ok(saveStart >= 0 && signatureStart > saveStart && helpersEnd > signatureStart);
const verifier = new Function(
  html.slice(signatureStart, helpersEnd) +
  '; return { rowSignature, multisetContains };'
)();

const row = {
  exercise_id: '501',
  training_day: 'شنبه',
  sort_order: 10,
  sets: 3,
  reps: '10',
  rest_seconds: 60,
  training_system: 'normal',
  group_key: null,
  notes: null,
  is_completed: false
};
assert.equal(verifier.multisetContains([row], [row]), true);
assert.equal(verifier.multisetContains([row], [row, row]), false);
assert.equal(verifier.multisetContains([row, row], [row, row]), true);
assert.equal(verifier.multisetContains([{ ...row, notes: 'keep' }], [row]), false);
assert.equal(verifier.multisetContains([{ ...row, is_completed: true }], [row]), false);
assert.equal(verifier.multisetContains([{ ...row, group_key: 'g' }], [row]), false);

// The browser path must use the single transaction, not row-by-row REST writes.
const saveFn = html.slice(saveStart, html.indexOf('function install()', saveStart));
assert.match(saveFn, /\/rpc\/save_trainee_workout_session_atomic/);
assert.match(saveFn, /p_expected_rows:snapshotRows/);
assert.match(saveFn, /p_desired_rows:desiredRows/);
assert.match(saveFn, /multisetContains\(verified,expectedRows\)/);

// The six-session planner must hide the obsolete legacy session/system/group
// form when it reuses the old workoutDay element created during coach setup.
const ensureStart = html.indexOf('function ensureDay()', html.indexOf('seh-six-session-workout-planner'));
const ensureEnd = html.indexOf('function renderTabs()', ensureStart);
assert.ok(ensureStart >= 0 && ensureEnd > ensureStart, 'session compatibility selector helper is present');
const ensureDaySource = html.slice(ensureStart, ensureEnd);
assert.match(ensureDaySource, /day\.hidden=true/);
assert.match(ensureDaySource, /day\.style\.display='none'/);
assert.match(ensureDaySource, /legacyGrid\.querySelector\('#workoutSystem'\)/);
assert.match(ensureDaySource, /legacyGrid\.querySelector\('#workoutGroup'\)/);
assert.match(ensureDaySource, /legacyGrid\.hidden=true/);
assert.doesNotMatch(saveFn, /sbWrite\([^)]*trainee_workout_exercises/);

// Migration safeguards: invoker privileges, row lock, stale-snapshot rejection,
// and deletion restricted to the selected plan + training day.
assert.match(migration, /create or replace function public\.save_trainee_workout_session_atomic/i);
assert.doesNotMatch(migration, /security definer/i);
assert.match(lockingMigration, /for update/i);
assert.match(migration, /v_current is distinct from p_expected_rows/i);
assert.match(migration, /where e\.workout_plan_id = p_plan_id\s+and e\.training_day = p_training_day/i);
assert.match(migration, /grant execute[\s\S]*to authenticated/i);
assert.match(migration, /from anon/i);
assert.match(lockingMigration, /perform 1[\s\S]*from public\.trainee_workout_exercises[\s\S]*for update/i);
assert.match(lockingMigration, /v_current is distinct from p_expected_rows/i);
assert.match(aliasMigration, /'giant_set','giant-set'/i);
assert.match(aliasMigration, /'drop_set','drop-set','dropset'/i);
assert.match(aliasMigration, /'rest_pause','rest-pause'[\s\S]*'restpause'/i);
assert.match(aliasMigration, /'pre_exhaust','circuit'/i);
assert.match(aliasMigration, /where d\.training_system in \('superset','triset','giant','giant_set','giant-set'\)/i);

console.log(`PASS: ${scripts.length} inline scripts, legacy mapping, exact multiset verification, and atomic-save safeguards`);
