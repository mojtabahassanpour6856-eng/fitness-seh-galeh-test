const fs = require('node:fs');
const { chromium } = require('playwright');

const html = fs.readFileSync('index.html', 'utf8');
const marker = '<script id="seh-six-session-workout-planner">';
const start = html.indexOf(marker);
const end = html.indexOf('</script>', start);
if (start < 0 || end <= start) throw new Error('Six-session planner script not found');
const planner = html.slice(start + marker.length, end);

const rowMarkup = Array.from({ length: 9 }, (_, i) => `
<tr data-row="${i + 1}">
  <td>
    <select class="w9-exercise">
      <option value="">انتخاب حرکت</option>
      <option value="bench">پرس سینه</option>
      <option value="squat">اسکوات</option>
    </select>
    <div class="w9-movement-checklist" hidden></div>
    <div class="w9-movement-hint" hidden></div>
  </td>
  <td><select class="w9-system"><option value="normal">عادی</option></select></td>
  <td><input class="w9-sets" value="3"></td>
  <td><input class="w9-reps" value="10"></td>
  <td><input class="w9-rest" value="60"></td>
</tr>`).join('');

function fixture(seedRows = []) {
  return `<!doctype html><html><body>
    <div class="workout-nine-table-wrap">
      <table id="workoutNineTable"><tbody>${rowMarkup}</tbody></table>
    </div>
    <button id="sehAddSessionMovementsBtn" onclick="saveWorkoutNineTable()">ذخیره جلسه</button>
    <script>
      window.currentClient = { id: 'trainee-A' };
      window.currentWorkoutPlanId = 'plan-A';
      window.__mockRows = ${JSON.stringify(seedRows)};
      window.__mockId = window.__mockRows.length;
      window.__alerts = [];
      window.__mockDelayNextPost = false;
      window.alert = message => window.__alerts.push(String(message));
      window.saveWorkoutNineTable = async () => {};
      window.loadWorkoutForClient = async () => {};
      window.sbGet = async path => {
        if (path.startsWith('/exercises')) {
          return [{id:'bench',name:'پرس سینه'},{id:'squat',name:'اسکوات'}];
        }
        if (!path.startsWith('/trainee_workout_exercises')) return [];
        const readFilter = key => {
          const match = path.match(new RegExp(key + '=eq\\.([^&]+)'));
          return match ? decodeURIComponent(match[1]) : null;
        };
        const plan = readFilter('workout_plan_id');
        const day = readFilter('training_day');
        return window.__mockRows.filter(row =>
          (!plan || String(row.workout_plan_id) === plan) &&
          (!day || String(row.training_day || '') === day)
        ).map(row => ({...row}));
      };
      window.sbWrite = async (path, method, payload) => {
        if (method === 'POST') {
          if (window.__mockDelayNextPost) {
            window.__mockDelayNextPost = false;
            await new Promise(resolve => setTimeout(resolve, 180));
          }
          const items = Array.isArray(payload) ? payload : [payload];
          const inserted = items.map(item => ({...item, id:'mock-' + (++window.__mockId)}));
          window.__mockRows.push(...inserted);
          return inserted.map(row => ({...row}));
        }
        const idMatch = path.match(/id=eq\\.([^&]+)/);
        const id = idMatch ? decodeURIComponent(idMatch[1]) : null;
        if (method === 'PATCH') {
          const target = window.__mockRows.find(row => String(row.id) === id);
          if (target) Object.assign(target, payload);
          return target ? [{...target}] : [];
        }
        if (method === 'DELETE') {
          window.__mockRows = window.__mockRows.filter(row => String(row.id) !== id);
          return [];
        }
        throw new Error('Unexpected mock write: ' + method + ' ' + path);
      };
    </script>
    <script>${planner}</script>
  </body></html>`;
}

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

async function setFirstRow(page, exercise, sets, reps, rest) {
  const row = page.locator('#workoutNineTable tbody tr').first();
  await row.locator('.w9-exercise').selectOption(exercise);
  await row.locator('.w9-sets').fill(String(sets));
  await row.locator('.w9-reps').fill(String(reps));
  await row.locator('.w9-rest').fill(String(rest));
}

async function readFirstRow(page) {
  const row = page.locator('#workoutNineTable tbody tr').first();
  return {
    exercise: await row.locator('.w9-exercise').inputValue(),
    sets: await row.locator('.w9-sets').inputValue(),
    reps: await row.locator('.w9-reps').inputValue(),
    rest: await row.locator('.w9-rest').inputValue()
  };
}

