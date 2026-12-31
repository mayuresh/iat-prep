import { h } from './dom.js';
import { buildFullMock, buildCustomTest, fullMockShortfall, SECONDS_PER_QUESTION } from './test-builder.js';

export function showBuilder(show, { map, counts, attempts, begin, review }) {
  const chosen = new Set();
  const message = h('p', { class: 'error', role: 'alert' });
  const shortfall = fullMockShortfall(counts);
  const name = Object.fromEntries(map.subjects.map((s) => [s.id, s.name]));

  async function start(button, chapterIds, build) {
    button.disabled = true;
    message.textContent = '';
    try {
      await begin(chapterIds, build);
    } catch (error) {
      console.error(error);
      message.textContent = `The test could not start: ${error.message}`;
      button.disabled = false;
    }
  }

  const fullButton = h('button', {
    class: 'primary',
    disabled: shortfall.length > 0,
    onclick: () => start(fullButton, Object.keys(counts), (questions, seen) => buildFullMock(questions, { seen })),
  }, 'Start full mock');

  const howMany = h('select', { id: 'how-many', onchange: update });
  const summary = h('span', { class: 'muted' });
  const customButton = h('button', {
    class: 'primary',
    onclick: () => {
      const chapters = [...chosen];
      const count = Number(howMany.value);
      const title = chapters.length === 1 ? map.getChapter(chapters[0]).title : 'Custom test';
      start(customButton, chapters, (questions, seen) => buildCustomTest(questions, { chapters, count, title, seen }));
    },
  }, 'Start custom test');

  function available() {
    return [...chosen].reduce((sum, id) => sum + counts[id], 0);
  }

  function refreshChoices() {
    const total = available();
    const before = Number(howMany.value) || 10;
    const sizes = [5, 10, 15, 20, 30, 45, 60].filter((n) => n < total);
    if (total) sizes.push(Math.min(total, 60));
    const unique = [...new Set(sizes)];
    howMany.replaceChildren(...unique.map((n) => h('option', { value: n }, String(n))));
    if (unique.length) howMany.value = String(unique.findLast((n) => n <= before) ?? unique[0]);
    update();
  }

  function update() {
    const count = Number(howMany.value) || 0;
    howMany.disabled = customButton.disabled = count === 0;
    summary.textContent = count
      ? `${(count * SECONDS_PER_QUESTION) / 60} minutes, ${count * 4} marks`
      : 'Select at least one chapter';
  }

  function chapterRow(chapter) {
    const count = counts[chapter.id] ?? 0;
    return h('label', { class: count ? null : 'empty' },
      h('input', {
        type: 'checkbox',
        value: chapter.id,
        disabled: !count,
        onchange: (e) => {
          if (e.target.checked) chosen.add(chapter.id);
          else chosen.delete(chapter.id);
          refreshChoices();
        },
      }),
      h('span', {}, `${chapter.number}. ${chapter.title}`),
      h('span', { class: 'count' }, count || 'none yet'));
  }

  function subjectBlock(subject) {
    const total = map.chaptersOf(subject.id).reduce((sum, c) => sum + (counts[c.id] ?? 0), 0);
    const list = h('div', { class: 'chapters' }, [11, 12].flatMap((n) => [
      h('h3', {}, `Class ${n}`), ...map.chaptersOf(subject.id, n).map(chapterRow),
    ]));
    const setAll = (on) => {
      for (const box of list.querySelectorAll('input:enabled')) {
        box.checked = on;
        if (on) chosen.add(box.value);
        else chosen.delete(box.value);
      }
      refreshChoices();
    };
    return h('details', { class: 'subject' },
      h('summary', {}, `${subject.name} (${total} question${total === 1 ? '' : 's'})`),
      h('div', { class: 'row' },
        h('button', { type: 'button', onclick: () => setAll(true) }, 'Select all'),
        h('button', { type: 'button', onclick: () => setAll(false) }, 'Clear')),
      list);
  }

  function pastTest(attempt) {
    const button = h('button', {
      onclick: async () => {
        button.disabled = true;
        message.textContent = '';
        try {
          await review(attempt);
        } catch (error) {
          console.error(error);
          message.textContent = `The review could not open: ${error.message}`;
          button.disabled = false;
        }
      },
    }, 'Review answers');
    const when = new Date(attempt.submittedAt).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' });
    return h('li', {},
      h('span', {}, h('strong', {}, attempt.title), h('br'), h('span', { class: 'muted' }, when)),
      h('span', { class: 'score' }, `${attempt.score.marks} / ${attempt.score.max}`),
      button);
  }

  show(h('div', { class: 'page' },
    h('h1', {}, 'IAT Prep'),
    h('p', { class: 'muted' }, '+4 for a correct answer, −1 for a wrong one, 0 if left blank.'),
    message,
    h('section', { class: 'panel' },
      h('h2', {}, 'Full mock test'),
      h('p', {}, '60 questions, 15 from each subject, in 180 minutes.'),
      shortfall.length > 0 && h('p', { class: 'muted' }, 'Not available yet. Questions so far: ',
        `${shortfall.map((s) => `${name[s.subject]} ${s.have} of ${s.need}`).join(', ')}.`),
      fullButton),
    h('section', { class: 'panel' },
      h('h2', {}, 'Custom test'),
      h('p', {}, 'Pick chapters from any subjects. You get 3 minutes per question, the same pace as the real exam.'),
      ...map.subjects.map(subjectBlock),
      h('div', { class: 'row subject' },
        h('label', { for: 'how-many' }, 'Questions'), howMany, summary, customButton)),
    attempts.length > 0 && h('section', { class: 'panel' },
      h('h2', {}, 'Past tests'),
      h('ul', { class: 'past' }, [...attempts].sort((a, b) => b.submittedAt - a.submittedAt).map(pastTest)))));
  refreshChoices();
}
