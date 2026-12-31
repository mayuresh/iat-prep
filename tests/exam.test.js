import test from 'node:test';
import assert from 'node:assert/strict';
import { scoreAnswers, outcomeOf } from '../site/js/scoring.js';
import { buildFullMock, buildPastPaper, buildChosenPaper, shareOut, fullMockShortfall, subjectOf, chapterOf } from '../site/js/test-builder.js';
import {
  createSession, goTo, choose, setMarked, statusOf, submit, remainingMs, isExpired,
} from '../site/js/exam-session.js';
import { readPastPapers, paperYears, countByChapter, loadPastPapers } from '../site/js/past-papers.js';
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
  assert.deepEqual(score.bySubject.phy, { marks: 3, max: 8, correct: 1, wrong: 1, unattempted: 0, dropped: 0, seconds: 90 });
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

test('chosen paper: the exact number from each chapter, more than 15 a subject allowed', () => {
  const bank = makeBank(['phy-11-01', 'phy-11-02', 'bio-11-01', 'chem-11-01'], 40);
  const t = buildChosenPaper(bank, { 'phy-11-01': 30, 'phy-11-02': 5, 'bio-11-01': 25, 'chem-11-01': 0 });
  const from = (c) => t.questions.filter((q) => chapterOf(q) === c).length;
  assert.deepEqual([from('phy-11-01'), from('phy-11-02'), from('bio-11-01'), from('chem-11-01')], [30, 5, 25, 0]);
  assert.equal(new Set(t.questions.map((q) => q.id)).size, 60);
  assert.equal(t.durationSeconds, 10800);
  assert.equal(subjectOf(t.questions[0]), 'bio', 'subjects stay together, in exam order');
  assert.throws(() => buildChosenPaper(bank, { 'phy-11-01': 41 }), /only 40/);
});

test('chosen paper prefers questions not seen before', () => {
  const bank = makeBank(['phy-11-01'], 6);
  const seen = { 'phy-11-01-q0': 1, 'phy-11-01-q1': 1, 'phy-11-01-q2': 2 };
  const t = buildChosenPaper(bank, { 'phy-11-01': 3 }, { seen });
  assert.ok(t.questions.every((q) => !seen[q.id]));
});

test('sharing questions over chapters: even, capped, and keeps what is already chosen', () => {
  const chapters = [{ id: 'a', available: 2 }, { id: 'b', available: 50 }, { id: 'c', available: 50 }];
  assert.deepEqual(shareOut(20, chapters), { a: 2, b: 9, c: 9 });
  assert.deepEqual(shareOut(10, [{ id: 'a', available: 9, start: 6 }, { id: 'b', available: 9 }]), { a: 6, b: 4 });
  assert.equal(Object.values(shareOut(2, chapters)).reduce((x, y) => x + y), 2);
  assert.deepEqual(shareOut(99, [{ id: 'a', available: 3 }]), { a: 3 });
});

const SUBJECTS = ['bio', 'chem', 'math', 'phy'];
const makePaper = (year) => Array.from({ length: 60 }, (_, i) => ({
  id: `past-${year}-${String(i + 1).padStart(2, '0')}`, year, number: i + 1, source: 'past', html: true,
  section: `${SUBJECTS[Math.floor(i / 15)]}-11-01.1`, stem: 's', options: ['a', 'b', 'c', 'd'], answer: i === 34 ? null : 1, solution: '',
}));

test('previous year paper: every question, in the original question and option order', () => {
  const past = [...makePaper(2020), ...makePaper(2023)];
  const paper = buildPastPaper([...past].reverse(), 2020);
  assert.deepEqual(paper.questions.map((q) => q.number), Array.from({ length: 60 }, (_, i) => i + 1));
  assert.ok(paper.questions.every((q) => q.year === 2020));
  const session = createSession(paper, T0);
  assert.ok(session.items.every((i) => i.order.join() === '0,1,2,3'));
  assert.throws(() => buildPastPaper(past, 2019), /2019/);
});

test('a past question with no valid option is shown but not marked', () => {
  const paper = makePaper(2020);
  const session = createSession(buildPastPaper(paper, 2020), T0);
  goTo(session, 34, T0);
  choose(session, 0, T0);
  const attempt = submit(session, byId(paper), T0 + 1000);
  assert.equal(attempt.answers[34].outcome, 'dropped');
  assert.deepEqual([attempt.score.marks, attempt.score.max, attempt.score.dropped], [0, 236, 1]);
});

test('mock mixes past and new questions, without faulty ones', () => {
  const bank = makeBank(SUBJECTS.map((s) => `${s}-11-01`), 15);
  const all = [...bank, ...makePaper(2020)];
  const sources = new Set();
  for (let i = 0; i < 20; i++) {
    const { questions } = buildFullMock(all);
    assert.equal(questions.length, 60);
    for (const s of SUBJECTS) assert.equal(questions.filter((q) => subjectOf(q) === s).length, 15);
    assert.ok(questions.every((q) => q.answer !== null));
    for (const q of questions) sources.add(q.source ?? 'new');
  }
  assert.deepEqual([...sources].sort(), ['new', 'past']);
});

test('past papers file: read, listed by year, and refused when wrong', () => {
  const questions = [...makePaper(2020), ...makePaper(2023), ...makePaper(2021).slice(1)];
  const file = (extra) => JSON.stringify({ format: 'iat-past-papers', version: 1, questions, ...extra });
  assert.equal(readPastPapers(file()).length, 179);
  assert.deepEqual(paperYears(questions), [2023, 2020]);
  assert.equal(countByChapter(makePaper(2020))['math-11-01'], 14);
  assert.throws(() => readPastPapers('hello'), /not the past papers file/);
  assert.throws(() => readPastPapers('{"questions":[]}'), /not the past papers file/);
  assert.throws(() => readPastPapers(file({ questions: [{ id: 'x' }] })), /damaged/);
});

test('past papers: downloaded once, refreshed on a new version, and usable offline', async () => {
  let saved;
  let downloads = 0;
  const copy = { load: async () => saved, save: async (v) => { saved = v; } };
  const cloud = (version) => ({ version: async () => version, papers: async () => { downloads += 1; return [version]; } });
  const offline = { version: async () => { throw new Error('offline'); } };
  assert.deepEqual(await loadPastPapers(cloud(null), copy), []);
  assert.deepEqual(await loadPastPapers(cloud('1'), copy), ['1']);
  assert.deepEqual(await loadPastPapers(cloud('1'), copy), ['1']);
  assert.equal(downloads, 1);
  assert.deepEqual(await loadPastPapers(cloud('2'), copy), ['2']);
  assert.deepEqual(await loadPastPapers(offline, copy), ['2']);
  const blocked = { load: async () => { throw new Error('no storage'); }, save: async () => { throw new Error('no storage'); } };
  assert.deepEqual(await loadPastPapers(cloud('3'), blocked), ['3']);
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
