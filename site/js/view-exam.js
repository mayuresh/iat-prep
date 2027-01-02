import { h, content, formatTime } from './dom.js';
import { goTo, choose, setMarked, statusOf, countStatuses, remainingMs, isExpired } from './exam-session.js';

const STATUS_NAMES = {
  answered: 'Answered',
  'not-answered': 'Not answered',
  'not-visited': 'Not visited',
  marked: 'Marked for review',
  'answered-marked': 'Answered and marked (will be scored)',
};
const LOW_TIME_MS = 5 * 60 * 1000;

export function showExam(show, { session, byId, map, save, finish }) {
  const { items } = session;
  const subjects = map.subjects.filter((s) => items.some((i) => i.subject === s.id));
  const timer = h('div', { class: 'timer', role: 'timer', 'aria-label': 'Time left' });
  const tabs = h('nav', { class: 'tabs', 'aria-label': 'Subjects' });
  const question = h('section', { class: 'question', tabindex: '-1' });
  const palette = h('div', { class: 'palette' });
  const legend = h('ul', { class: 'legend' });
  const warning = h('p', { class: 'error', role: 'alert' });
  const submitText = h('p');
  const dialog = h('dialog', {},
    h('h2', {}, 'Submit the test?'),
    submitText,
    h('div', { class: 'row' },
      h('button', { class: 'primary', onclick: end }, 'Submit test'),
      h('button', { onclick: () => dialog.close() }, 'Keep working')));
  const leaveDialog = h('dialog', {},
    h('h2', {}, 'Leave this test?'),
    h('p', {}, 'Are you sure? If you leave, the test ends and your answers are not saved or marked.'),
    h('p', { class: 'muted' }, 'The clock is still running.'),
    h('div', { class: 'row' },
      h('button', { class: 'primary', onclick: () => leaveDialog.close() }, 'Continue the test'),
      h('button', { onclick: leave }, 'OK, leave')));
  let onLeave = null;
  let ended = false;

  function persist() {
    warning.textContent = save() ? '' : 'This browser is not saving your progress. Do not reload or close this page.';
  }

  function stop() {
    ended = true;
    clearInterval(ticker);
    document.removeEventListener('keydown', onKey);
    document.removeEventListener('visibilitychange', tick);
  }

  function end() {
    if (ended) return;
    stop();
    finish();
  }

  /** Ends the test without a result. */
  function leave() {
    if (ended) return;
    stop();
    onLeave();
  }

  function tick() {
    const now = Date.now();
    if (isExpired(session, now)) return end();
    const left = remainingMs(session, now);
    timer.textContent = formatTime(Math.ceil(left / 1000));
    timer.classList.toggle('low', left <= LOW_TIME_MS);
  }

  function move(index) {
    goTo(session, index, Date.now());
    persist();
    drawQuestion();
    drawPalette();
    question.scrollTop = 0;
    question.focus({ preventScroll: true });
  }
  const next = () => move((session.current + 1) % items.length);

  function pick(optionIndex) {
    choose(session, optionIndex, Date.now());
    persist();
    drawPalette();
  }

  function clear() {
    choose(session, null, Date.now());
    persist();
    drawQuestion();
    drawPalette();
  }

  function toggleMark() {
    const item = items[session.current];
    setMarked(session, !item.marked);
    if (item.marked) return next();
    persist();
    drawQuestion();
    drawPalette();
  }

  function drawQuestion() {
    const item = items[session.current];
    const q = byId.get(item.questionId);
    question.replaceChildren(
      h('h2', {}, `Question ${session.current + 1} of ${items.length}`),
      h('div', { class: 'stem' }, content(q.stem, q)),
      ...(q.figure ? [h('img', { src: q.figure.src, alt: q.figure.alt })] : []),
      h('fieldset', { class: 'options', 'aria-label': 'Options' }, item.order.map((optionIndex, i) =>
        h('label', {},
          h('input', {
            type: 'radio', name: 'option', checked: item.chosen === optionIndex, onchange: () => pick(optionIndex),
          }),
          h('strong', {}, 'ABCD'[i]),
          h('span', { class: 'text' }, content(q.options[optionIndex], q))))));
    markButton.textContent = item.marked ? 'Remove review mark' : 'Mark for review & next';
  }

  function drawPalette() {
    const currentSubject = items[session.current].subject;
    tabs.replaceChildren(...subjects.map((s) => h('button', {
      'aria-current': String(s.id === currentSubject),
      onclick: () => move(items.findIndex((i) => i.subject === s.id)),
    }, s.name)));
    palette.replaceChildren(...items.flatMap((item, i) => (item.subject !== currentSubject ? [] : [h('button', {
      class: `cell ${statusOf(item)}`,
      'aria-current': String(i === session.current),
      'aria-label': `Question ${i + 1}, ${STATUS_NAMES[statusOf(item)]}`,
      onclick: () => move(i),
    }, String(i + 1))])));
    const counts = countStatuses(session);
    legend.replaceChildren(...Object.entries(STATUS_NAMES).map(([status, label]) =>
      h('li', {}, h('span', { class: `key ${status}` }, String(counts[status])), ` ${label}`)));
  }

  function confirmSubmit() {
    const counts = countStatuses(session);
    const answered = counts.answered + counts['answered-marked'];
    submitText.textContent = `You have answered ${answered} of ${items.length} questions. ` +
      'You cannot change answers after submitting.';
    dialog.showModal();
  }

  // Shortcuts: A-D choose an option, left/right arrows move.
  function onKey(event) {
    if (dialog.open || leaveDialog.open || event.target.closest?.('#nav') || event.ctrlKey || event.metaKey || event.altKey) return;
    const option = 'abcd'.indexOf(event.key.toLowerCase());
    if (event.key.length === 1 && option >= 0) {
      question.querySelectorAll('input')[option].click();
    } else if (event.target.type !== 'radio' && event.key === 'ArrowRight') next();
    else if (event.target.type !== 'radio' && event.key === 'ArrowLeft') move(session.current - 1 < 0 ? items.length - 1 : session.current - 1);
  }

  const markButton = h('button', { onclick: toggleMark });
  const ticker = setInterval(tick, 500);
  document.addEventListener('keydown', onKey);
  document.addEventListener('visibilitychange', tick); // timers slow down in background tabs

  drawQuestion();
  drawPalette();
  show(h('div', { class: 'exam' },
    h('header', { class: 'exam-head' }, h('h1', {}, session.title), tabs, timer),
    question,
    h('aside', { class: 'side', 'aria-label': 'Question palette' }, palette, legend, warning),
    h('footer', { class: 'exam-foot' },
      markButton,
      h('button', { onclick: clear }, 'Clear response'),
      h('button', { class: 'primary', onclick: next }, 'Save & next'),
      h('button', { class: 'end', onclick: confirmSubmit }, 'Submit test')),
    dialog, leaveDialog));
  persist();
  tick();
  return {
    ended: () => ended,
    /** Asks whether to leave, and calls `then` only if the answer is yes. */
    confirmLeave(then) {
      onLeave = then;
      leaveDialog.showModal();
    },
  };
}
