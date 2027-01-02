// Browser storage for the test in progress and finished attempts, kept apart for each signed-in
// person. The lasting record is in Firestore (cloud.js); this copy covers lost connections.
import { mergeNotes, hasNewerNotes } from './notes.js';

const SESSION = 'session';
const ATTEMPTS = 'attempts';
const MARKS = 'marks';
let account = null;

const keyOf = (name) => {
  if (!account) throw new Error('Nobody is signed in');
  return `iat.${account}.${name}`;
};

function read(name, fallback) {
  try {
    return JSON.parse(localStorage.getItem(keyOf(name))) ?? fallback;
  } catch {
    return fallback;
  }
}

/** Returns false if the browser refused to store it (private mode, storage full). */
function write(name, value) {
  try {
    localStorage.setItem(keyOf(name), JSON.stringify(value));
    return true;
  } catch {
    return false;
  }
}

/**
 * Selects whose data to use. Results from before sign-in existed belong to
 * the first person who signs in on this browser.
 */
export function useAccount(userId) {
  account = userId;
  if (!userId) return;
  for (const name of [SESSION, ATTEMPTS]) {
    const old = localStorage.getItem(`iat.${name}`);
    if (old === null) continue;
    if (localStorage.getItem(keyOf(name)) === null) localStorage.setItem(keyOf(name), old);
    localStorage.removeItem(`iat.${name}`);
  }
}

export const loadSession = () => read(SESSION, null);
export const saveSession = (session) => write(SESSION, session);
export const clearSession = () => localStorage.removeItem(keyOf(SESSION));
export const loadAttempts = () => read(ATTEMPTS, []);

export function saveAttempt(attempt) {
  const others = loadAttempts().filter((a) => a.id !== attempt.id);
  return write(ATTEMPTS, [...others, attempt]);
}

/** { sectionId: time } of topics marked as incomplete. */
export const loadMarks = () => read(MARKS, {});
export const saveMarks = (marks) => write(MARKS, marks);

/**
 * Brings this browser and the account level: afterwards both hold every attempt.
 * cloud: { fetch(): attempts, upload(attempt) }. Throws if the account cannot be reached.
 */
export async function syncAttempts(cloud) {
  const owner = account;
  const remote = await cloud.fetch();
  if (account !== owner) return; // someone else signed in meanwhile
  const local = new Map(loadAttempts().map((a) => [a.id, a]));
  const known = new Map(remote.map((a) => [a.id, a]));
  const missing = [...local.values()].filter((a) => !known.has(a.id));
  const merged = remote.map((a) => (local.has(a.id) ? mergeNotes(a, local.get(a.id)) : a));
  write(ATTEMPTS, [...merged, ...missing]);
  for (const attempt of [...missing, ...merged.filter((a) => hasNewerNotes(a, known.get(a.id)))]) await cloud.upload(attempt);
}

/** { questionId: times seen }, so new tests prefer unseen questions. */
export function seenCounts() {
  const seen = {};
  for (const attempt of loadAttempts()) {
    for (const { questionId } of attempt.answers) seen[questionId] = (seen[questionId] ?? 0) + 1;
  }
  return seen;
}
