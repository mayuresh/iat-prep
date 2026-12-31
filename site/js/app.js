// Starts the app and moves between its screens: sign-in, test builder, exam, result.
import { loadTopicMap, loadBankIndex, loadQuestions } from './bank.js';
import { createTopicMap } from './topic-map.js';
import { loadPastPapers, readPastPapers } from './past-papers.js';
import { createSession, submit } from './exam-session.js';
import * as storage from './storage.js';
import * as cloud from './cloud.js';
import { h } from './dom.js';
import { showSignIn } from './view-sign-in.js';
import { showBuilder } from './view-builder.js';
import { showExam } from './view-exam.js';
import { showResult } from './view-result.js';

const root = document.getElementById('app');
const SYNC_WAIT_MS = 8000;
let user = null;

/** Copies results between this browser and the account. Returns false when the account is out of reach. */
async function sync() {
  const { id } = user;
  try {
    const work = storage.syncAttempts({
      fetch: () => cloud.fetchAttempts(id),
      upload: (attempt) => cloud.uploadAttempt(id, attempt),
    });
    await Promise.race([work, new Promise((_, reject) => setTimeout(reject, SYNC_WAIT_MS, new Error('The account took too long to answer')))]);
    return true;
  } catch (error) {
    console.error(error);
    return false;
  }
}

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
        uploaded: cloud.uploadAttempt(user.id, attempt).then(() => true, (error) => { console.error(error); return false; }),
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
  const visitor = user;
  const [topicData, counts, past, synced, owner] = await Promise.all([
    loadTopicMap(), loadBankIndex(), loadPastPapers({ version: cloud.pastVersion, papers: cloud.fetchPastPapers }),
    sync(), cloud.isOwner(user.id),
  ]);
  if (user !== visitor) return; // signed out while loading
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
    user,
    synced,
    signOut: cloud.leave,
    map,
    counts,
    attempts: storage.loadAttempts(),
    review: async (attempt) => {
      const questions = [...await loadQuestions(chaptersIn(attempt.answers, counts)), ...past];
      const byId = new Map(questions.map((q) => [q.id, q]));
      showResult(show, { attempt, map, byId, home: () => home().catch(showFailure) });
    },
    past,
    owner,
    storePast: async (file) => {
      await cloud.storePastPapers(readPastPapers(await file.text()));
      await home();
    },
    // build receives the questions of these chapters plus every past question.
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

cloud.watchUser((next) => {
  if (user && next?.id === user.id) return; // same person: do not disturb a test in progress
  if (user) return location.reload(); // signed out or switched: stop everything of the last person
  user = next;
  storage.useAccount(user?.id ?? null);
  if (user) home().catch(showFailure);
  else showSignIn(show, { signIn: cloud.signIn });
});
