import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

const source = await readFile(new URL('../../index.html', import.meta.url), 'utf8');

function functionBody(marker, endMarker) {
  const start = source.indexOf(marker);
  assert.notEqual(start, -1, `source marker not found: ${marker}`);
  const end = source.indexOf(endMarker, start);
  assert.notEqual(end, -1, `end marker not found: ${endMarker}`);
  return source.slice(start, end);
}

const progress = functionBody('window.saveProgress=async function(){', '\n  };');
const receiptReview = functionBody('window.reviewPaymentReceipt=async function(id,decision){', '\n };');

test('manual progress writes use the atomic owner-validated RPC', () => {
  assert.match(progress, /\.rpc\s*\(\s*['"]record_trainee_progress['"]/,
    'saveProgress must call record_trainee_progress');
  assert.doesNotMatch(progress, /sbWrite\s*\(\s*['"]\/(?:weight_logs|body_analyses)/,
    'saveProgress must not write either progress table directly');
  assert.doesNotMatch(progress, /MANUAL_PROGRESS_ENTRY/,
    'the client must not authorize progress by forging a notes marker');
});

test('receipt approval is one atomic, idempotent server operation', () => {
  assert.match(receiptReview, /\.rpc\s*\(\s*['"]review_trainee_payment_receipt['"]/,
    'receipt review must call the server-side atomic review RPC');
  assert.doesNotMatch(receiptReview, /\.from\s*\(\s*['"]trainee_payments['"]\s*\)\s*\.insert/,
    'the browser must not insert a payment as a separate step');
  assert.doesNotMatch(receiptReview, /\.from\s*\(\s*['"]trainee_memberships['"]\s*\)\s*\.update/,
    'the browser must not update membership as a separate step');
  assert.doesNotMatch(receiptReview, /\.from\s*\(\s*['"]trainee_payment_receipts['"]\s*\)\s*\.update/,
    'the browser must not approve/reject the receipt in a separate step');
});

test('receipt review retains a selected-trainee context check', () => {
  assert.match(receiptReview, /currentClient/,
    'review flow must retain a selected-trainee context check');
});
