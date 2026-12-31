import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createTopicMap } from '../site/js/topic-map.js';

const data = JSON.parse(readFileSync(new URL('../site/data/topic-map.json', import.meta.url), 'utf8'));
const map = createTopicMap(data);

test('has every chapter of the 13 current NCERT books, numbered without gaps', () => {
  const expected = { bio: [19, 13], chem: [9, 10], math: [14, 13], phy: [14, 14] };
  for (const [subject, [class11, class12]] of Object.entries(expected)) {
    for (const [classNumber, count] of [[11, class11], [12, class12]]) {
      assert.deepEqual(
        map.chaptersOf(subject, classNumber).map((c) => c.number),
        Array.from({ length: count }, (_, i) => i + 1),
        `${subject} class ${classNumber}`,
      );
    }
  }
  assert.equal(data.chapters.length, 106);
});

test('ids are unique and agree with subject, class, chapter and section number', () => {
  const seen = new Set();
  for (const c of data.chapters) {
    assert.equal(c.id, `${c.subject}-${c.class}-${String(c.number).padStart(2, '0')}`);
    assert.ok(c.sections.length > 0, `${c.id} has no sections`);
    c.sections.forEach((s, i) => {
      assert.equal(s.number, `${c.number}.${i + 1}`);
      assert.equal(s.id, `${c.id}.${i + 1}`);
      assert.ok(!seen.has(s.id), `duplicate ${s.id}`);
      seen.add(s.id);
    });
  }
});

test('every section has a title, a syllabus flag and a page that never runs backwards', () => {
  for (const c of data.chapters) {
    let previous = 1;
    for (const s of c.sections) {
      assert.ok(s.title.trim(), s.id);
      assert.equal(typeof s.inSyllabus, 'boolean', s.id);
      assert.ok(Number.isInteger(s.page) && s.page >= previous, `${s.id} page ${s.page}`);
      previous = s.page;
    }
  }
});

test('page numbers match pages read directly from the books', () => {
  const pages = {
    'phy-11-07.8': 135, 'phy-12-10.3': 258, 'chem-12-04.6': 111,
    'chem-12-08.7': 245, 'math-11-10.5': 187, 'bio-12-07.3': 138,
  };
  for (const [id, page] of Object.entries(pages)) assert.equal(map.getSection(id).section.page, page, id);
});

test('records where the IAT syllabus and NCERT differ', () => {
  assert.equal(map.getSection('phy-11-04.2').section.inSyllabus, false); // Aristotle's fallacy
  assert.equal(map.getSection('phy-11-04.3').section.inSyllabus, true); // law of inertia
  assert.ok(map.getChapter('math-12-11').syllabusExtras.some((t) => /plane/.test(t)));
  assert.equal(map.getSection('math-11-08.6').section.supplementary, true); // infinite G.P.
});

test('studyPointer tells the student exactly what to open', () => {
  assert.equal(
    map.studyPointer('phy-11-07.8'),
    'Physics Class 11, Ch 7 Gravitation, 7.8 Escape Speed (p. 135)',
  );
});

test('unknown ids are rejected', () => {
  assert.throws(() => map.getChapter('phy-11-99'), /Unknown chapter id/);
  assert.throws(() => map.studyPointer('phy-11-07.99'), /Unknown section id/);
});
