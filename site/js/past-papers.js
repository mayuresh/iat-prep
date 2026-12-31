// Questions from the real IAT papers. They are IISER copyright, so they are not among this site's
// files: they are in Firestore, for signed-in people only, with a copy in this browser's IndexedDB.
// The site owner puts them there once, from the file made by tools/build_past_papers.py.
const FORMAT = 'iat-past-papers';
const PAPER_SIZE = 60;

/** Checks the text of a past-papers file and returns its questions. */
export function readPastPapers(text) {
  let data;
  try {
    data = JSON.parse(text);
  } catch {
    data = null;
  }
  if (data?.format !== FORMAT || !Array.isArray(data.questions)) {
    throw new Error('This is not the past papers file. Choose iat-past-papers.json.');
  }
  if (data.version !== 1) throw new Error('This past papers file needs a newer version of the app.');
  const valid = (q) => /^past-\d{4}-\d\d$/.test(q.id) && typeof q.section === 'string' && typeof q.stem === 'string'
    && q.options?.length === 4 && (q.answer === null || [0, 1, 2, 3].includes(q.answer));
  if (!data.questions.length || !data.questions.every(valid)) throw new Error('The past papers file is damaged.');
  return data.questions;
}

/** Years with a complete paper, newest first. */
export function paperYears(questions) {
  const sizes = new Map();
  for (const q of questions) sizes.set(q.year, (sizes.get(q.year) ?? 0) + 1);
  return [...sizes].filter(([, n]) => n === PAPER_SIZE).map(([year]) => year).sort((a, b) => b - a);
}

/** { chapterId: number of past questions that can be scored } */
export function countByChapter(questions) {
  const counts = {};
  for (const q of questions) {
    if (q.answer === null) continue;
    const chapter = q.section.split('.')[0];
    counts[chapter] = (counts[chapter] ?? 0) + 1;
  }
  return counts;
}

function database(mode, action) {
  return new Promise((resolve, reject) => {
    const open = indexedDB.open('iat', 1);
    open.onupgradeneeded = () => open.result.createObjectStore('files');
    open.onerror = () => reject(open.error);
    open.onsuccess = () => {
      const transaction = open.result.transaction('files', mode);
      const request = action(transaction.objectStore('files'));
      transaction.oncomplete = () => { open.result.close(); resolve(request.result); };
      transaction.onerror = transaction.onabort = () => { open.result.close(); reject(transaction.error); };
    };
  });
}

const isList = (value) => Array.isArray(value) && value.length > 0;

/**
 * Uses this browser's copy unless the account has a newer version.
 * cloud: { version(): string or null, papers(): question list }
 * copy: { load(): { version, questions } or undefined, save(value) }
 */
export async function loadPastPapers(cloud, copy = browserCopy) {
  let saved = await copy.load().catch((error) => { console.error(error); });
  if (isList(saved)) saved = { version: null, questions: saved }; // saved by an earlier release
  try {
    const version = await cloud.version();
    if (version && version !== saved?.version) {
      const questions = await cloud.papers();
      saved = { version, questions };
      await copy.save(saved).catch((error) => { console.error(error); }); // works without a copy, only slower
    }
  } catch (error) {
    console.error(error);
  }
  return saved?.questions ?? [];
}

const browserCopy = {
  load: () => database('readonly', (store) => store.get('past-papers')),
  save: (value) => database('readwrite', (store) => store.put(value, 'past-papers')),
};
