// Browser storage for the test in progress and finished attempts.
// Issue #5 adds saving attempts to Firestore.
const SESSION = 'iat.session';
const ATTEMPTS = 'iat.attempts';

function read(key, fallback) {
  try {
    return JSON.parse(localStorage.getItem(key)) ?? fallback;
  } catch {
    return fallback;
  }
}

/** Returns false if the browser refused to store it (private mode, storage full). */
function write(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
    return true;
  } catch {
    return false;
  }
}

export const loadSession = () => read(SESSION, null);
export const saveSession = (session) => write(SESSION, session);
export const clearSession = () => localStorage.removeItem(SESSION);
export const loadAttempts = () => read(ATTEMPTS, []);

export function saveAttempt(attempt) {
  const others = loadAttempts().filter((a) => a.id !== attempt.id);
  return write(ATTEMPTS, [...others, attempt]);
}

/** { questionId: times seen }, so new tests prefer unseen questions. */
export function seenCounts() {
  const seen = {};
  for (const attempt of loadAttempts()) {
    for (const { questionId } of attempt.answers) seen[questionId] = (seen[questionId] ?? 0) + 1;
  }
  return seen;
}
