import test from 'node:test';
import assert from 'node:assert/strict';
import * as storage from '../site/js/storage.js';

let data;
globalThis.localStorage = {
  getItem: (k) => data.get(k) ?? null, setItem: (k, v) => data.set(k, v), removeItem: (k) => data.delete(k),
};
const attempt = (id) => ({ id, answers: [{ questionId: `q-${id}` }] });
const withNotes = (id, notes) => ({ ...attempt(id), notes });
const ids = () => storage.loadAttempts().map((a) => a.id).sort();
const fakeCloud = (...attempts) => ({
  attempts, fetch: async () => [...attempts], upload: async (a) => { attempts.push(a); },
});
test.beforeEach(() => { data = new Map(); });

test('two people on one browser never see each other\'s tests', () => {
  storage.useAccount('ana');
  storage.saveAttempt(attempt('t1'));
  storage.saveSession({ id: 's' });
  storage.useAccount('ben');
  assert.deepEqual([ids(), storage.loadSession(), storage.seenCounts()], [[], null, {}]);
  storage.useAccount('ana');
  assert.deepEqual([ids(), storage.loadSession()], [['t1'], { id: 's' }]);
});

test('results from before sign-in go to the first person only', () => {
  data.set('iat.attempts', JSON.stringify([attempt('t1')]));
  storage.useAccount('ana');
  assert.deepEqual(ids(), ['t1']);
  storage.useAccount('ben');
  assert.deepEqual(ids(), []);
});

test('sync leaves every result in both places, without duplicates', async () => {
  storage.useAccount('ana');
  storage.saveAttempt(attempt('t1'));
  storage.saveAttempt(attempt('t2'));
  const cloud = fakeCloud(attempt('t2'), attempt('t3'));
  await storage.syncAttempts(cloud);
  await storage.syncAttempts(cloud);
  assert.deepEqual(ids(), ['t1', 't2', 't3']);
  assert.deepEqual(cloud.attempts.map((a) => a.id).sort(), ['t1', 't2', 't3']);
});

test('results stay on the device when the account cannot be reached', async () => {
  storage.useAccount('ana');
  storage.saveAttempt(attempt('t1'));
  await assert.rejects(storage.syncAttempts({ fetch: async () => { throw new Error('offline'); } }), /offline/);
  assert.deepEqual(ids(), ['t1']);
});

test('a sync that finishes after someone else signs in does not touch their results', async () => {
  storage.useAccount('ana');
  await storage.syncAttempts({ fetch: async () => { storage.useAccount('ben'); return [attempt('t1')]; } });
  assert.deepEqual(ids(), []);
});

test('sync carries notes both ways, and uploads only what changed', async () => {
  storage.useAccount('ana');
  storage.saveAttempt(withNotes('t1', { q: { reason: 'slip', flag: null, at: 5 } }));
  storage.saveAttempt(attempt('t2'));
  const uploads = [];
  const remote = [attempt('t1'), withNotes('t2', { q: { reason: 'guess', flag: null, at: 7 } })];
  await storage.syncAttempts({ fetch: async () => remote, upload: async (a) => { uploads.push([a.id, a.notes.q.reason]); } });
  assert.deepEqual(uploads, [['t1', 'slip']]);
  assert.deepEqual(storage.loadAttempts().map((a) => a.notes.q.reason), ['slip', 'guess']);
});
