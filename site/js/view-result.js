import { h, content, formatTime } from './dom.js';

const VERDICTS = { correct: 'Correct', wrong: 'Wrong', unattempted: 'Left blank', dropped: 'Not counted' };

function studyNote(answer, question, map) {
  const source = map.studySource(answer.section);
  const ncert = [
    h('p', {}, h('strong', {}, `${source.section}, page ${source.page}`)),
    h('p', {}, source.chapter),
    h('p', { class: 'muted' }, source.book),
  ];
  const heading = h('h3', {}, question?.source === 'past' ? 'Closest NCERT topic'
    : answer.outcome === 'correct' ? 'Source' : 'Study this again');
  if (!question?.extraTopic) return h('div', { class: 'study' }, heading, ncert);
  // Only Maths has syllabus topics that NCERT no longer teaches.
  const { chapter } = map.getSection(answer.section);
  return h('div', { class: 'study' }, heading,
    h('p', {}, h('strong', {}, question.extraTopic)),
    h('p', {}, 'In the IAT syllabus but not in the current NCERT book. ',
      `Look it up in R.D. Sharma, Class ${chapter.class}.`),
    h('p', { class: 'muted' }, `Goes with NCERT ${source.chapter}`));
}

function reviewCard(answer, number, question, map) {
  const heading = h('header', {},
    h('h2', {}, `Question ${number}`),
    question?.source === 'past' && h('span', { class: 'muted' }, `IAT ${question.year}, Q${question.number}`),
    h('span', { class: `verdict ${answer.outcome}` }, VERDICTS[answer.outcome]),
    h('span', { class: 'muted' }, `Time: ${formatTime(answer.seconds)}`));
  const missing = answer.questionId.startsWith('past-')
    ? 'This question is from a past paper. Add the past papers file on the first screen to see it.'
    : 'This question is no longer in the question bank.';
  const study = studyNote(answer, question, map);
  if (!question) {
    return h('article', { class: 'panel review' }, heading,
      h('p', { class: 'muted' }, missing), study);
  }
  // Attempts saved before the review existed have no option order.
  const order = answer.order ?? [0, 1, 2, 3];
  return h('article', { class: 'panel review' },
    heading,
    answer.outcome === 'dropped' && h('p', { class: 'muted' }, 'None of the four options is correct, so this question is not marked.'),
    h('div', { class: 'stem' }, content(question.stem, question)),
    question.figure && h('img', { src: question.figure.src, alt: question.figure.alt }),
    h('ol', {}, order.map((optionIndex, i) => {
      const right = optionIndex === question.answer;
      const chosen = optionIndex === answer.chosen;
      const note = right ? (chosen ? '✓ Your answer, correct' : '✓ Right answer') : chosen && '✗ Your answer';
      return h('li', { class: right ? 'right' : chosen ? 'chosen-wrong' : null },
        h('strong', {}, 'ABCD'[i]),
        h('span', { class: 'text' }, content(question.options[optionIndex], question)),
        note && h('span', { class: 'note' }, note));
    })),
    h('h3', {}, 'Solution'),
    h('div', { class: 'solution' }, content(question.solution, question)),
    study);
}

export function showResult(show, { attempt, map, byId, saved = true, uploaded, home }) {
  const { score } = attempt;
  const row = (label, t) => h('tr', {},
    h('td', {}, label), h('td', {}, `${t.marks} / ${t.max}`), h('td', {}, t.correct),
    h('td', {}, t.wrong), h('td', {}, t.unattempted), h('td', {}, formatTime(t.seconds)));
  const subjects = map.subjects.filter((s) => score.bySubject[s.id]);

  // `uploaded` is given only for a test that has just been submitted.
  const status = h('p', { class: 'muted', role: 'status' }, uploaded ? 'Saving to your account…' : 'Saved in your account.');
  uploaded?.then((ok) => {
    status.className = ok || saved ? 'muted' : 'error';
    status.textContent = ok ? 'Saved in your account.'
      : saved ? 'Saved on this device. It will be added to your account the next time you open the app online.'
        : 'This result could not be saved. Review your answers before leaving this page.';
  });

  const list = h('div');
  const filters = [
    ['All', null, attempt.answers.length], ['Wrong', 'wrong', score.wrong],
    ['Left blank', 'unattempted', score.unattempted], ['Correct', 'correct', score.correct],
    ...(score.dropped ? [['Not counted', 'dropped', score.dropped]] : []),
  ].map(([label, outcome, count]) => {
    const button = h('button', { disabled: count === 0, onclick: () => filter(outcome, button) }, `${label} (${count})`);
    return button;
  });

  function filter(outcome, button) {
    for (const b of filters) b.setAttribute('aria-pressed', String(b === button));
    list.replaceChildren(...attempt.answers.flatMap((answer, i) =>
      (outcome && answer.outcome !== outcome ? [] : [reviewCard(answer, i + 1, byId.get(answer.questionId), map)])));
  }

  show(h('div', { class: 'page' },
    h('h1', {}, attempt.title),
    h('p', { class: 'muted' }, attempt.autoSubmitted
      ? 'Time ran out, so the test was submitted automatically.'
      : 'Test submitted.'),
    h('section', { class: 'panel' },
      h('p', { class: 'big' }, `${score.marks} / ${score.max}`),
      h('div', { class: 'scroll' }, h('table', {},
        h('thead', {}, h('tr', {}, ['Subject', 'Marks', 'Correct', 'Wrong', 'Blank', 'Time'].map((t) => h('th', { scope: 'col' }, t)))),
        h('tbody', {}, subjects.map((s) => row(s.name, score.bySubject[s.id])),
          subjects.length > 1 && row('Total', score))))),
    status,
    h('button', { onclick: home }, 'Back to tests'),
    h('div', { class: 'row filters', role: 'group', 'aria-label': 'Show questions' }, filters),
    list,
    h('p', {}, h('button', { onclick: home }, 'Back to tests'))));
  filter(null, filters[0]);
}
