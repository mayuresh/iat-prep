// IAT marking: +4 correct, -1 wrong, 0 unattempted.
// 'dropped' is a past question with no valid option: it is shown but adds nothing to the marks or the maximum.
export const MARKS = { correct: 4, wrong: -1, unattempted: 0, dropped: 0 };

export function outcomeOf(chosen, answer) {
  if (answer === null) return 'dropped';
  if (chosen === null || chosen === undefined) return 'unattempted';
  return chosen === answer ? 'correct' : 'wrong';
}

const emptyTally = () => ({ marks: 0, max: 0, correct: 0, wrong: 0, unattempted: 0, dropped: 0, seconds: 0 });

/** answers: [{ subject, outcome, seconds }] -> overall tally plus one per subject. */
export function scoreAnswers(answers) {
  const total = emptyTally();
  const bySubject = {};
  for (const { subject, outcome, seconds = 0 } of answers) {
    bySubject[subject] ??= emptyTally();
    for (const tally of [total, bySubject[subject]]) {
      tally[outcome] += 1;
      tally.marks += MARKS[outcome];
      if (outcome !== 'dropped') tally.max += MARKS.correct;
      tally.seconds += seconds;
    }
  }
  return { ...total, bySubject };
}
