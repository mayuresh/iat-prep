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

// Faulty past questions appear only in the exact paper.
const usable = (questions) => questions.filter((q) => q.answer !== null);

export function buildFullMock(questions, { seen = {}, random = Math.random } = {}) {
  const pool = usable(questions);
  const chosen = SUBJECT_ORDER.flatMap((subject) => {
    const picked = pick(pool.filter((q) => subjectOf(q) === subject), FULL_PER_SUBJECT, seen, random);
    if (picked.length < FULL_PER_SUBJECT) throw new Error(`Not enough ${subject} questions for a full mock`);
    return shuffled(picked, random);
  });
  return { title: 'Mock paper', questions: chosen, durationSeconds: FULL_SECONDS };
}

/** The real paper of one year: its own questions, question order and option order. */
export function buildPastPaper(questions, year) {
  const paper = questions.filter((q) => q.year === year).sort((a, b) => a.number - b.number);
  if (!paper.length) throw new Error(`The ${year} paper is not on this device`);
  return { title: `IAT ${year} paper`, questions: paper.map((q) => ({ ...q, fixedOrder: true })), durationSeconds: FULL_SECONDS };
}

/** plan: { chapterId: how many questions } */
export function buildChosenPaper(questions, plan, { title = 'My paper', seen = {}, random = Math.random } = {}) {
  const pool = usable(questions);
  const chosen = SUBJECT_ORDER.flatMap((subject) => shuffled(
    Object.entries(plan).filter(([chapter, count]) => count > 0 && chapter.startsWith(`${subject}-`)).flatMap(([chapter, count]) => {
      const picked = pick(pool.filter((q) => chapterOf(q) === chapter), count, seen, random);
      if (picked.length < count) throw new Error(`Chapter ${chapter} has only ${picked.length} questions`);
      return picked;
    }), random));
  if (!chosen.length) throw new Error('No questions chosen');
  return { title, questions: chosen, durationSeconds: chosen.length * SECONDS_PER_QUESTION };
}

/**
 * Shares `total` questions evenly over chapters, never above what a chapter has.
 * chapters: [{ id, available, start? }]; start is a number the chapter already has and keeps.
 * If there are more chapters than questions, the ones left out are random.
 */
export function shareOut(total, chapters, random = Math.random) {
  const plan = Object.fromEntries(chapters.map((c) => [c.id, c.start ?? 0]));
  let left = total - Object.values(plan).reduce((a, b) => a + b, 0);
  const order = shuffled(chapters, random);
  while (left > 0) {
    const open = order.filter((c) => plan[c.id] < c.available);
    if (!open.length) break;
    const least = Math.min(...open.map((c) => plan[c.id]));
    for (const c of open) if (left > 0 && plan[c.id] === least) { plan[c.id] += 1; left -= 1; }
  }
  return plan;
}
