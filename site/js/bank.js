// Loads question files. bank/index.json lists { chapterId: number of questions }.
async function getJson(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`Could not load ${path} (${response.status})`);
  return response.json();
}

export const loadTopicMap = () => getJson('data/topic-map.json');
export const loadBankIndex = () => getJson('bank/index.json');

export async function loadQuestions(chapterIds) {
  const files = await Promise.all(chapterIds.map((id) => getJson(`bank/${id}.json`)));
  return files.flat();
}
