import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const script = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..',
  'skills/job-application-autopilot/scripts/applog.py');
const run = (...args) => {
  const r = spawnSync('python3', [script, ...args], { encoding: 'utf8' });
  return { code: r.status, out: r.stdout + r.stderr };
};
const tmp = (t) => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'applog-'));
  t.after(() => fs.rmSync(d, { recursive: true, force: true }));
  return d;
};
const job = ['--company', 'Acme Ltd', '--role', 'Account Executive'];

test('single-folder workspace still works', (t) => {
  const d = tmp(t);
  assert.equal(run('init', d).code, 0);
  assert.equal(run('add', '--log', d, ...job).code, 0);
  assert.equal(run('check', '--log', d, ...job).code, 1);
  assert.ok(fs.existsSync(path.join(d, 'applications/application-log.md')));
});

test('duplicates are caught across profiles of one person, not across people', (t) => {
  const d = tmp(t);
  run('init', d, '--profile', 'Sales', '--person', 'Sam Lee', '--profession', 'Sales');
  run('init', d, '--profile', 'marketing', '--person', 'sam lee', '--profession', 'Marketing');
  run('init', d, '--profile', 'nurse', '--person', 'Ana Diaz', '--profession', 'Nursing');
  assert.equal(run('add', '--log', d, '--profile', 'sales', ...job).code, 0);
  const same = run('check', '--log', d, '--profile', 'marketing', ...job);
  assert.equal(same.code, 1);
  assert.match(same.out, /profile sales/);
  assert.equal(run('add', '--log', d, '--profile', 'marketing', ...job).code, 1);
  assert.equal(run('check', '--log', d, '--profile', 'nurse', ...job).code, 0);
  assert.match(run('profiles', d).out, /nurse.*Ana Diaz.*Nursing/);
});

test('an ambiguous or unknown profile is refused, not guessed', (t) => {
  const d = tmp(t);
  run('init', d, '--profile', 'sales', '--person', 'Sam');
  assert.equal(run('add', '--log', d, ...job).code, 0); // only one: unambiguous
  run('init', d, '--profile', 'marketing', '--person', 'Sam');
  const r = run('add', '--log', d, ...job);
  assert.equal(r.code, 2);
  assert.match(r.out, /--profile/);
  assert.equal(run('add', '--log', d, '--profile', 'typo', ...job).code, 2);
  assert.ok(!fs.existsSync(path.join(d, 'applications')));
});

test('ready blocks until the profile is filled in and confirmed', (t) => {
  const d = tmp(t);
  run('init', d, '--profile', 'sales', '--person', 'Sam Lee', '--profession', 'Sales');
  const before = run('ready', d);
  assert.equal(before.code, 1);
  assert.match(before.out, /not confirmed/);
  assert.match(before.out, /Target titles/);

  const ws = path.join(d, 'profiles/sales');
  const fill = (file, values) => {
    let s = fs.readFileSync(path.join(ws, file), 'utf8');
    for (const [k, v] of Object.entries(values)) {
      assert.ok(s.includes(`- ${k}:`), `${file} has a "${k}" field`);
      s = s.replace(new RegExp(`^- ${k}:.*$`, 'm'), `- ${k}: ${v}`);
    }
    fs.writeFileSync(path.join(ws, file), s);
  };
  fill('master.md', { 'Name on documents': 'Sam Lee', 'Email for applications': 'sam@example.com' });
  fill('answers.md', {
    'Target titles': 'Account Executive', 'Target countries / cities / remote': 'Remote',
    'Needs visa sponsorship': 'No', Autonomy: 'autonomous'
  });
  assert.equal(run('ready', d).code, 1);
  const m = path.join(ws, 'master.md');
  fs.writeFileSync(m, fs.readFileSync(m, 'utf8').replace(/^Status:.*$/m, 'Status: CONFIRMED by candidate on 2026-01-05'));
  const after = run('ready', d);
  assert.equal(after.code, 0, after.out);
});

test('init never overwrites an existing profile', (t) => {
  const d = tmp(t);
  run('init', d, '--profile', 'sales', '--person', 'Sam', '--profession', 'Sales');
  const m = path.join(d, 'profiles/sales/master.md');
  fs.writeFileSync(m, 'mine');
  run('init', d, '--profile', 'sales');
  assert.equal(fs.readFileSync(m, 'utf8'), 'mine');
  assert.match(run('profiles', d).out, /Sam.*Sales/);
});
