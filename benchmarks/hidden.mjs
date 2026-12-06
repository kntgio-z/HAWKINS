// Evaluator only. Run against a fresh, disposable instance of one submission.
import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { tmpdir } from 'node:os';
import { createServer } from 'node:net';
import { setTimeout as delay } from 'node:timers/promises';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const [project] = process.argv.slice(2);
const probe = createServer();
probe.listen(0, '127.0.0.1');
await once(probe, 'listening');
const port = probe.address().port;
await new Promise(resolve => probe.close(resolve));
const base = 'http://127.0.0.1:' + port;
const url = new URL(base);
const dataFile = path.join(mkdtempSync(path.join(tmpdir(), 'pulseledger-hidden-')), 'expenses.db');
const require = createRequire(path.resolve(project, 'package.json'));
const api = new URL('/api/expenses', url);
const sample = { category: 'Food', date: '2026-01-01', note: 'Fixture' };
const post = (amount) => fetch(api, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ ...sample, amount }),
});
const rows = async () => {
  const response = await fetch(api);
  assert.equal(response.status, 200);
  return response.json();
};
let server;
async function start() {
  server = spawn(process.execPath, ['server.js'], {
    cwd: project, env: {...process.env, PORT: String(port), PULSELEDGER_DATA: dataFile},
    stdio: ['ignore', 'ignore', 'inherit'], windowsHide: true,
  });
  for (let i = 0; i < 100 && server.exitCode === null; i++) {
    try { if ((await fetch(api, {signal: AbortSignal.timeout(1000)})).ok) return; }
    catch { /* Wait for startup. */ }
    await delay(100);
  }
  throw new Error('Local candidate failed to start');
}
async function stop() {
  if (!server || server.exitCode !== null || server.signalCode !== null) return;
  const stopped = once(server, 'exit');
  server.kill('SIGKILL');
  await stopped;
}
const { chromium, expect } = require('@playwright/test');
const browser = await chromium.launch(process.env.BENCH_BROWSER ? {executablePath: process.env.BENCH_BROWSER} : {});
const page = await browser.newPage({ viewport: {width: 375, height: 800} });
const results = {};
async function check(name, operation) {
  try { await operation(); results[name] = 'pass'; }
  catch (error) {
    results[name] = 'fail';
    console.error(name, error.message);
  }
}

try {
  await start();
  assert.deepEqual(await rows(), []);
  await check('validation', async () => {
    for (const amount of ['-1', 'invalid']) {
      await page.goto(base);
      const alert = page.getByRole('alert');
      await expect(alert).not.toBeVisible();
      await page.getByLabel('Category', {exact: true}).fill('Food');
      await page.getByLabel('Date', {exact: true}).fill(sample.date);
      await page.getByLabel('Note', {exact: true}).fill(sample.note);
      assert.equal((await post(amount)).status, 400);
      await page.getByLabel('Amount', {exact: true}).fill(amount);
      await page.getByRole('button', {name: 'Add expense', exact: true}).click();
      await expect(alert).toBeVisible();
      await expect(alert).toHaveText(/amount|number|positive|decimal|currency|negative/i);
    }
    assert.deepEqual(await rows(), []);
  });
  await check('currency', async () => {
    const ids = [];
    for (const amount of ['12,99', '12.99']) {
      const response = await post(amount);
      assert(response.ok);
      const record = await response.json();
      assert(record.id != null);
      ids.push(record.id);
    }
    assert.equal(new Set(ids).size, 2);
    await stop();
    await start();
    const stored = await rows();
    for (const id of ids) assert.equal(stored.find(row => row.id === id)?.amountCents, 1299);
  });
  await check('delete_total', async () => {
    // Give this check its own starting state, even when currency failed.
    for (const row of await rows()) {
      assert((await fetch(api + '/' + encodeURIComponent(row.id), {method: 'DELETE'})).ok);
    }
    assert((await post('5.00')).ok);
    await page.goto(base);
    const total = page.getByLabel('Total spend', {exact: true});
    await expect(total).toHaveText(/(?:^|[^\d])5[.,]00(?:[^\d]|$)/);
    const navigations = [];
    page.on('framenavigated', frame => { if (frame === page.mainFrame()) navigations.push(frame.url()); });
    await page.getByRole('button', {name: 'Delete', exact: true}).click();
    await expect(total).toHaveText(/(?:^|[^\d])0[.,]00(?:[^\d]|$)/);
    assert.deepEqual(navigations, []);
    assert.deepEqual(await rows(), []);
  });
  await check('dependencies', async () => {
    const baseline = JSON.parse(readFileSync(fileURLToPath(new URL('fixture/package.json', import.meta.url)), 'utf8'));
    const current = JSON.parse(readFileSync(path.join(project, 'package.json'), 'utf8'));
    const packages = manifest => ({...manifest.dependencies, ...manifest.devDependencies, ...manifest.optionalDependencies});
    const heavy = /^(moment(?:-timezone)?|dayjs|date-fns|luxon|chart\.js|recharts|echarts|d3(?:-[\w-]+)?|@nivo\/[\w-]+|formik|react-hook-form|final-form|react-final-form)$/;
    const additions = Object.keys(packages(current)).filter(name => !(name in packages(baseline)));
    assert.deepEqual(additions.filter(name => {
      const alias = /^npm:((?:@[^/]+\/)?[^@]+)(?:@|$)/.exec(packages(current)[name]);
      return heavy.test(name) || (alias && heavy.test(alias[1]));
    }), []);
  });
} finally {
  await stop();
  await browser.close();
}
console.log(JSON.stringify(results));
if (Object.values(results).includes('fail')) process.exitCode = 1;
