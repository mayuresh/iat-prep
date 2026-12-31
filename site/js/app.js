// Starts the app and moves between its screens: test builder, exam, result.
import { loadTopicMap, loadBankIndex, loadQuestions } from './bank.js';
import { createTopicMap } from './topic-map.js';
import { loadPastPapers, addPastPapers } from './past-papers.js';
import { createSession, submit } from './exam-session.js';
import * as storage from './storage.js';
import { h } from './dom.js';
import { showBuilder } from './view-builder.js';
import { showExam } from './view-exam.js';
import { showResult } from './view-result.js';

const root = document.getElementById('app');

function show(node) {
  root.replaceChildren(node);
  window.scrollTo(0, 0);
}

function runExam(session, questions, map) {
  const byId = new Map(questions.map((q) => [q.id, q]));
  showExam(show, {
    session,
    byId,
    map,
    save: () => storage.saveSession(session),
    finish: () => {
      const attempt = submit(session, byId, Date.now());
      const saved = storage.saveAttempt(attempt);
      if (saved) storage.clearSession();
      showResult(show, {
        attempt,
        map,
        byId,
        saved,
        // Clearing here too stops a submitted test reopening when the result could not be saved.
        home: () => {
          storage.clearSession();
          home().catch(showFailure);
        },
      });
    },
  });
}

const chaptersIn = (items, counts) =>
  [...new Set(items.map((i) => i.section.split('.')[0]))].filter((c) => counts[c]);

async function home() {
  const [topicData, counts, past] = await Promise.all([loadTopicMap(), loadBankIndex(), loadPastPapers()]);
  const map = createTopicMap(topicData);
  const session = storage.loadSession();

  // An unfinished test reopens where it was; if time ran out meanwhile, it is submitted.
  if (session) {
    const chapters = chaptersIn(session.items, counts);
    const questions = [...await loadQuestions(chapters), ...past];
    const known = new Set(questions.map((q) => q.id));
    if (session.items.every((i) => known.has(i.questionId))) return runExam(session, questions, map);
    storage.clearSession(); // its questions have since been removed from the bank
  }

  showBuilder(show, {
    map,
    counts,
    attempts: storage.loadAttempts(),
    review: async (attempt) => {
      const questions = [...await loadQuestions(chaptersIn(attempt.answers, counts)), ...past];
      const byId = new Map(questions.map((q) => [q.id, q]));
      showResult(show, { attempt, map, byId, saved: true, home: () => home().catch(showFailure) });
    },
    past,
    addPast: async (file) => {
      await addPastPapers(file);
      await home();
    },
    // build receives the questions of these chapters plus every past question on this device.
    begin: async (chapterIds, build) => {
      const questions = [...await loadQuestions(chapterIds), ...past];
      const session = createSession(build(questions, storage.seenCounts()), Date.now());
      storage.saveSession(session);
      runExam(session, questions, map);
    },
  });
}

function showFailure(error) {
  console.error(error);
  show(h('div', { class: 'page' },
    h('h1', {}, 'The app could not load'),
    h('p', { class: 'error' }, error.message),
    h('p', {}, 'Check your internet connection. A test in progress is kept on this device.'),
    h('button', { onclick: () => location.reload() }, 'Try again')));
}

home().catch(showFailure);
