const fs = require('node:fs');
const { chromium } = require('playwright');
const html = fs.readFileSync('index.html', 'utf8');
const start = html.indexOf('<script id="seh-six-session-workout-planner">');
const end = html.indexOf('</script>', start);
const match = start >= 0 && end > start ? [null, html.slice(start + '<script id="seh-six-session-workout-planner">'.length, end)] : null;
if (!match) throw new Error('Six-session planner script not found in index.html');
const planner = match[1];
const rows = Array.from({length:9},(_,i)=>`<tr data-row="${i+1}">
<td><select class="w9-exercise"><option value="">انتخاب حرکت</option><option value="bench">پرس سینه</option></select><div class="w9-movement-checklist" hidden></div><div class="w9-movement-hint" hidden></div></td>
<td><select class="w9-system"><option value="normal">عادی</option></select></td>
<td><input class="w9-sets" value="3"></td><td><input class="w9-reps" value="10"></td><td><input class="w9-rest" value="60"></td>
</tr>`).join('');
(async()=>{
 const browser=await chromium.launch({headless:true});
 try {
  const page=await browser.newPage();
  page.on('pageerror',e=>console.error('BROWSER_PAGE_ERROR',e.stack||e.message));
  page.on('console',m=>{if(m.type()==='error')console.error('BROWSER_CONSOLE_ERROR',m.text());});
  await page.setContent(`<!doctype html><html><body><div class="workout-nine-table-wrap"><table id="workoutNineTable"><tbody>${rows}</tbody></table></div><button id="sehAddSessionMovementsBtn"></button><script>
   window.currentClient={id:'fixture-trainee'};
   window.currentWorkoutPlanId='fixture-plan';
   window.sbGet=async()=>[];
   window.sbWrite=async()=>[];
   window.loadWorkoutForClient=async()=>{};
  </script><script>${planner}</script></body></html>`);
  await page.waitForSelector('#sehWorkoutSessionCards button[data-session-index="1"]');
  const row=page.locator('#workoutNineTable tbody tr').first();
  await row.locator('.w9-exercise').selectOption('bench');
  await row.locator('.w9-sets').fill('4');
  await row.locator('.w9-reps').fill('15');
  await row.locator('.w9-rest').fill('90');
  await row.locator('.w9-reps').dispatchEvent('input');

  // Reproduce the reported Android touch-picker mismatch: the visible choice
  // says 16 while the hidden source input still says 10 (no change event fired).
  const visibleChoice=await row.locator('.w9-reps').evaluate(input=>{
   const select=document.createElement('select');
   select.className='seh-touch-choice-select';
   select.setAttribute('aria-label','انتخاب تعداد تکرار');
   for(const value of ['10','16']){const option=document.createElement('option');option.value=value;option.textContent=value;select.appendChild(option);}
   input.value='10';
   input.insertAdjacentElement('afterend',select);
   select.value='16';
   return {source:input.value,visible:select.value};
  });
  if(visibleChoice.source!=='10'||visibleChoice.visible!=='16') throw new Error('Touch-picker mismatch fixture was not created');
  await page.locator('[data-session-index="1"]').click();
  await page.locator('[data-session-index="0"]').click();
  const restoredTouchValue=await page.locator('#workoutNineTable tbody tr').first().locator('.w9-reps').inputValue();
  if(restoredTouchValue!=='16') throw new Error('Visible touch choice 16 was not captured; restored '+restoredTouchValue);
  // Restore the original baseline so the independent-draft assertion below remains valid.
  await page.locator('#workoutNineTable tbody tr').first().locator('.w9-reps').evaluate(input=>{input.value='15';input.dispatchEvent(new Event('input',{bubbles:true}));const choice=input.parentElement.querySelector('.seh-touch-choice-select');if(choice)choice.value='15';});
  await page.locator('[data-session-index="1"]').click();
  const empty=page.locator('#workoutNineTable tbody tr').first();
  for (const [field,expected] of [['.w9-sets','3'],['.w9-reps','10'],['.w9-rest','60']]) {
   const value=await empty.locator(field).inputValue();
   if(value!==expected) throw new Error('Session 2 default failed '+field+': '+value);
  }
  await empty.locator('.w9-reps').fill('8');
  await page.locator('[data-session-index="2"]').click();
  if(await page.locator('#workoutNineTable tbody tr').first().locator('.w9-reps').inputValue()!=='10') throw new Error('Blank-row edit leaked into session 3');
  await page.locator('[data-session-index="0"]').click();
  const restored=page.locator('#workoutNineTable tbody tr').first();
  const got={exercise:await restored.locator('.w9-exercise').inputValue(),sets:await restored.locator('.w9-sets').inputValue(),reps:await restored.locator('.w9-reps').inputValue(),rest:await restored.locator('.w9-rest').inputValue()};
  if(got.exercise!=='bench'||got.sets!=='4'||got.reps!=='15'||got.rest!=='90') throw new Error('Session 1 draft did not restore: '+JSON.stringify(got));
  console.log('PASS: session-specific movement values restore; empty rows default to 3/10/60; blank edits do not leak across sessions.');
 } finally { await browser.close(); }
})().catch(e=>{const detail=e&&e.stack?e.stack:String(e);console.error(detail);fs.writeFileSync('planner-e2e-error.txt',detail);process.exit(1);});
