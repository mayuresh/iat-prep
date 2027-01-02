import test from 'node:test';
import assert from 'node:assert/strict';
import {
  withNote, mergeNotes, hasNewerNotes, reasonsFor, taggingProgress, studyList, examHabits, flaggedQuestions,
} from '../site/js/notes.js';

// test(5, 'S a+ b- c0'): at time 5, topic S: a right, b wrong, c blank
const taken = (time, text, reasons = {}) => {
  const [section, ...results] = text.split(' ');
  const attempt = {
    id: `t${time}`, title: `T${time}`, submittedAt: time,
    answers: results.map((r) => ({ questionId: r[0], section, outcome: { '+': 'correct', '-': 'wrong', 0: 'unattempted' }[r[1]] })),
  };
  return Object.entries(reasons).reduce((a, [q, reason]) => withNote(a, q, { reason }, time), attempt);
};

test('a reason and a flag on one question are kept together, and the original is not changed', () => {
  const before = taken(1, 'S a-');
  const after = withNote(withNote(before, 'a', { reason: 'slip' }, 10), 'a', { flag: 'typo' }, 10);
  assert.deepEqual(after.notes.a, { reason: 'slip', flag: 'typo', at: 11 });
  assert.equal(before.notes, undefined);
});

test('only wrong and blank answers ask for a reason', () => {
  assert.equal(reasonsFor('wrong').length, 5);
  assert.deepEqual(reasonsFor('unattempted'), ['concept', 'time']);
  assert.deepEqual([reasonsFor('correct'), reasonsFor('dropped')], [[], []]);
  assert.deepEqual(taggingProgress(taken(1, 'S a- b- c0 d+', { a: 'slip', c: 'time' })), { needed: 2, done: 1 });
});

test('notes from two devices: the later one on each question wins, including a cleared one', () => {
  const base = taken(1, 'S a- b-');
  const one = withNote(withNote(base, 'a', { reason: 'slip' }, 10), 'b', { reason: 'guess' }, 10);
  const two = withNote(one, 'a', { reason: null }, 20);
  for (const merged of [mergeNotes(one, two), mergeNotes(two, one)]) {
    assert.deepEqual([merged.notes.a.reason, merged.notes.b.reason], [null, 'guess']);
  }
  assert.deepEqual([hasNewerNotes(two, one), hasNewerNotes(one, two), hasNewerNotes(one, base), hasNewerNotes(base, one)], [true, false, true, false]);
});

test('study list: concept gaps only, biggest topic first', () => {
  const list = studyList([taken(1, 'S a- b- c0', { a: 'concept', b: 'slip' }), taken(2, 'T d- e0', { d: 'concept', e: 'concept' })]);
  assert.deepEqual(list.map((t) => [t.section, t.gaps]), [['T', 2], ['S', 1]]);
});

test('a gap closes after the same question, or 3 on the topic, are right later', () => {
  const gap = taken(5, 'S a-', { a: 'concept' });
  const open = (...later) => studyList([gap, ...later]).length;
  assert.equal(open(), 1);
  assert.equal(open(taken(6, 'S a+')), 0);
  assert.equal(open(taken(6, 'S b+ c+')), 1);
  assert.equal(open(taken(6, 'S b+ c+ d+')), 0);
  assert.equal(open(taken(4, 'S a+ b+ c+ d+')), 1, 'earlier right answers do not count');
  assert.equal(open(taken(6, 'T b+ c+ d+')), 1, 'nor do other topics');
  assert.equal(studyList([gap, taken(7, 'S a-', { a: 'concept' })])[0].gaps, 1, 'same question twice is one gap');
});

test('exam habits count wrong answers by reason, and the untagged ones', () => {
  const old = taken(1, 'S a- b-', { a: 'guess', b: 'guess' });
  const recent = [2, 3, 4, 5, 6].map((t) => taken(t, 'S a- b- c0', { a: 'slip', c: 'time' }));
  const { rows, wrong, untagged } = examHabits([old, ...recent]);
  const row = (reason) => rows.find((r) => r.reason === reason);
  assert.deepEqual(rows[0], { reason: 'slip', recent: 5, all: 5 });
  assert.deepEqual(row('guess'), { reason: 'guess', recent: 0, all: 2 });
  assert.equal(row('time').all, 0, 'blank answers are not wrong answers');
  assert.deepEqual([wrong, untagged], [12, 5]);
});

test('flagged questions: listed once with the latest comment, gone when the flag is removed', () => {
  const flag = (time, comment, at) => withNote(taken(time, 'S a- b+'), 'a', { flag: comment }, at);
  assert.deepEqual(flaggedQuestions([flag(1, 'x', 10), flag(2, '', 20)]).map((f) => [f.questionId, f.comment]), [['a', '']]);
  assert.deepEqual(flaggedQuestions([withNote(flag(1, 'x', 10), 'a', { flag: null }, 30)]), []);
  assert.deepEqual(flaggedQuestions([taken(1, 'S a-', { a: 'slip' })]), []);
});
