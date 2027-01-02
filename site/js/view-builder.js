import { h } from './dom.js';
import {
  buildFullMock, buildPastPaper, buildChosenPaper, fullMockShortfall, shareOut, chapterOf, SECONDS_PER_QUESTION,
} from './test-builder.js';
import { formatScore } from './readiness.js';
import { paperYears, countByChapter } from './past-papers.js';

const PAPER = 60;
const sum = (numbers) => numbers.reduce((a, b) => a + b, 0);

export function showBuilder(show, { progress, openReadiness, openMistakes, user, synced, signOut, map, counts, attempts, past, owner, storePast, begin, review }) {
  const message = h('p', { class: 'error', role: 'alert' });

  /** Runs an action from a button, showing any failure at the top of the page. */
  async function run(button, what, action) {
    button.disabled = true;
    message.textContent = '';
    try {
      await action();
    } catch (error) {
      console.error(error);
      message.textContent = `${what}: ${error.message}`;
      message.scrollIntoView({ block: 'center' });
      button.disabled = false;
    }
  }

  show(h('div', { class: 'page' },
    h('header', { class: 'row top' }, h('h1', {}, 'IAT Prep'),
      h('span', { class: 'muted' }, user.name || user.email),
      h('button', { onclick: signOut }, 'Sign out')),
    h('p', { class: 'muted' }, '+4 for a correct answer, −1 for a wrong one, 0 if left blank.'),
    !synced && h('p', { class: 'error' }, 'Your account cannot be reached, so tests taken on other devices may be missing. New results are kept on this device until it can.'),
    message,
    h('section', { class: 'panel row' },
      h('div', { class: 'grow' }, h('h2', {}, 'Readiness'),
        h('p', { class: 'score-line' }, h('strong', {}, formatScore(progress.score)), ` of ${progress.outOf} chapters`)),
      h('a', { href: '#readiness', onclick: (e) => { e.preventDefault(); openReadiness(); } }, 'Readiness overview'),
      attempts.length > 0 && h('a', { href: '#mistakes', onclick: (e) => { e.preventDefault(); openMistakes(); } }, 'Learn from mistakes')),
    pastPapers(),
    mock(),
    ownPaper(),
    attempts.length > 0 && h('section', { class: 'panel' },
      h('h2', {}, 'Tests taken'),
      h('ul', { class: 'past' }, [...attempts].sort((a, b) => b.submittedAt - a.submittedAt).map(takenTest)),
      h('p', {}, h('button', { onclick: download }, 'Download my results')))));

  function download() {
    const url = URL.createObjectURL(new Blob([JSON.stringify(attempts, null, 1)], { type: 'application/json' }));
    h('a', { href: url, download: 'iat-results.json' }).click();
    setTimeout(() => URL.revokeObjectURL(url), 10_000);
  }

  function pastPapers() {
    const seen = new Set(attempts.flatMap((a) => a.answers.map((x) => x.questionId)));
    const years = paperYears(past);
    const historyOf = (year) => {
      const taken = attempts.filter((a) => a.title === `IAT ${year} paper`);
      if (taken.length) return `Taken ${taken.length === 1 ? 'once' : `${taken.length} times`}. Best score: ${Math.max(...taken.map((a) => a.score.marks))}.`;
      const met = past.filter((q) => q.year === year && seen.has(q.id)).length;
      return met ? `Not taken yet. You have met ${met} of its questions in other tests.` : 'Not taken yet.';
    };
    const history = h('span', { class: 'muted', role: 'status' });
    const showHistory = () => { history.textContent = historyOf(Number(select.value)); };
    const select = h('select', { id: 'past-year', onchange: showHistory }, years.map((year) => h('option', { value: year }, year)));
    const button = h('button', {
      class: 'primary',
      onclick: () => run(button, 'The test could not start', () =>
        begin([], (questions) => buildPastPaper(questions, Number(select.value)))),
    }, 'Start paper');
    if (years.length) showHistory();
    return h('section', { class: 'panel' },
      h('h2', {}, 'Previous year paper'),
      h('p', {}, 'Choose a year. You get the 60 questions asked that year, in 180 minutes.'),
      years.length ? h('div', { class: 'row' }, h('label', { for: 'past-year' }, 'Year'), select, button, history)
        : h('p', { class: 'muted' }, 'Previous year questions are not available yet.'),
      owner && ownerTools(years.length > 0));
  }

  // Only the site owner sees this.
  function ownerTools(stored) {
    const file = h('input', {
      type: 'file', accept: '.json,application/json', id: 'past-file',
      onchange: () => file.files[0] && run(file, 'The questions could not be stored', () => storePast(file.files[0])),
    });
    return h('details', { class: 'subject', open: !stored },
      h('summary', {}, stored ? 'Owner: replace the stored questions' : 'Owner: store the questions'),
      h('p', {}, 'Choose iat-past-papers.json. Everyone who signs in can then use the questions.'),
      h('div', { class: 'row' }, h('label', { for: 'past-file' }, 'Questions file'), file));
  }

  function mock() {
    const shortfall = fullMockShortfall(counts);
    const name = Object.fromEntries(map.subjects.map((s) => [s.id, s.name]));
    const button = h('button', {
      class: 'primary',
      disabled: shortfall.length > 0,
      onclick: () => run(button, 'The test could not start', () =>
        begin(Object.keys(counts), (questions, seen) => buildFullMock(questions, { seen }))),
    }, 'Start mock paper');
    return h('section', { class: 'panel' },
      h('h2', {}, 'Mock paper'),
      h('p', {}, '60 questions in 180 minutes, 15 from each subject, picked at random. ',
        past.length ? 'Mixes past-paper questions with new ones.' : 'Uses new questions only for now.'),
      shortfall.length > 0 && h('p', { class: 'muted' }, 'Not available yet. Questions so far: ',
        `${shortfall.map((s) => `${name[s.subject]} ${s.have} of ${s.need}`).join(', ')}.`),
      button);
  }

  // One number per chapter is the whole choice. A subject's number is the sum of its chapters;
  // typing it shares that many questions over the ticked chapters, or over all if none is ticked.
  function ownPaper() {
    const pastCounts = countByChapter(past);
    let withPast = past.length > 0;
    const available = (id) => (counts[id] ?? 0) + (withPast ? pastCounts[id] ?? 0 : 0);
    const rows = new Map(); // chapterId -> { box, input, count }
    const subjectInputs = new Map();
    const status = h('p', { class: 'total', role: 'status' });
    const startButton = h('button', { class: 'primary', onclick: start });
    const fillButton = h('button', { type: 'button', onclick: fill }, 'Fill up to 60');
    const planned = (id) => Number(rows.get(id).input.value) || 0;
    const total = () => sum([...rows.keys()].map(planned));
    const idsOf = (subject) => map.chaptersOf(subject).map((c) => c.id);

    function setNumber(id, n) {
      const { box, input } = rows.get(id);
      const others = total() - planned(id);
      const value = Math.max(0, Math.min(Math.floor(n) || 0, available(id), PAPER - others));
      input.value = value || '';
      if (value) box.checked = true;
    }

    function setPlan(plan) {
      for (const [id, n] of Object.entries(plan)) rows.get(id).input.value = n || '';
    }

    function setSubject(subject, n) {
      const ids = idsOf(subject);
      const others = total() - sum(ids.map(planned));
      const wanted = Math.max(0, Math.min(Math.floor(n) || 0, PAPER - others));
      const ticked = ids.filter((id) => rows.get(id).box.checked);
      setPlan(Object.fromEntries(ids.map((id) => [id, 0])));
      setPlan(shareOut(wanted, (ticked.length ? ticked : ids).map((id) => ({ id, available: available(id) }))));
      update();
    }

    // Tops up the chapters already in use; if they run out or there are none, uses all chapters.
    function fill() {
      const as = (id) => ({ id, available: available(id), start: planned(id) });
      const all = [...rows.keys()];
      const used = all.filter((id) => planned(id) || rows.get(id).box.checked);
      if (used.length) setPlan(shareOut(PAPER, used.map(as)));
      if (total() < PAPER) setPlan(shareOut(PAPER, all.map(as)));
      update();
    }

    function clear() {
      for (const { box, input } of rows.values()) { box.checked = false; input.value = ''; }
      update();
    }

    function start() {
      const plan = Object.fromEntries([...rows.keys()].map((id) => [id, planned(id)]).filter(([, n]) => n));
      const ids = Object.keys(plan);
      const title = ids.length === 1 ? map.getChapter(ids[0]).title : 'My paper';
      const wantPast = withPast;
      run(startButton, 'The test could not start', () => begin(ids.filter((id) => counts[id]), (questions, seen) =>
        buildChosenPaper(questions.filter((q) => plan[chapterOf(q)] && (wantPast || q.source !== 'past')), plan, { title, seen })));
    }

    function update() {
      for (const [subject, input] of subjectInputs) input.value = sum(idsOf(subject).map(planned)) || '';
      for (const [id, { count }] of rows) count.textContent = `of ${available(id)}`;
      const n = total();
      status.textContent = n === PAPER ? '60 of 60 questions chosen. 180 minutes, 240 marks.'
        : `${n} of 60 questions chosen.${n ? ` A test with ${n} would take ${(n * SECONDS_PER_QUESTION) / 60} minutes.` : ''}`;
      startButton.textContent = n && n < PAPER ? `Start with ${n} question${n === 1 ? '' : 's'}` : 'Start 60-question paper';
      startButton.disabled = n === 0;
      fillButton.disabled = n === PAPER;
    }

    function chapterRow(chapter) {
      const box = h('input', {
        type: 'checkbox', id: `tick-${chapter.id}`,
        onchange: () => { if (!box.checked) { rows.get(chapter.id).input.value = ''; update(); } },
      });
      const input = h('input', {
        type: 'number', min: 0, max: PAPER, inputmode: 'numeric', placeholder: 0, 'aria-label': `Questions from ${chapter.title}`,
        onchange: () => { setNumber(chapter.id, input.value); update(); },
      });
      const count = h('span', { class: 'count' });
      rows.set(chapter.id, { box, input, count });
      return h('div', { class: 'chapter' }, box, h('label', { for: box.id }, `${chapter.number}. ${chapter.title}`), input, count);
    }

    function subjectBlock(subject) {
      const input = h('input', {
        type: 'number', min: 0, max: PAPER, inputmode: 'numeric', placeholder: 0, id: `subject-${subject.id}`,
        onchange: () => setSubject(subject.id, input.value),
      });
      subjectInputs.set(subject.id, input);
      return h('div', { class: 'subject' },
        h('div', { class: 'row' }, h('label', { for: input.id }, h('strong', {}, subject.name)), input,
          h('span', { class: 'muted' }, 'questions')),
        h('details', {}, h('summary', {}, 'Choose chapters'),
          h('div', { class: 'chapters' }, [11, 12].flatMap((n) => [
            h('h3', {}, `Class ${n}`), ...map.chaptersOf(subject.id, n).map(chapterRow),
          ]))));
    }

    const section = h('section', { class: 'panel' },
      h('h2', {}, 'Choose subjects and chapters'),
      h('p', {}, 'Type how many questions you want from each subject. They are shared over the chapters you tick, or over all of them if you tick none. ',
        'You can also type a number for each chapter.'),
      past.length > 0 && h('p', {}, h('label', {}, h('input', {
        type: 'checkbox', checked: true,
        onchange: (e) => {
          withPast = e.target.checked;
          for (const id of rows.keys()) if (planned(id) > available(id)) setNumber(id, available(id));
          update();
        },
      }), ' Include past-paper questions')),
      ...map.subjects.map(subjectBlock),
      h('div', { class: 'subject' }, status,
        h('div', { class: 'row' }, startButton, fillButton, h('button', { type: 'button', onclick: clear }, 'Clear'))));
    update();
    return section;
  }

  function takenTest(attempt) {
    const button = h('button', {
      onclick: () => run(button, 'The review could not open', () => review(attempt)),
    }, 'Review answers');
    const when = new Date(attempt.submittedAt).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' });
    return h('li', {},
      h('span', {}, h('strong', {}, attempt.title), h('br'), h('span', { class: 'muted' }, when)),
      h('span', { class: 'score' }, `${attempt.score.marks} / ${attempt.score.max}`),
      button);
  }
}
