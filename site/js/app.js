// Starts the app and moves between its screens: sign-in, test builder, exam, result.
import { loadTopicMap, loadBankIndex, loadQuestions } from './bank.js';
import { createTopicMap } from './topic-map.js';
import { loadPastPapers, readPastPapers } from './past-papers.js';
import { createSession, submit } from './exam-session.js';
import * as storage from './storage.js';
import * as cloud from './cloud.js';
import { h } from './dom.js';
import { createNavigation } from './navigation.js';
import { showNav } from './view-nav.js';
import { showSignIn } from './view-sign-in.js';
import { showBuilder } from './view-builder.js';
import { showExam } from './view-exam.js';
import { showReadiness } from './view-readiness.js';
import { readiness, mergeMarks, buildTopicTest } from './readiness.js';
import { showMistakes } from './view-mistakes.js';
import { withNote } from './notes.js';
import { showResult } from './view-result.js';

const root = document.getElementById('app');
const SYNC_WAIT_MS = 8000;
const navigation = createNavigation();
let user = null;
let pages = null; // { readiness(), mistakes() }, once the data they need has loaded
let highlight = () => {}; // marks the open page in the navigation bar

const withTimeLimit = (work) => Promise.race([work, new Promise((_, reject) =>
  setTimeout(reject, SYNC_WAIT_MS, new Error('The account took too long to answer')))]);

/** Copies results between this browser and the account. Returns false when the account is out of reach. */
async function sync() {
  const { id } = user;
  try {
    const work = storage.syncAttempts({
      fetch: () => cloud.fetchAttempts(id),
      upload: (attempt) => cloud.uploadAttempt(id, attempt),
    });
    await withTimeLimit(work);
    return true;
  } catch (error) {
    console.error(error);
    return false;
  }
}

function show(node) {
  highlight(null);
  root.replaceChildren(node);
  window.scrollTo(0, 0);
}

/** show() for a page that has its own button in the navigation bar. */
const showAs = (page) => (node) => { show(node); highlight(page); };

/** Every link to another page goes through here, so a test in progress can ask first. */
function openPage(page) {
  navigation.go(() => {
    if (page !== 'home' && pages) return pages[page]();
    show(h('p', { class: 'page' }, 'Loading…'));
    load(page);
  });
}
const goHome = () => openPage('home');

/**
 * Saves a finished test and later changes to its notes, one upload after another so that an
 * older copy never lands last. What fails to upload is sent by sync() on the next visit.
 */
function attemptSaver(attempt) {
  const { id } = user;
  let current = attempt;
  let queue = Promise.resolve();
  const upload = () => {
    const version = current;
    queue = queue.then(() => cloud.uploadAttempt(id, version)).then(() => true, (error) => { console.error(error); return false; });
    return queue;
  };
  return {
    upload,
    /** Returns { attempt, saved (on this device), uploaded (promise of true or false) }. */
    note(questionId, change) {
      current = withNote(current, questionId, change, Date.now());
      return { attempt: current, saved: storage.saveAttempt(current), uploaded: upload() };
    },
  };
}

function runExam(session, questions, map) {
  const byId = new Map(questions.map((q) => [q.id, q]));
  const exam = showExam(show, {
    session,
    byId,
    map,
    save: () => storage.saveSession(session),
    finish: () => {
      // Clearing here too stops a submitted test reopening when the result could not be saved.
      navigation.hold((leave) => { storage.clearSession(); leave(); });
      const attempt = submit(session, byId, Date.now());
      const saved = storage.saveAttempt(attempt);
      if (saved) storage.clearSession();
      const saver = attemptSaver(attempt);
      showResult(show, {
        attempt,
        note: saver.note,
        map,
        byId,
        saved,
        uploaded: saver.upload(),
        home: goHome,
      });
    },
  });
  // If time had already run out, the test is over and its result is on the screen.
  if (!exam.ended()) {
    navigation.hold((leave) => exam.confirmLeave(() => {
      storage.clearSession();
      leave();
    }));
  }
}

const chaptersIn = (items, counts) =>
  [...new Set(items.map((i) => i.section.split('.')[0]))].filter((c) => counts[c]);

