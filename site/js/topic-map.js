// Lookups over site/data/topic-map.json. Questions, mistake pointers and the
// readiness heatmap all refer to topics by the ids defined there:
//   chapter "phy-11-07"  (subject-class-chapter)
//   section "phy-11-07.8" (NCERT section 7.8)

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

  return {
    subjects: data.subjects,
    getChapter,
    getSection,

    chaptersOf(subject, classNumber) {
      return data.chapters.filter(
        (c) => c.subject === subject && (classNumber === undefined || c.class === classNumber),
      );
    },

    /** What to study, e.g. "Physics Class 11, Ch 7 Gravitation, 7.8 Escape Speed (p. 135)" */
    studyPointer(sectionId) {
      const { chapter, section } = getSection(sectionId);
      return `${subjectNames.get(chapter.subject)} Class ${chapter.class}, ` +
        `Ch ${chapter.number} ${chapter.title}, ` +
        `${section.number} ${section.title} (p. ${section.page})`;
    },
  };
}
