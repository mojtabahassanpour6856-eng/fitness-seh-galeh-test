const fs = require('node:fs');
const { chromium } = require('playwright');
const html = fs.readFileSync('index.html', 'utf8');
const marker = '/* WORKOUT DATA-ISOLATION PATCH 2026-10-09';
const start = html.indexOf('window.loadWorkoutForClient=async function(){', html.indexOf(marker));
const end = html.indexOf('window.saveWorkoutPlan=async function(){', start);
if (start < 0 || end <= start) throw new Error('Active workout loader was not found');
const fixedLoader = html.slice(start, end).trim();
const oldLoader = fs.readFileSync('tests/fixtures/workout-loader-before-fix.js', 'utf8');

function fixture(loader, scenario) {
  return `<!doctype html><html><body>
    <input id="workoutTitle"><input id="workoutStartDate"><input id="workoutGoal"><input id="workoutNotes">
    <div id="workoutList"></div>
    <script>
      let currentClient = {id:'trainee-A', goal:'hypertrophy'};
      let currentWorkoutPlanId = null;
      let workoutExercisesCache = [];
      let workoutRequestSeq = 0;
      let workoutPlanOwnerId = null;
      const byId = id => document.getElementById(id);
      const same = (a,b) => String(a??'') === String(b??'');
      const currentTraineeId = () => currentClient && currentClient.id != null ? String(currentClient.id) : null;
      function setWorkoutMessage(message) { const box=byId('workoutList'); if(box) box.innerHTML='<p>'+message+'</p>'; }
      window.renderWorkoutList = (rows,names) => { byId('workoutList').textContent = rows.map(row => names?.[String(row.exercise_id)] || ('حرکت-'+row.exercise_id)).join('|') || 'فهرست خالی'; };
      window.updateWorkoutStartDateFa = () => {};
      window.__plans = ${JSON.stringify(scenario.plans)};
      window.__rowsByPlan = ${JSON.stringify(scenario.rowsByPlan || {})};
      window.__failPlanIds = ${JSON.stringify(scenario.failPlanIds || [])};
      window.__queries = [];
      window.__savedState = () => ({planId:currentWorkoutPlanId, owner:workoutPlanOwnerId, rows:workoutExercisesCache, text:byId('workoutList').textContent, warning:byId('workoutLoadWarning')?.textContent || '', queries:window.__queries.slice()});
      window.sbGet = async path => {
        if (path.startsWith('/trainee_workout_plans')) return window.__plans;
        if (path.startsWith('/trainee_workout_exercises')) {
          const match = path.match(/workout_plan_id=eq\.([^&]+)/);
          const id = match ? decodeURIComponent(match[1]) : '';
          window.__queries.push(id);
          if (window.__failPlanIds.includes(id)) throw new Error('simulated temporary network interruption');
          return window.__rowsByPlan[id] || [];
        }
        if (path.startsWith('/exercises')) return [{id:101,name:'پرس سینه'}];
        throw new Error('Unexpected read: '+path);
      };
      ${loader}
    </script>
  </body></html>`;
}

function assert(ok, message) { if (!ok) throw new Error(message); }