/** Same for the topics marked as incomplete. */
async function syncMarks() {
  const { id } = user;
  try {
    const remote = await cloud.fetchMarks(id);
    if (user?.id !== id) return;
    const local = storage.loadMarks();
    const merged = mergeMarks(local, remote);
    storage.saveMarks(merged);
    if (Object.keys(merged).some((k) => merged[k] !== remote[k])) await cloud.uploadMarks(id, merged);
  } catch (error) {
    console.error(error);
  }
}

/** Loads everything, then opens the unfinished test if there is one, otherwise the page. */
async function home(page = 'home') {
  const wanted = navigation.claim();
  const visitor = user;
  const [topicData, counts, past, synced, owner] = await Promise.all([
    loadTopicMap(), loadBankIndex(), loadPastPapers({ version: cloud.pastVersion, papers: cloud.fetchPastPapers }),
    sync(), cloud.isOwner(user.id), withTimeLimit(syncMarks()).catch(console.error),
  ]);
  if (user !== visitor || !wanted()) return; // signed out, or opened something else, while loading
  const map = createTopicMap(topicData);
  // build receives the questions of these chapters plus every past question.
  const begin = async (chapterIds, build) => {
    const stillWanted = navigation.claim();
    const questions = [...await loadQuestions(chapterIds), ...past];
    if (!stillWanted()) return;
    const next = createSession(build(questions, storage.seenCounts()), Date.now());
    storage.saveSession(next);
    runExam(next, questions, map);
  };

  const openReadiness = (chapterId = null) => navigation.claim() && showReadiness(showAs('readiness'), {
    map,
    chapterId,
    progress: readiness(map, storage.loadAttempts(), storage.loadMarks()),
    open: openReadiness,
    home: goHome,
    test: (id, sectionIds, title) => begin([id], (questions) =>
      buildTopicTest(questions, sectionIds, { attempts: storage.loadAttempts(), marks: storage.loadMarks(), title })),
    markIncomplete: (sectionIds) => {
      const now = Date.now();
      if (!storage.saveMarks(mergeMarks(storage.loadMarks(), Object.fromEntries(sectionIds.map((id) => [id, now]))))) {
        throw new Error('This browser could not save it');
      }
      syncMarks(); // if this fails, the next visit to the first screen sends it
    },
  });

  const review = async (attempt, questionId = null) => {
    const stillWanted = navigation.claim();
    const questions = [...await loadQuestions(chaptersIn(attempt.answers, counts)), ...past];
    if (!stillWanted()) return;
    const byId = new Map(questions.map((q) => [q.id, q]));
    showResult(show, { attempt, note: attemptSaver(attempt).note, questionId, map, byId, home: goHome });
  };

  const openMistakes = () => navigation.claim() && showMistakes(showAs('mistakes'), {
    map, attempts: storage.loadAttempts(), review, openChapter: openReadiness, home: goHome,
  });
  pages = { readiness: () => openReadiness(), mistakes: openMistakes };

  // An unfinished test reopens where it was; if time ran out meanwhile, it is submitted.
  const session = storage.loadSession();
  if (session) {
    const questions = [...await loadQuestions(chaptersIn(session.items, counts)), ...past];
    if (!wanted()) return;
    const known = new Set(questions.map((q) => q.id));
    if (session.items.every((i) => known.has(i.questionId))) return runExam(session, questions, map);
    storage.clearSession(); // its questions have since been removed from the bank
  }
  if (page !== 'home') return pages[page]();

  showBuilder(showAs('home'), {
    openMistakes,
    progress: readiness(map, storage.loadAttempts(), storage.loadMarks()),
    openReadiness: () => openReadiness(),
    synced,
    map,
    counts,
    attempts: storage.loadAttempts(),
    review,
    past,
    owner,
    storePast: async (file) => {
      await cloud.storePastPapers(readPastPapers(await file.text()));
      await home();
    },
    begin,
  });
}

/** home(), showing a failure unless something else was opened meanwhile. */
function load(page) {
  const opening = home(page);
  const current = navigation.latest();
  opening.catch((error) => (current() ? showFailure(error) : console.error(error)));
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
  if (user) {
    highlight = showNav(document.getElementById('nav'), {
      user, open: openPage, signOut: () => navigation.go(() => cloud.leave().catch(showFailure)),
    });
    load('home');
  } else showSignIn(show, { signIn: cloud.signIn });
});
