// What the student says about a finished test, saved inside the attempt:
//   attempt.notes = { questionId: { reason, flag, at } }
// reason is a key of REASONS or null; flag is the student's comment or null; at is the time of the change.

export const REASONS = {
  concept: { name: 'Did not know the concept', tip: 'Work through the study list on this page.' },
  slip: { name: 'Calculation slip', tip: 'Write each step on paper, and check signs and units before choosing.' },
  misread: { name: 'Misread the question', tip: 'Read the last line twice, and look for words like NOT and EXCEPT.' },
  time: { name: 'Ran out of time', tip: 'Skip a question after 3 minutes and come back to it at the end.' },
  guess: { name: 'Guessed', tip: 'Guess only after ruling out some options: a wrong answer costs 1 mark.' },
};
export const MAX_COMMENT = 300;
const RECENT_TESTS = 5;
const RIGHT_TO_CLEAR = 3;

/** The reasons that make sense for an answer. */
export const reasonsFor = (outcome) =>
  ({ wrong: Object.keys(REASONS), unattempted: ['concept', 'time'] })[outcome] ?? [];

export const noteOf = (attempt, questionId) => attempt.notes?.[questionId] ?? { reason: null, flag: null };

/** A copy of the attempt with the note changed. change: { reason } or { flag } */
export function withNote(attempt, questionId, change, now) {
  const before = noteOf(attempt, questionId);
  const at = Math.max(now, (before.at ?? 0) + 1); // always newer, even if the clock went back
  return { ...attempt, notes: { ...attempt.notes, [questionId]: { ...before, ...change, at } } };
}

/** The same attempt from two devices: the later note on each question wins. */
export function mergeNotes(a, b) {
  const notes = { ...a.notes };
  for (const [id, note] of Object.entries(b.notes ?? {})) if (note.at > (notes[id]?.at ?? 0)) notes[id] = note;
  return Object.keys(notes).length ? { ...a, notes } : a;
}

/** True if `attempt` has a note that `other` lacks or has an older version of. */
export const hasNewerNotes = (attempt, other) =>
  Object.entries(attempt.notes ?? {}).some(([id, note]) => note.at > (other.notes?.[id]?.at ?? 0));

/** { needed, done }: how many wrong answers of a test have a reason. */
export function taggingProgress(attempt) {
  const wrong = attempt.answers.filter((a) => a.outcome === 'wrong');
  return { needed: wrong.length, done: wrong.filter((a) => noteOf(attempt, a.questionId).reason).length };
}

/**
 * Topics with concept gaps, most gaps first: [{ section, extra, gaps }].
 * A gap closes when the question is later answered right, or 3 questions on its topic are.
 */
export function studyList(attempts) {
  const topics = new Map();
  const counted = new Set();
  for (const attempt of [...attempts].sort((a, b) => b.submittedAt - a.submittedAt)) {
    for (const { questionId, section, extra, outcome } of attempt.answers) {
      if (!reasonsFor(outcome).includes('concept') || noteOf(attempt, questionId).reason !== 'concept') continue;
      if (counted.has(questionId)) continue;
      const key = `${section}|${extra ?? ''}`;
      const rightSince = new Set(attempts.filter((a) => a.submittedAt > attempt.submittedAt).flatMap((a) => a.answers)
        .filter((a) => a.outcome === 'correct' && `${a.section}|${a.extra ?? ''}` === key).map((a) => a.questionId));
      if (rightSince.has(questionId) || rightSince.size >= RIGHT_TO_CLEAR) continue;
      counted.add(questionId);
      const topic = topics.get(key) ?? { section, extra, gaps: 0 };
      topic.gaps += 1;
      topics.set(key, topic);
    }
  }
  return [...topics.values()].sort((a, b) => b.gaps - a.gaps);
}

/** Why answers were wrong: { rows: [{ reason, recent, all }], untagged, wrong }. Blank answers are not included. */
export function examHabits(attempts) {
  const newest = [...attempts].sort((a, b) => b.submittedAt - a.submittedAt);
  const count = (list, reason) => list.reduce((sum, attempt) => sum + attempt.answers
    .filter((a) => a.outcome === 'wrong' && noteOf(attempt, a.questionId).reason === reason).length, 0);
  const wrong = newest.reduce((sum, a) => sum + taggingProgress(a).needed, 0);
  const rows = Object.keys(REASONS).map((reason) => ({
    reason, recent: count(newest.slice(0, RECENT_TESTS), reason), all: count(newest, reason),
  })).sort((a, b) => b.recent - a.recent || b.all - a.all);
  return { rows, wrong, untagged: count(newest, null) };
}

/** Questions the student thinks are faulty, newest first. A question flagged in two tests is listed once. */
export function flaggedQuestions(attempts) {
  const found = new Map();
  for (const attempt of attempts) {
    for (const { questionId } of attempt.answers) {
      const { flag, at } = noteOf(attempt, questionId);
      if (flag !== null && at > (found.get(questionId)?.at ?? 0)) found.set(questionId, { questionId, comment: flag, at, attempt });
    }
  }
  return [...found.values()].sort((a, b) => b.at - a.at);
}
