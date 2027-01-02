import test from 'node:test';
import assert from 'node:assert/strict';
import { createNavigation } from '../site/js/navigation.js';

test('with no test in progress, a link opens at once', () => {
  const opened = [];
  createNavigation().go(() => opened.push('home'));
  assert.deepEqual(opened, ['home']);
});

test('during a test nothing opens until the student agrees, and then only once asked', () => {
  const nav = createNavigation();
  const opened = [];
  const asked = [];
  nav.hold((leave) => asked.push(leave));
  nav.go(() => opened.push('home'));
  nav.go(() => opened.push('readiness')); // continued the first time, so it must ask again
  assert.deepEqual([opened, asked.length], [[], 2]);
  asked[1]();
  nav.go(() => opened.push('mistakes'));
  assert.deepEqual([opened, asked.length], [['readiness', 'mistakes'], 2]);
});

test('a page that loads slowly gives way to one opened after it', () => {
  const nav = createNavigation();
  const slow = nav.claim();
  assert.equal(slow(), true);
  const later = nav.claim();
  assert.deepEqual([slow(), later()], [false, true]);
});
