// State of one test in progress. A session is a plain object, so it can be saved
// as JSON and survive a page reload. Times are milliseconds from Date.now(), passed in.
import { outcomeOf, scoreAnswers } from './scoring.js';
import { shuffled, subjectOf } from './test-builder.js';

export function createSession({ title, questions, durationSeconds }, now, random = Math.random) {
  return {
    id: `t${now}`,
    title,
    startedAt: now,
    deadline: now + durationSeconds * 1000,
    durationSeconds,
    current: 0,
    enteredAt: now,
    items: questions.map((q, i) => ({
      questionId: q.id,
      section: q.section,
      ...(q.extraTopic && { extra: q.extraTopic }), // about a topic that NCERT does not teach
      subject: subjectOf(q),
      // Display position -> index in the question's own option list.
      order: q.fixedOrder ? [0, 1, 2, 3] : shuffled([0, 1, 2, 3], random),
      chosen: null, // index in the question's own option list
      marked: false,
      visited: i === 0,
      ms: 0,
    })),
  };
}

export const remainingMs = (session, now) => Math.max(0, session.deadline - now);
export const isExpired = (session, now) => now >= session.deadline;

// Time after the deadline is never charged to a question.
function chargeTime(session, now) {
  const until = Math.min(now, session.deadline);
  session.items[session.current].ms += Math.max(0, until - session.enteredAt);
  session.enteredAt = until;
}

export function goTo(session, index, now) {
  if (index < 0 || index >= session.items.length) return;
  chargeTime(session, now);
  session.current = index;
  session.items[index].visited = true;
}

export function choose(session, optionIndex, now) {
  if (isExpired(session, now)) return;
  session.items[session.current].chosen = optionIndex;
}

export function setMarked(session, marked) {
  session.items[session.current].marked = marked;
}

export function statusOf(item) {
  if (item.marked) return item.chosen === null ? 'marked' : 'answered-marked';
  if (item.chosen !== null) return 'answered';
  return item.visited ? 'not-answered' : 'not-visited';
}

export function countStatuses(session) {
  const counts = { answered: 0, 'not-answered': 0, 'not-visited': 0, marked: 0, 'answered-marked': 0 };
  for (const item of session.items) counts[statusOf(item)] += 1;
  return counts;
}

/** Ends the test. questionsById: Map of id -> question. Returns the attempt record to store. */
export function submit(session, questionsById, now) {
  chargeTime(session, now);
  const answers = session.items.map((item) => {
    const outcome = outcomeOf(item.chosen, questionsById.get(item.questionId).answer);
    return {
      questionId: item.questionId,
      section: item.section,
      ...(item.extra && { extra: item.extra }),
      subject: item.subject,
      chosen: item.chosen,
      order: item.order, // so the review shows the same A-D letters as the exam
      outcome,
      seconds: Math.round(item.ms / 1000),
      marked: item.marked,
    };
  });
  return {
    id: session.id,
    title: session.title,
    startedAt: session.startedAt,
    submittedAt: Math.min(now, session.deadline),
    autoSubmitted: isExpired(session, now),
    durationSeconds: session.durationSeconds,
    answers,
    score: scoreAnswers(answers),
  };
}
