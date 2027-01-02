import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createTopicMap } from '../site/js/topic-map.js';
import { readiness, mergeMarks, buildTopicTest, formatScore, levelOf } from '../site/js/readiness.js';

const map = createTopicMap(JSON.parse(readFileSync(new URL('../site/data/topic-map.json', import.meta.url), 'utf8')));
const CHAPTER = 'math-11-04'; // Introduction, then 4 topics: .2 to .5
const T = `${CHAPTER}.2`;
// attempt(time, 'math-11-04.2', 'a+ b- c0'): question a right, b wrong, c left blank
const attempt = (time, section, results) => ({
  submittedAt: time,
  answers: results.split(' ').map((r) => ({
    questionId: `${section}-${r[0]}`, section, outcome: { '+': 'correct', '-': 'wrong', 0: 'unattempted' }[r[1]],
  })),
});
const topic = (attempts, marks) => readiness(map, attempts, marks).chapters.get(CHAPTER).topics.find((t) => t.section.id === T);

test('starts at 0 of 106 chapters, and introductions and off-syllabus topics do not count', () => {
  const r = readiness(map, []);
  assert.deepEqual([r.score, r.outOf], [0, 106]);
  assert.equal(r.chapters.get(CHAPTER).total, 4);
  const ids = map.allChapters().flatMap((c) => map.topicsOf(c.id));
  assert.ok(ids.every((s) => s.inSyllabus && !/Introduction$/.test(s.title)));
  assert.ok([...r.chapters.values()].every((c) => c.total > 0), 'every chapter can be completed');
});

test('1 of 4 topics complete gives 0.25', () => {
  const r = readiness(map, [attempt(1, T, 'a+ b+ c+')]);
  assert.equal(r.score, 0.25);
  assert.equal(r.chapters.get(CHAPTER).state, 'started');
  const all = ['2', '3', '4', '5'].map((n) => attempt(1, `${CHAPTER}.${n}`, 'a+ b+ c+'));
  assert.deepEqual([readiness(map, all).score, readiness(map, all).chapters.get(CHAPTER).state], [1, 'complete']);
});

test('a topic needs 3 different questions right, and blanks do not matter', () => {
  assert.equal(topic([attempt(1, T, 'a+ b+ c0')]).state, 'started');
  assert.equal(topic([attempt(1, T, 'a+ b+'), attempt(2, T, 'a+')]).state, 'started');
  assert.equal(topic([attempt(1, T, 'a+ b+'), attempt(2, T, 'c+ d0')]).state, 'complete');
  assert.equal(topic([attempt(1, T, 'a0')]).state, 'new');
});

test('the latest answer to a question counts, so a topic can be won back and lost', () => {
  const first = attempt(1, T, 'a+ b+ c-');
  assert.equal(topic([first]).state, 'started');
  assert.equal(topic([attempt(2, T, 'c+'), first]).state, 'complete', 'order of the list does not matter');
  assert.equal(topic([attempt(1, T, 'a+ b+ c+'), attempt(2, T, 'd-')]).state, 'complete', '3 of 4 is 75%');
  assert.equal(topic([attempt(1, T, 'a+ b+ c+'), attempt(2, T, 'd- e-')]).state, 'started', '3 of 5 is 60%');
});

test('marking a topic incomplete needs new right answers, and only affects that topic', () => {
  const other = `${CHAPTER}.3`;
  const attempts = [attempt(10, T, 'a+ b+ c+'), attempt(10, other, 'a+ b+ c+')];
  const marks = { [T]: 20 };
  assert.deepEqual(topic(attempts, marks), { section: topic([]).section, right: 0, answered: 0, state: 'new' });
  assert.equal(readiness(map, attempts, marks).score, 0.25);
  assert.equal(topic([...attempts, attempt(30, T, 'a+ b+ c+')], marks).state, 'complete');
});

test('questions about topics outside the NCERT section do not count', () => {
  const a = attempt(1, T, 'a+ b+ c+');
  a.answers.forEach((x) => { x.extra = true; });
  assert.equal(topic([a]).state, 'new');
});

test('marks from two devices keep the later time', () => {
  assert.deepEqual(mergeMarks({ a: 1, b: 5 }, { a: 3, c: 2 }), { a: 3, b: 5, c: 2 });
});

test('a topic test has 3 questions a topic, those not yet right first, and no past-paper questions', () => {
  const make = (id, extra) => ({ id: `${T}-${id}`, section: T, ...extra });
  const questions = [make('a'), make('b'), make('c'), make('d'), make('e'), make('p', { source: 'past' }), make('x', { extraTopic: 'x' }),
    { id: 'other', section: `${CHAPTER}.3` }];
  for (let i = 0; i < 10; i++) {
    const t = buildTopicTest(questions, [T], { attempts: [attempt(1, T, 'a+ b+ c-')], title: 't' });
    assert.deepEqual(t.questions.map((q) => q.id.slice(-1)).sort(), ['c', 'd', 'e']);
    assert.equal(t.durationSeconds, 540);
  }
  assert.throws(() => buildTopicTest(questions, ['nothing'], { attempts: [], title: 't' }), /no questions/);
});

test('the score never rounds up to complete', () => {
  assert.deepEqual([0, 0.25, 12.745, 105.999, 106].map(formatScore), ['0', '0.25', '12.74', '105.99', '106']);
});

test('a chapter is green only when at least one topic is complete', () => {
  const level = (...attempts) => levelOf(readiness(map, attempts).chapters.get(CHAPTER));
  const done = (n) => attempt(1, `${CHAPTER}.${n}`, 'a+ b+ c+');
  assert.deepEqual([level(), level(attempt(1, T, 'a+ b-')), level(done(2)), level(done(2), done(3), done(4)),
    level(done(2), done(3), done(4), done(5))], [0, 1, 2, 3, 4]);
  const css = readFileSync(new URL('../site/css/app.css', import.meta.url), 'utf8');
  const isGreen = [0, 1, 2, 3, 4].map((n) => {
    const hex = css.match(new RegExp(`\\.level-${n} \\{ background: #(\\w+)`))[1];
    const [r, g, b] = (hex.length === 3 ? [...hex].map((c) => c + c) : hex.match(/../g)).map((c) => parseInt(c, 16));
    return g > r && g > b;
  });
  assert.deepEqual(isGreen, [false, false, true, true, true]);
});
