// Lookups over site/data/topic-map.json. Questions, mistake pointers and the
// readiness heatmap all refer to topics by the ids defined there:
//   chapter "phy-11-07"  (subject-class-chapter)
//   section "phy-11-07.8" (NCERT section 7.8)

// Opening sections that teach nothing testable. tools/question_bank.py has the same rule.
const PREAMBLE = /^((General )?Introduction|What do we Know\?)$/;

export function createTopicMap(data) {
  const subjectNames = new Map(data.subjects.map((s) => [s.id, s.name]));
  const chapters = new Map();
  const sections = new Map();
  for (const chapter of data.chapters) {
    chapters.set(chapter.id, chapter);
    for (const section of chapter.sections) sections.set(section.id, { chapter, section });
  }

  // Unknown ids throw: a mistyped id in the question bank should fail loudly
  // rather than silently drop a question from the heatmap.
  function getChapter(id) {
    const chapter = chapters.get(id);
    if (!chapter) throw new Error(`Unknown chapter id: ${id}`);
    return chapter;
  }

  function getSection(id) {
    const entry = sections.get(id);
    if (!entry) throw new Error(`Unknown section id: ${id}`);
    return entry;
  }

  // File codes look like "keph203": the digit after the letters is the volume.
  const volumeOf = (chapter) => chapter.ncertFile[4];
  const twoVolumes = new Set(
    data.chapters.filter((c) => volumeOf(c) === '2').map((c) => c.ncertFile.slice(0, 4)),
  );
  const partOf = (chapter) =>
    (twoVolumes.has(chapter.ncertFile.slice(0, 4)) ? { 1: 'I', 2: 'II' }[volumeOf(chapter)] : null);

  return {
    subjects: data.subjects,
    getChapter,
    getSection,

    allChapters: () => data.chapters,

    /** The sections that count towards readiness: in the IAT syllabus, and not just an introduction. */
    topicsOf: (chapterId) => getChapter(chapterId).sections.filter((s) => s.inSyllabus && !PREAMBLE.test(s.title)),

    chaptersOf(subject, classNumber) {
      return data.chapters.filter(
        (c) => c.subject === subject && (classNumber === undefined || c.class === classNumber),
      );
    },

    /** Where to find a section in the printed NCERT books. */
    studySource(sectionId) {
      const { chapter, section } = getSection(sectionId);
      const part = partOf(chapter);
      return {
        book: `NCERT ${subjectNames.get(chapter.subject)}, Class ${chapter.class}${part ? `, Part ${part}` : ''}`,
        chapter: `Chapter ${chapter.number}: ${chapter.title}`,
        section: `Section ${section.number}: ${section.title}`,
        page: section.page,
      };
    },
  };
}
