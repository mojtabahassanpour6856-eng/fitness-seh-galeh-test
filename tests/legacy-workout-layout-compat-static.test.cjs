const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');

test('legacy compact mapping is restricted to sequential standalone rows', () => {
  assert.match(source, /function legacyCompactRowIndexes\(groups\)/);
  assert.match(source, /group\.length!==1\|\|group\[0\]\?\.group_key/);
  assert.match(source, /orders\.some\(\(order,index\)=>order!==index\+1\)/);
  assert.match(source, /legacyCompactRowIndexes\(groups\)/);
  assert.match(source, /legacyCompactRowIndexes\(existingGroups\)/);
});

test('supported historical aliases are normalized before display and save', () => {
  for (const [alias, canonical] of [
    ['giant_set', 'giant'], ['giant-set', 'giant'], ['drop_set', 'drop'],
    ['dropset', 'drop'], ['rest-pause', 'rest_pause'], ['time_based', 'timed']
  ]) {
    assert.ok(source.includes("'" + alias + "':'" + canonical + "'") ||
      source.includes(alias + ":'" + canonical + "'"), alias);
  }
  assert.match(source, /function canonicalTrainingSystem\(value\)/);
});

test('existing REST persistence and verify-before-cleanup remain; no new RPC is wired', () => {
  assert.match(source, /await sbWrite\('\/trainee_workout_exercises/);
  assert.match(source, /const verifiedBeforeCleanup=await sbGet/);
  assert.doesNotMatch(source, /save_trainee_workout_session_atomic/);
});
