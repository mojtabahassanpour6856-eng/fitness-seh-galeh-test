import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const html = readFileSync(new URL('../index.html', import.meta.url), 'utf8');
const bundle = readFileSync(new URL('../auth-v2/dist/assets/auth-v2.js', import.meta.url), 'utf8');

test('Auth V2 coach bridge delegates its isolated button to the real coach login handler', () => {
  assert.ok(bundle.includes('seh-auth-v2-legacy-bridge'));
  assert.ok(html.includes("target.closest('#seh-auth-v2-legacy-bridge #coachLoginBox button')"));
  assert.ok(html.includes("if(typeof window.loginApp==='function')window.loginApp()"));
});

test('coach login reports success through the event Auth V2 is awaiting', () => {
  assert.ok(bundle.includes('seh:coach-login-complete'));
  assert.ok(html.includes("window.dispatchEvent(new CustomEvent('seh:coach-login-complete'"));
  assert.ok(html.includes("diagnostics.stage='complete'"));
});

test('coach login reports actionable errors instead of waiting for the Auth V2 timeout', () => {
  assert.ok(html.includes("diagnostics.stage='error';diagnostics.lastError=message"));
  assert.ok(bundle.includes('o?.stage===`error`&&r(Error(o.lastError||')));
});
