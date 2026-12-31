// Checks every question file, so a malformed question cannot reach the site.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import katex from '../site/vendor/katex/katex.mjs';
import '../site/vendor/katex/contrib/mhchem.mjs';
import { createTopicMap } from '../site/js/topic-map.js';
import { parseContent } from '../site/js/content.js';

const site = new URL('../site/', import.meta.url);
const json = (path) => JSON.parse(readFileSync(new URL(path, site), 'utf8'));
const map = createTopicMap(json('data/topic-map.json'));
const index = json('bank/index.json');
const files = readdirSync(new URL('bank/', site)).filter((f) => f !== 'index.json');

test('bank/index.json lists exactly the question files, with correct counts', () => {
  assert.deepEqual(index, Object.fromEntries(files.map((f) => [f.replace('.json', ''), json(`bank/${f}`).length])));
});

test('every question is complete and valid', () => {
  const ids = new Set();
  for (const file of files) {
    for (const q of json(`bank/${file}`)) {
      assert.ok(!ids.has(q.id), `duplicate id ${q.id}`);
      ids.add(q.id);
      assert.equal(map.getSection(q.section).chapter.id, file.replace('.json', ''), q.id);
      assert.ok([1, 2, 3].includes(q.difficulty), `${q.id} difficulty`);
      assert.ok(q.source, `${q.id} source`);
      assert.equal(new Set(q.options).size, 4, `${q.id} needs 4 different options`);
      assert.ok(Number.isInteger(q.answer) && q.answer >= 0 && q.answer < 4, `${q.id} answer`);
      assert.ok(q.stem.trim() && q.solution.trim(), `${q.id} needs a stem and a worked solution`);
      if (q.extraTopic) {
        assert.ok(map.getSection(q.section).chapter.syllabusExtras.includes(q.extraTopic), `${q.id} extraTopic`);
      }
      if (q.figure) {
        assert.ok(existsSync(new URL(q.figure.src, site)), `${q.id} figure is missing`);
        assert.ok(q.figure.alt, `${q.id} figure needs alt text`);
      }
      for (const text of [q.stem, ...q.options, q.solution]) {
        for (const token of parseContent(text)) {
          if (token.type === 'math') assert.doesNotThrow(() => katex.renderToString(token.value, { strict: 'error' }), q.id);
          else if (token.type === 'text') assert.ok(!/\$|\[\[/.test(token.value), `${q.id} has unclosed markup`);
        }
      }
    }
  }
});

test('every topic that counts towards readiness can be completed: at least 3 questions', () => {
  const have = {};
  for (const q of files.flatMap((f) => json(`bank/${f}`))) if (!q.extraTopic) have[q.section] = (have[q.section] ?? 0) + 1;
  const short = map.allChapters().flatMap((c) => map.topicsOf(c.id)).filter((s) => (have[s.id] ?? 0) < 3).map((s) => s.id);
  assert.deepEqual(short, []);
});
