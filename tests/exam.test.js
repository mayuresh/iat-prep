import test from 'node:test';
import assert from 'node:assert/strict';
import { scoreAnswers, outcomeOf } from '../site/js/scoring.js';
import { buildFullMock, buildCustomTest, fullMockShortfall, subjectOf } from '../site/js/test-builder.js';
import {
  createSession, goTo, choose, setMarked, statusOf, submit, remainingMs, isExpired,
} from '../site/js/exam-session.js';
import { parseContent } from '../site/js/content.js';

const makeBank = (chapters, each) => chapters.flatMap((c) =>
  Array.from({ length: each }, (_, i) => ({ id: `${c}-q${i}`, section: `${c}.1`, answer: 2 })));
const byId = (questions) => new Map(questions.map((q) => [q.id, q]));
const T0 = 1_000_000;

test('scoring: +4, -1 and 0, overall and per subject', () => {
  const score = scoreAnswers([
    { subject: 'phy', outcome: 'correct', seconds: 60 }, { subject: 'phy', outcome: 'wrong', seconds: 30 },
    { subject: 'bio', outcome: 'wrong' }, { subject: 'bio', outcome: 'unattempted' },
  ]);
  assert.equal(score.marks, 2);
  assert.equal(score.max, 16);
  assert.deepEqual(score.bySubject.phy, { marks: 3, max: 8, correct: 1, wrong: 1, unattempted: 0, seconds: 90 });
  assert.equal(score.bySubject.bio.marks, -1);
});

test('option index 0 counts as an answer, not as unattempted', () => {
  assert.equal(outcomeOf(0, 0), 'correct');
  assert.equal(outcomeOf(0, 1), 'wrong');
  assert.equal(outcomeOf(null, 0), 'unattempted');
});

test('full mock: 15 per subject, 240 marks, 180 minutes, no repeats', () => {
  const bank = makeBank(['bio-11-01', 'bio-12-01', 'chem-11-01', 'math-11-01', 'phy-11-01'], 20);
  const mock = buildFullMock(bank);
  assert.equal(new Set(mock.questions.map((q) => q.id)).size, 60);
  for (const s of ['bio', 'chem', 'math', 'phy']) {
    assert.equal(mock.questions.filter((q) => subjectOf(q) === s).length, 15, s);
  }
  assert.equal(mock.durationSeconds, 10800);
});

test('full mock is refused when a subject is short', () => {
  assert.throws(() => buildFullMock(makeBank(['bio-11-01', 'chem-11-01', 'math-11-01'], 15)), /phy/);
  assert.deepEqual(fullMockShortfall({ 'bio-11-01': 15, 'chem-11-01': 9, 'chem-12-01': 6, 'math-11-01': 15, 'phy-11-01': 14 }),
    [{ subject: 'phy', have: 14, need: 15 }]);
});

test('custom test: only chosen chapters, spread evenly, 3 minutes a question', () => {
  const bank = [...makeBank(['phy-11-01'], 50), ...makeBank(['phy-11-02', 'phy-11-03'], 5)];
  const t = buildCustomTest(bank, { chapters: ['phy-11-01', 'phy-11-02'], count: 8 });
  const from = (c) => t.questions.filter((q) => q.section.startsWith(c)).length;
  assert.deepEqual([from('phy-11-01'), from('phy-11-02'), from('phy-11-03')], [4, 4, 0]);
  assert.equal(t.durationSeconds, 8 * 180);
});

test('custom test prefers questions not seen before', () => {
  const bank = makeBank(['phy-11-01'], 6);
  const seen = { 'phy-11-01-q0': 1, 'phy-11-01-q1': 1, 'phy-11-01-q2': 2 };
  const t = buildCustomTest(bank, { chapters: ['phy-11-01'], count: 3, seen });
  assert.ok(t.questions.every((q) => !seen[q.id]));
});

function start(count = 3) {
  const questions = makeBank(['phy-11-01'], count);
  return { questions, session: createSession({ title: 't', questions, durationSeconds: 100 }, T0) };
}

test('options are shuffled but every option appears once', () => {
  const { session } = start(30);
  for (const item of session.items) assert.deepEqual([...item.order].sort(), [0, 1, 2, 3]);
  assert.ok(new Set(session.items.map((i) => i.order.join())).size > 1);
});

test('time is charged to the question on screen, and never past the deadline', () => {
  const { session, questions } = start();
  goTo(session, 1, T0 + 10_000);
  goTo(session, 0, T0 + 15_000);
  goTo(session, 2, T0 + 20_000);
  const attempt = submit(session, byId(questions), T0 + 500_000);
  assert.deepEqual(attempt.answers.map((a) => a.seconds), [15, 5, 80]);
  assert.equal(attempt.autoSubmitted, true);
  assert.equal(attempt.submittedAt, T0 + 100_000);
});

test('countdown reaches zero and answers are locked after it', () => {
  const { session } = start();
  assert.equal(remainingMs(session, T0 + 99_000), 1000);
  assert.equal(isExpired(session, T0 + 100_000), true);
  choose(session, 2, T0 + 100_000);
  assert.equal(session.items[0].chosen, null);
});

test('palette statuses', () => {
  const { session } = start();
  assert.deepEqual(session.items.map(statusOf), ['not-answered', 'not-visited', 'not-visited']);
  setMarked(session, true);
  assert.equal(statusOf(session.items[0]), 'marked');
  choose(session, 0, T0);
  assert.equal(statusOf(session.items[0]), 'answered-marked');
  setMarked(session, false);
  assert.equal(statusOf(session.items[0]), 'answered');
});

test('submit scores marked answers too, and a reloaded session gives the same result', () => {
  const { session, questions } = start();
  choose(session, 2, T0 + 1000);
  setMarked(session, true);
  goTo(session, 1, T0 + 2000);
  choose(session, 1, T0 + 3000);
  const reloaded = JSON.parse(JSON.stringify(session));
  const attempt = submit(session, byId(questions), T0 + 4000);
  assert.deepEqual(attempt.answers.map((a) => a.outcome), ['correct', 'wrong', 'unattempted']);
  assert.equal(attempt.score.marks, 3);
  assert.deepEqual(attempt.answers[1].order, session.items[1].order);
  assert.equal(attempt.autoSubmitted, false);
  assert.deepEqual(submit(reloaded, byId(questions), T0 + 4000), attempt);
});

test('question markup splits into text, maths and structures', () => {
  assert.deepEqual(parseContent('Take $x^2$ and [[smiles:C[NH3+]]] for \\$5'), [
    { type: 'text', value: 'Take ' }, { type: 'math', value: 'x^2' }, { type: 'text', value: ' and ' },
    { type: 'smiles', value: 'C[NH3+]' }, { type: 'text', value: ' for $5' },
  ]);
});
