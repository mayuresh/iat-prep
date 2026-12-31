import { h } from './dom.js';
import { formatScore, RIGHT_NEEDED } from './readiness.js';
import { SECONDS_PER_QUESTION } from './test-builder.js';

const SUBJECTS = ['phy', 'chem', 'math', 'bio'];
const CLASSES = [11, 12];
const STATE_NAMES = { new: 'Not started', started: 'In progress', complete: 'Complete' };
const plural = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;

export function showReadiness(show, props) {
  if (props.chapterId) showChapter(show, props);
  else showOverview(show, props);
}

// 0 = not started, 1 = started, 2 = up to half, 3 = over half, 4 = complete
const levelOf = ({ state, score }) => (state === 'complete' ? 4 : state === 'new' ? 0 : score === 0 ? 1 : score <= 0.5 ? 2 : 3);
const LEVELS = ['Not started', 'Started, no topic complete', 'Up to half the topics', 'More than half', 'Complete'];

function showOverview(show, { map, progress, open, home }) {
  const columns = SUBJECTS.flatMap((id) => CLASSES.map((n) => ({
    name: `${n}th Std. ${map.subjects.find((s) => s.id === id).name}`,
    chapters: map.chaptersOf(id, n),
  })));
  const rows = Math.max(...columns.map((c) => c.chapters.length));

  function cell(chapter) {
    if (!chapter) return h('td', {});
    const p = progress.chapters.get(chapter.id);
    return h('td', {}, h('button', { class: `chapter-cell level-${levelOf(p)}`, onclick: () => open(chapter.id) },
      h('span', {}, chapter.title),
      h('span', { class: 'topics' }, p.state === 'complete' ? `✓ ${plural(p.total, 'topic')}` : `${p.done} of ${plural(p.total, 'topic')}`)));
  }

  show(h('div', { class: 'page wide' },
    h('header', { class: 'row top' }, h('h1', {}, 'Readiness overview'), h('button', { onclick: home }, 'Back to tests')),
    h('p', { class: 'big' }, formatScore(progress.score), h('span', { class: 'of' }, ` of ${progress.outOf}`)),
    h('p', { class: 'muted' }, 'Each chapter is worth 1. A chapter with 4 topics gives 0.25 for each completed topic. ',
      `A topic is complete when you have ${RIGHT_NEEDED} different questions right and at least 70% of your latest answers right. `,
      'Click a chapter to see its topics.'),
    h('ul', { class: 'levels', 'aria-label': 'Colours' }, LEVELS.map((name, i) => h('li', {}, h('span', { class: `swatch level-${i}` }), name))),
    h('div', { class: 'scroll' }, h('table', { class: 'overview' },
      h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, 'Ch.'), columns.map((c) => h('th', { scope: 'col' }, c.name,
        h('span', { class: 'muted' }, `${formatScore(c.chapters.reduce((sum, x) => sum + progress.chapters.get(x.id).score, 0))} of ${c.chapters.length}`))))),
      h('tbody', {}, Array.from({ length: rows }, (_, i) =>
        h('tr', {}, h('th', { scope: 'row' }, i + 1), columns.map((c) => cell(c.chapters[i])))))))));
}

function showChapter(show, props) {
  const { map, chapterId, progress, open, test, markIncomplete } = props;
  const chapter = map.getChapter(chapterId);
  const p = progress.chapters.get(chapterId);
  const message = h('p', { class: 'error', role: 'alert' });
  const waiting = p.topics.filter((t) => t.state !== 'complete');
  const forTest = (waiting.length ? waiting : p.topics).map((t) => t.section.id);
  const minutes = (topics) => (topics * RIGHT_NEEDED * SECONDS_PER_QUESTION) / 60;

  async function start(button, ids, title) {
    button.disabled = true;
    message.textContent = '';
    try {
      await test(chapterId, ids, title);
    } catch (error) {
      console.error(error);
      message.textContent = `The test could not start: ${error.message}`;
      button.disabled = false;
    }
  }

  const question = h('p');
  const confirm = h('button', { class: 'primary' }, 'Mark as incomplete');
  const dialog = h('dialog', {}, h('h2', {}, 'Need more time on this?'), question,
    h('div', { class: 'row' }, confirm, h('button', { onclick: () => dialog.close() }, 'Cancel')));

  function askIncomplete(topics, name) {
    question.textContent = `${name} will go back to not started. To complete it again, you need ${RIGHT_NEEDED} right answers `
      + `${topics.length > 1 ? 'on each topic ' : ''}in new tests. Your past results are kept.`;
    confirm.onclick = () => {
      dialog.close();
      try {
        markIncomplete(topics.map((t) => t.section.id));
        open(chapterId);
      } catch (error) {
        message.textContent = `Not marked: ${error.message}`;
      }
    };
    dialog.showModal();
  }

  function topicRow(topic) {
    const { section, right, answered, state } = topic;
    const button = h('button', {
      'aria-label': `Test ${section.title}`,
      onclick: () => start(button, [section.id], section.title),
    }, 'Test');
    const detail = !answered ? `${RIGHT_NEEDED} right answers needed`
      : `${right} right of ${answered} answered${state === 'complete' ? '' : right < RIGHT_NEEDED ? `, ${RIGHT_NEEDED} right needed` : ', 70% right needed'}`;
    return h('li', {},
      h('span', { class: `state ${state}` }, state === 'complete' ? '✓ Complete' : STATE_NAMES[state]),
      h('span', { class: 'grow' }, h('strong', {}, `${section.number} ${section.title}`), h('br'),
        h('span', { class: 'muted' }, `NCERT page ${section.page}. ${detail}.`)),
      answered > 0 && h('button', {
        'aria-label': `Mark ${section.title} as incomplete`, onclick: () => askIncomplete([topic], section.title),
      }, 'Mark as incomplete'),
      button);
  }

  const chapterButton = h('button', {
    class: 'primary', onclick: () => start(chapterButton, forTest, chapter.title),
  }, waiting.length ? 'Take chapter test' : 'Take chapter test again');
  const touched = p.topics.filter((t) => t.answered);
  show(h('div', { class: 'page' },
    h('header', { class: 'row top' }, h('h1', {}, `${chapter.number}. ${chapter.title}`),
      h('button', { onclick: () => open() }, 'Back to overview')),
    h('p', { class: 'muted' }, `${chapter.class}th Std. ${map.subjects.find((s) => s.id === chapter.subject).name}`),
    h('section', { class: 'panel' },
      h('p', { class: 'big' }, formatScore(p.score), h('span', { class: 'of' }, ' of 1')),
      h('p', {}, `${p.done} of ${plural(p.total, 'topic')} complete.`),
      h('div', { class: 'row' }, chapterButton,
        touched.length > 0 && h('button', { onclick: () => askIncomplete(touched, 'The whole chapter') }, 'Mark chapter as incomplete')),
      h('p', { class: 'muted' }, `The chapter test has ${plural(forTest.length * RIGHT_NEEDED, 'question')} on `,
        waiting.length ? `the ${plural(waiting.length, 'topic')} not complete yet` : 'all its topics', `, in ${minutes(forTest.length)} minutes.`),
      message),
    h('section', { class: 'panel' }, h('h2', {}, 'Topics'), h('ul', { class: 'past topic-list' }, p.topics.map(topicRow))),
    dialog));
}
