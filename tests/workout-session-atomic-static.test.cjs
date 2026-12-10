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
// Old single-exercise code used a plan-wide order counter, so each session
// can begin at an arbitrary positive order and can contain gaps.
assert.deepEqual(mapping.legacyCompactRowIndexes(singletonGroups([2, 3])), [0, 1]);
assert.deepEqual(mapping.legacyCompactRowIndexes(singletonGroups([1, 3])), [0, 1]);
assert.deepEqual(mapping.legacyCompactRowIndexes(singletonGroups([7, 12, 24])), [0, 1, 2]);
assert.deepEqual(mapping.legacyCompactRowIndexes(singletonGroups([10, 20])), [0, 1]);
assert.equal(mapping.legacyCompactRowIndexes(singletonGroups([1, 1])), null);
assert.equal(mapping.legacyCompactRowIndexes(singletonGroups([7, 7, 24])), null);
const legacySuperset = [
  { id: 10, sort_order: 7, group_key: 'A1', training_system: 'superset', sets: 3, reps: '10', rest_seconds: 60 },
  { id: 11, sort_order: 8, group_key: 'A1', training_system: 'superset', sets: 3, reps: '10', rest_seconds: 60 }
];
const legacyTriset = [
  { id: 12, sort_order: 12, group_key: 'B1', training_system: 'triset', sets: 3, reps: '12', rest_seconds: 45 },
  { id: 13, sort_order: 13, group_key: 'B1', training_system: 'triset', sets: 3, reps: '12', rest_seconds: 45 },
  { id: 14, sort_order: 14, group_key: 'B1', training_system: 'triset', sets: 3, reps: '12', rest_seconds: 45 }
];
const legacyGiantThree = [0, 1, 2].map(i => ({
  id: 20 + i, sort_order: 30 + i, group_key: 'C1',
  training_system: 'giant', sets: 4, reps: '10', rest_seconds: 60
}));
const legacyGiantFour = [0, 1, 2, 3].map(i => ({
  id: 30 + i, sort_order: 40 + i, group_key: 'D1',
  training_system: 'giant', sets: 4, reps: '10', rest_seconds: 60
}));
const legacySingle = [{ id: 40, sort_order: 55, group_key: null, training_system: 'normal' }];
assert.deepEqual(mapping.legacyCompactRowIndexes([legacySuperset, legacySingle]), [0, 1]);
assert.deepEqual(mapping.legacyCompactRowIndexes([legacyTriset, legacySingle]), [0, 1]);
assert.deepEqual(mapping.legacyCompactRowIndexes([legacyGiantThree, legacySingle]), [0, 1]);
assert.deepEqual(mapping.legacyCompactRowIndexes([legacyGiantFour, legacySingle]), [0, 1]);
assert.equal(mapping.legacyCompactRowIndexes([[...legacySuperset, { ...legacySuperset[1], sort_order: 9 }]]), null);
assert.equal(mapping.legacyCompactRowIndexes([[...legacySuperset.slice(0, 1), { ...legacySuperset[1], reps: '8' }]]), null);
assert.equal(mapping.legacyCompactRowIndexes([[{ ...legacySuperset[0], sort_order: 7 }, { ...legacySuperset[1], sort_order: 7 }]]), null);
assert.equal(mapping.legacyCompactRowIndexes([[{ sort_order: 1, group_key: 'g', training_system: 'superset' }]]), null);

const grouped = mapping.rowGroups([
  { id: 2, sort_order: 10, group_key: 'superset-a', training_system: 'superset' },
  { id: 1, sort_order: 10, group_key: 'superset-a', training_system: 'superset' },
  { id: 3, sort_order: 20, group_key: null, training_system: 'normal' }
]);
assert.equal(grouped.length, 2);
assert.equal(grouped[0].length, 2);
// A1 was historically also used as a label for ordinary movements. Those
// rows must remain separate even when their group_key values are identical.
const labelledNormalRows = mapping.rowGroups([
  { id: 51, sort_order: 7, group_key: 'A1', training_system: 'normal' },
  { id: 52, sort_order: 12, group_key: 'A1', training_system: 'normal' }
]);
assert.equal(labelledNormalRows.length, 2);
assert.deepEqual(labelledNormalRows.map(group => group.length), [1, 1]);
assert.deepEqual(mapping.legacyCompactRowIndexes(labelledNormalRows), [0, 1]);
assert.deepEqual(mapping.legacyCompactRowIndexes([[
  { id: 60, sort_order: 10, group_key: 'G1', training_system: 'giant_set', sets: 3, reps: '8', rest_seconds: 60 },
  { id: 61, sort_order: 11, group_key: 'G1', training_system: 'giant_set', sets: 3, reps: '8', rest_seconds: 60 },
  { id: 62, sort_order: 12, group_key: 'G1', training_system: 'giant_set', sets: 3, reps: '8', rest_seconds: 60 }
]]), [0]);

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
for (const sql of [migration, lockingMigration, aliasMigration]) {
  assert.match(sql, /d\.training_system = 'superset'[\s\S]*<> 2/i);
  assert.match(sql, /d\.training_system = 'triset'[\s\S]*<> 3/i);
  assert.match(sql, /not in \(3,4\)/i);
}
assert.match(html, /r\.system==='giant'\?\[3,4\]\.includes\(r\.exerciseIds\.length\)/);


console.log(`PASS: ${scripts.length} inline scripts, legacy mapping, exact multiset verification, and atomic-save safeguards`);
