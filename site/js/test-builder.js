// Chooses which questions go into a test.
export const SUBJECT_ORDER = ['bio', 'chem', 'math', 'phy'];
export const FULL_PER_SUBJECT = 15;
export const FULL_SECONDS = 180 * 60;
export const SECONDS_PER_QUESTION = 180;

export const chapterOf = (question) => question.section.split('.')[0];
export const subjectOf = (question) => question.section.split('-')[0];

export function shuffled(items, random = Math.random) {
  const out = [...items];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

/**
 * Takes `count` questions, one chapter at a time in turn so that a chapter with
 * a large bank cannot crowd out the rest. Least-seen questions go first.
 */
function pick(questions, count, seen, random) {
  const byChapter = new Map();
  for (const q of shuffled(questions, random)) {
    const list = byChapter.get(chapterOf(q)) ?? [];
    list.push(q);
    byChapter.set(chapterOf(q), list);
  }
  const queues = [...byChapter.values()];
  for (const list of queues) list.sort((a, b) => (seen[a.id] ?? 0) - (seen[b.id] ?? 0));
  const picked = [];
  while (picked.length < count && queues.some((l) => l.length)) {
    for (const list of queues) if (list.length && picked.length < count) picked.push(list.shift());
  }
  return picked;
}

/** counts: { chapterId: number of questions } -> subjects still short of a full mock. */
export function fullMockShortfall(counts) {
  const have = Object.fromEntries(SUBJECT_ORDER.map((s) => [s, 0]));
  for (const [chapterId, n] of Object.entries(counts)) have[chapterId.split('-')[0]] += n;
  return SUBJECT_ORDER.filter((s) => have[s] < FULL_PER_SUBJECT)
    .map((subject) => ({ subject, have: have[subject], need: FULL_PER_SUBJECT }));
}

export function buildFullMock(questions, { seen = {}, random = Math.random } = {}) {
  const chosen = SUBJECT_ORDER.flatMap((subject) => {
    const picked = pick(questions.filter((q) => subjectOf(q) === subject), FULL_PER_SUBJECT, seen, random);
    if (picked.length < FULL_PER_SUBJECT) throw new Error(`Not enough ${subject} questions for a full mock`);
    return picked;
  });
  return { title: 'Full mock test', questions: chosen, durationSeconds: FULL_SECONDS };
}

export function buildCustomTest(questions, { chapters, count, title = 'Custom test', seen = {}, random = Math.random }) {
  const wanted = new Set(chapters);
  const picked = pick(questions.filter((q) => wanted.has(chapterOf(q))), count, seen, random);
  if (!picked.length) throw new Error('No questions for the selected chapters');
  picked.sort((a, b) => SUBJECT_ORDER.indexOf(subjectOf(a)) - SUBJECT_ORDER.indexOf(subjectOf(b)));
  return { title, questions: picked, durationSeconds: picked.length * SECONDS_PER_QUESTION };
}