(async () => {
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage();
    page.on('pageerror', error => { throw error; });
    await page.setContent(fixture());
    await page.waitForFunction(() => window.__sehSixSessionSaveWrapped === true);

    // Save session 1, then session 2, using a mocked PostgREST store.
    await setFirstRow(page, 'bench', 4, 12, 90);
    await page.locator('#sehAddSessionMovementsBtn').click();
    await page.waitForFunction(() => window.__mockRows.length === 1);

    await page.locator('[data-session-index="1"]').click();
    await setFirstRow(page, 'squat', 5, 8, 120);
    await page.locator('#sehAddSessionMovementsBtn').click();
    await page.waitForFunction(() => window.__mockRows.length === 2);

    const saved = await page.evaluate(() => window.__mockRows);
    assert(saved.some(row => row.training_day === 'جلسه اول' && row.exercise_id === 'bench' && row.sets === 4 && row.reps === '12' && row.rest_seconds === 90), 'Session 1 row was not persisted exactly');
    assert(saved.some(row => row.training_day === 'جلسه دوم' && row.exercise_id === 'squat' && row.sets === 5 && row.reps === '8' && row.rest_seconds === 120), 'Session 2 row was not persisted exactly');

    // Switching tabs must restore each session's independent values.
    await page.locator('[data-session-index="0"]').click();
    let got = await readFirstRow(page);
    assert(got.exercise === 'bench' && got.sets === '4' && got.reps === '12' && got.rest === '90', 'Session 1 values changed after saving session 2: ' + JSON.stringify(got));
    await page.locator('[data-session-index="1"]').click();
    got = await readFirstRow(page);
    assert(got.exercise === 'squat' && got.sets === '5' && got.reps === '8' && got.rest === '120', 'Session 2 values did not restore: ' + JSON.stringify(got));

    // A fresh page instance simulates a reload; persisted rows are rehydrated from the mock DB.
    const reloaded = await browser.newPage();
    reloaded.on('pageerror', error => { throw error; });
    await reloaded.setContent(fixture(saved));
    await reloaded.waitForFunction(() => window.__sehSixSessionSaveWrapped === true);
    await reloaded.evaluate(() => window.loadWorkoutForClient());
    got = await readFirstRow(reloaded);
    assert(got.exercise === 'bench' && got.sets === '4' && got.reps === '12' && got.rest === '90', 'Session 1 did not survive a full page reload: ' + JSON.stringify(got));
    await reloaded.locator('[data-session-index="1"]').click();
    got = await readFirstRow(reloaded);
    assert(got.exercise === 'squat' && got.sets === '5' && got.reps === '8' && got.rest === '120', 'Session 2 did not survive a full page reload: ' + JSON.stringify(got));

    // Switching to another trainee and plan must not leak the previous trainee's movements.
    await reloaded.evaluate(async () => {
      window.currentClient = { id: 'trainee-B' };
      window.currentWorkoutPlanId = 'plan-B';
      await window.loadWorkoutForClient();
    });
    got = await readFirstRow(reloaded);
    assert(got.exercise === '' && got.sets === '3' && got.reps === '10' && got.rest === '60', 'Trainee B inherited trainee A workout values: ' + JSON.stringify(got));

    // Return to trainee A: database-backed values must still be present.
    await reloaded.evaluate(async () => {
      window.currentClient = { id: 'trainee-A' };
      window.currentWorkoutPlanId = 'plan-A';
      await window.loadWorkoutForClient();
    });
    got = await readFirstRow(reloaded);
    assert(got.exercise === 'bench' && got.sets === '4' && got.reps === '12' && got.rest === '90', 'Trainee A data was lost after switching away and back: ' + JSON.stringify(got));

    // Two rapid save calls while the first request is pending must create only one row.
    await reloaded.locator('[data-session-index="2"]').click();
    await setFirstRow(reloaded, 'bench', 3, 10, 60);
    const before = await reloaded.evaluate(() => window.__mockRows.length);
    await reloaded.evaluate(async () => {
      window.__mockDelayNextPost = true;
      await Promise.all([window.saveWorkoutNineTable(), window.saveWorkoutNineTable()]);
    });
    const afterRows = await reloaded.evaluate(() => window.__mockRows);
    assert(afterRows.length === before + 1, 'Rapid double-save created duplicate rows: ' + afterRows.length + ' vs ' + before);
    assert(afterRows.filter(row => row.training_day === 'جلسه سوم').length === 1, 'Session 3 was duplicated after rapid save');

    console.log('PASS: session 1/2 persistence, tab isolation, reload hydration, trainee isolation, and rapid double-save guard.');
  } finally {
    await browser.close();
  }
})().catch(error => {
  console.error(error && error.stack ? error.stack : String(error));
  process.exit(1);
});
