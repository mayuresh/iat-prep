import { h, formatTime } from './dom.js';

export function showResult(show, { attempt, map, saved, home }) {
  const { score } = attempt;
  const row = (label, t) => h('tr', {},
    h('td', {}, label), h('td', {}, `${t.marks} / ${t.max}`), h('td', {}, t.correct),
    h('td', {}, t.wrong), h('td', {}, t.unattempted), h('td', {}, formatTime(t.seconds)));
  const subjects = map.subjects.filter((s) => score.bySubject[s.id]);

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
    h('p', { class: saved ? 'muted' : 'error' }, saved
      ? 'This result is saved in this browser on this device only.'
      : 'This browser could not save the result. Note down your score before leaving this page.'),
    h('button', { class: 'primary', onclick: home }, 'Back to tests')));
}
