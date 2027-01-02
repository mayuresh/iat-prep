// How ready the student is, worked out from finished tests. Nothing here is stored except the
// topics they marked as incomplete: { sectionId: time of marking }.
//   topic complete  = 3 different questions right, and at least 70% of latest answers right
//   chapter score   = completed topics / counted topics
//   readiness score = sum of the chapter scores, out of the number of chapters
import { shuffled, SECONDS_PER_QUESTION } from './test-builder.js';

export const RIGHT_NEEDED = 3;
const SHARE_NEEDED = 0.7;

/** sectionId -> Map(questionId -> was the latest answer right). Blank answers say nothing either way. */
function latestAnswers(attempts, marks) {
  const topics = new Map();
  for (const attempt of [...attempts].sort((a, b) => a.submittedAt - b.submittedAt)) {
    for (const { questionId, section, outcome, extra } of attempt.answers) {
      if (extra || (outcome !== 'correct' && outcome !== 'wrong')) continue;
      if (attempt.submittedAt <= (marks[section] ?? 0)) continue; // answered before it was marked incomplete
      if (!topics.has(section)) topics.set(section, new Map());
      topics.get(section).set(questionId, outcome === 'correct');
    }
  }
  return topics;
}

/** { score, outOf, chapters: Map(chapterId -> { done, total, score, state, topics: [{ section, right, answered, state }] }) } */
export function readiness(map, attempts, marks = {}) {
  const answers = latestAnswers(attempts, marks);
  const chapters = new Map();
  for (const chapter of map.allChapters()) {
    const topics = map.topicsOf(chapter.id).map((section) => {
      const results = [...(answers.get(section.id)?.values() ?? [])];
      const right = results.filter(Boolean).length;
      const complete = right >= RIGHT_NEEDED && right / results.length >= SHARE_NEEDED;
      return {
        section, right, answered: results.length, state: complete ? 'complete' : results.length ? 'started' : 'new',
      };
    });
    const done = topics.filter((t) => t.state === 'complete').length;
    chapters.set(chapter.id, {
      topics,
      done,
      total: topics.length,
      score: done / topics.length,
      state: done === topics.length ? 'complete' : topics.some((t) => t.state !== 'new') ? 'started' : 'new',
    });
  }
  const score = [...chapters.values()].reduce((sum, c) => sum + c.score, 0);
  return { score, outOf: chapters.size, chapters };
}

/** Colour of a chapter: 0 not started, 1 started with nothing complete, 2 up to half, 3 over half, 4 complete. */
export const levelOf = ({ state, score }) =>
  (state === 'complete' ? 4 : state === 'new' ? 0 : score === 0 ? 1 : score <= 0.5 ? 2 : 3);

/** Two decimals at most, rounded down so that the full score appears only when everything is complete. */
export const formatScore = (score) => String(Math.floor(score * 100 + 1e-6) / 100);

/** Both copies of the marks, keeping the later time for each topic. */
export function mergeMarks(a, b) {
  const merged = { ...a };
  for (const [id, time] of Object.entries(b)) merged[id] = Math.max(time, merged[id] ?? 0);
  return merged;
}

/**
 * A test of the given topics, 3 questions each: first those not answered right so far,
 * new ones before old ones. Past-paper questions are left for the previous year papers.
 */
export function buildTopicTest(questions, sectionIds, { attempts, marks = {}, title, random = Math.random }) {
  const answers = latestAnswers(attempts, marks);
  const seen = new Set(attempts.flatMap((a) => a.answers.map((x) => x.questionId)));
  const picked = sectionIds.flatMap((id) => {
    const known = answers.get(id) ?? new Map();
    const rank = (q) => (known.get(q.id) ? 2 : seen.has(q.id) ? 1 : 0);
    return shuffled(questions.filter((q) => q.section === id && !q.extraTopic && q.source !== 'past'), random)
      .sort((a, b) => rank(a) - rank(b)).slice(0, RIGHT_NEEDED);
  });
  if (!picked.length) throw new Error('There are no questions on this yet');
  return { title, questions: shuffled(picked, random), durationSeconds: picked.length * SECONDS_PER_QUESTION };
}