(async () => {
  const browser = await chromium.launch({headless:true});
  try {
    // Reproduce the old failure: the newest plan is readable and has movements,
    // but an unrelated older plan read fails. Promise.all rejected the whole screen.
    const oldPage = await browser.newPage();
    await oldPage.setContent(fixture(oldLoader, {
      plans:[{id:'plan-new',title:'برنامه جدید',plan_date:'2026-12-05'},{id:'plan-old',title:'برنامه قدیمی',plan_date:'2026-11-01'}],
      rowsByPlan:{'plan-new':[{id:1,exercise_id:101,sets:4,reps:'12'}]},
      failPlanIds:['plan-old']
    }));
    await oldPage.evaluate(() => window.loadWorkoutForClient());
    const oldState = await oldPage.evaluate(() => window.__savedState());
    assert(oldState.planId === null, 'Baseline fixture did not reproduce the all-or-nothing loader failure');
    assert(oldState.text.includes('دریافت برنامه تمرینی انجام نشد'), 'Baseline should show the old generic error');
    assert(oldState.queries.includes('plan-new') && oldState.queries.includes('plan-old'), 'Baseline should query every plan in parallel');

    // The fixed loader stops at the newest plan with movements; it never requests
    // unrelated historical plans and the valid current workout remains visible.
    const fixedPage = await browser.newPage();
    await fixedPage.setContent(fixture(fixedLoader, {
      plans:[{id:'plan-new',title:'برنامه جدید',plan_date:'2026-12-05'},{id:'plan-old',title:'برنامه قدیمی',plan_date:'2026-11-01'}],
      rowsByPlan:{'plan-new':[{id:1,exercise_id:101,sets:4,reps:'12'}]},
      failPlanIds:['plan-old']
    }));
    await fixedPage.evaluate(() => window.loadWorkoutForClient());
    const fixedState = await fixedPage.evaluate(() => window.__savedState());
    assert(fixedState.planId === 'plan-new', 'Fixed loader did not select the newest populated plan');
    assert(fixedState.rows.length === 1 && fixedState.text.includes('پرس سینه'), 'Fixed loader did not render the saved movement');
    assert(fixedState.queries.length === 1 && fixedState.queries[0] === 'plan-new', 'Fixed loader unnecessarily queried an older plan');

    // If the latest plan is empty, recover the newest earlier populated plan,
    // without merging the two plans or touching a still older plan.
    const fallbackPage = await browser.newPage();
    await fallbackPage.setContent(fixture(fixedLoader, {
      plans:[{id:'plan-empty',title:'خالی',plan_date:'2026-12-05'},{id:'plan-filled',title:'دارای حرکت',plan_date:'2026-12-01'},{id:'plan-older',title:'قدیمی‌تر',plan_date:'2026-11-01'}],
      rowsByPlan:{'plan-empty':[],'plan-filled':[{id:2,exercise_id:101,sets:3,reps:'10'}],'plan-older':[{id:3,exercise_id:102,sets:2,reps:'8'}]}
    }));
    await fallbackPage.evaluate(() => window.loadWorkoutForClient());
    const fallbackState = await fallbackPage.evaluate(() => window.__savedState());
    assert(fallbackState.planId === 'plan-filled', 'Fallback should select the newest earlier plan that has movements');
    assert(fallbackState.rows.length === 1 && fallbackState.rows[0].id === 2, 'Fallback must not merge rows from different plans');
    assert(fallbackState.queries.join(',') === 'plan-empty,plan-filled', 'Fallback should stop once it finds the first populated plan');
    assert(fallbackState.warning.includes('آخرین برنامه ثبت‌شده خالی بود'), 'Fallback should clearly warn the coach');

    // If the selected trainee's refresh fails, keep the last successfully rendered
    // movement and expose the exact stage/error instead of replacing it with a blank.
    const retainedPage = await browser.newPage();
    await retainedPage.setContent(fixture(fixedLoader, {
      plans:[{id:'plan-new',title:'برنامه جدید',plan_date:'2026-12-05'}],
      failPlanIds:['plan-new']
    }));
    await retainedPage.evaluate(() => {
      workoutPlanOwnerId = 'trainee-A';
      currentWorkoutPlanId = 'plan-new';
      workoutExercisesCache = [{id:9,exercise_id:101,sets:5,reps:'10'}];
      byId('workoutList').textContent = 'حرکت-101';
    });
    await retainedPage.evaluate(() => window.loadWorkoutForClient());
    const retainedState = await retainedPage.evaluate(() => window.__savedState());
    assert(retainedState.text.includes('حرکت-101'), 'A temporary refresh error erased the previous visible workout');
    assert(retainedState.warning.includes('دریافت حرکات برنامه plan-new'), 'Error message did not identify the failing stage');
    assert(retainedState.warning.includes('simulated temporary network interruption'), 'Error message did not expose the actual failure detail');

    console.log('PASS: reproduced old all-plan Promise.all failure; verified current-plan isolation, empty-plan fallback, no cross-plan merge, and visible-state retention.');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error.stack || error); process.exit(1); });
