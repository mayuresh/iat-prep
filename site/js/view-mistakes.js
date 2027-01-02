import { h } from './dom.js';
import { REASONS, studyList, examHabits, flaggedQuestions } from './notes.js';

const plural = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;

export function showMistakes(show, { map, attempts, home, openChapter, review }) {
  const message = h('p', { class: 'error', role: 'alert' });
  const habits = examHabits(attempts);
  const flagged = flaggedQuestions(attempts);

  function studyRow({ section, extra, gaps }) {
    const source = map.studySource(section);
    const { chapter } = map.getSection(section);
    // `extra` names a syllabus topic that NCERT does not teach; old results only say that there is one.
    return h('li', {},
      h('span', { class: 'grow' },
        h('strong', {}, extra ? (extra === true ? `Extra syllabus topic in ${chapter.title}` : extra) : `${source.section}, page ${source.page}`), h('br'),
        h('span', { class: 'muted' }, extra ? `Not in NCERT. Look it up in R.D. Sharma, Class ${chapter.class}.` : `${source.chapter}. ${source.book}`)),
      h('span', {}, plural(gaps, 'question')),
      h('button', { 'aria-label': `Open chapter ${chapter.title}`, onclick: () => openChapter(chapter.id) }, 'Open chapter'));
  }

  function flagRow({ questionId, comment, attempt }) {
    const button = h('button', {
      'aria-label': `Review ${questionId}`,
      onclick: async () => {
        button.disabled = true;
        message.textContent = '';
        try {
          await review(attempt, questionId);
        } catch (error) {
          console.error(error);
          message.textContent = `The review could not open: ${error.message}`;
          button.disabled = false;
        }
      },
    }, 'See question');
    return h('li', {}, h('span', { class: 'grow' }, h('strong', {}, questionId), h('br'),
      h('span', {}, comment || 'No comment'), h('br'), h('span', { class: 'muted' }, attempt.title)), button);
  }

  const copied = h('span', { class: 'muted', role: 'status' });
  const copyText = flagged.map((f) => `${f.questionId}: ${f.comment || 'no comment'}`).join('\n');
  async function copy() {
    try {
      await navigator.clipboard.writeText(copyText);
      copied.textContent = 'Copied. Paste it in a message.';
    } catch {
      copied.textContent = 'This browser did not allow copying.';
    }
  }

  const topics = studyList(attempts);
  show(h('div', { class: 'page' },
    h('header', { class: 'row top' }, h('h1', {}, 'Learn from mistakes'), h('button', { onclick: home }, 'Back to tests')),
    message,
    h('section', { class: 'panel' }, h('h2', {}, 'Study list'),
      h('p', { class: 'muted' }, 'Topics where you said you did not know the concept. A topic leaves the list when you later get the same question right, or 3 questions on that topic.'),
      topics.length ? h('ul', { class: 'past' }, topics.map(studyRow)) : h('p', {}, 'Nothing here now.')),
    h('section', { class: 'panel' }, h('h2', {}, 'Exam habits'),
      h('p', { class: 'muted' }, 'Why your answers were wrong.'),
      habits.wrong > habits.untagged
        ? h('div', { class: 'scroll' }, h('table', { class: 'habits' },
          h('thead', {}, h('tr', {}, ['Reason', 'Last 5 tests', 'All tests'].map((t) => h('th', { scope: 'col' }, t)))),
          h('tbody', {}, habits.rows.filter((r) => r.all).map((r) => h('tr', {},
            h('td', {}, h('strong', {}, REASONS[r.reason].name), h('br'), h('span', { class: 'muted' }, REASONS[r.reason].tip)),
            h('td', {}, r.recent), h('td', {}, r.all))))))
        : h('p', {}, 'Nothing here yet. After a test, choose a reason under each wrong answer.'),
      habits.untagged > 0 && h('p', {}, `${plural(habits.untagged, 'wrong answer')} without a reason. Open a test under "Tests taken" to add them.`)),
    h('section', { class: 'panel' }, h('h2', {}, 'Flagged questions'),
      flagged.length ? [h('ul', { class: 'past' }, flagged.map(flagRow)),
        h('div', { class: 'row' }, h('button', { onclick: copy }, 'Copy list'), copied)]
        : h('p', {}, 'None. If an answer or a question looks wrong to you, flag it in the review after a test.'))));
}
