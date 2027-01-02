# PROJECT.md — IAT Prep

Project-specific context for Claude Code. Read together with CLAUDE.md.
This repository is public (needed for free GitHub Pages hosting), so this file
must never contain personal details about the student.

## What this project is
A practice system for the **IISER Aptitude Test (IAT) 2027** (expected June 2027).
It supports a repeating study loop:

1. Take an IAT-style test (full mock or topic-wise)
2. Score it and log every answer
3. Map mistakes back to NCERT chapters/sections to study
4. Study, then return to step 1

A readiness overview (subject × chapter heatmap) shows what is strong, weak,
untested and studied.

## Users
- **Student** (Class 12, CBSE): takes tests, tags reasons for mistakes, marks chapters as studied.
- **Parent**: project owner; sets up infrastructure; reviews progress.
- **Claude**: writes the app and authors / verifies the question bank.

## Exam format being simulated (verify against official IAT 2027 notice)
- 60 MCQs, 15 each: Biology, Chemistry, Mathematics, Physics
- 180 minutes, computer-based
- Marking: +4 correct, −1 wrong, 0 unattempted (max 240)
- Syllabus: NCERT Class 11 & 12 (current rationalised syllabus)
- Custom/topic tests: 3 minutes per question (same pace as the real exam)

## Technology stack
- **Frontend:** static HTML + vanilla JavaScript (ES modules), no build step
- **Hosting:** GitHub Pages (public repo)
- **Results storage:** Firebase Firestore (Spark free plan) with Google sign-in;
  security rules restrict each user to their own data
- **Maths rendering:** KaTeX
- **Chemical structures:** SMILES strings rendered in-browser (SmilesDrawer)
- **Authored diagrams:** inline / file SVG; past-paper figures as cropped images
- **Tests:** Node.js built-in test runner (`npm test`), no dependencies

## Folder layout (planned)
```
/site            GitHub Pages root (HTML, JS, CSS)
  /js            app logic (pure logic modules are unit-tested)
  /data          topic-map.json (generated; edit tools/topic_map_source.txt instead)
  /bank          question bank JSON, one file per NCERT chapter
  /img           figures
/tools           scripts that build data files
/tests           unit tests mirroring /site/js
/docs            living HTML documentation (see CLAUDE.md Section 6)
```

## Key commands
- **Run tests:** `npm test`
- **Rebuild the topic map:** `python tools/build_topic_map.py` (needs the local NCERT PDFs)
- **Rebuild a subject's questions:** `python tools/questions_maths.py` (or physics, chemistry, biology)
- **Rebuild the private past-papers file:** `python -X utf8 tools/build_past_papers.py D:/AI-Projects/IAT-Reference`
- **Run locally:** `npx serve site` (or any static server) then open http://localhost:3000
- **Deploy:** merge to `main` — `.github/workflows/pages.yml` runs the tests, then publishes `/site`
  (needs Settings > Pages > Source set to "GitHub Actions", once)

## Exam app (site/js)
- Logic without any page code, unit-tested: `scoring`, `test-builder`, `exam-session`, `content`.
  Screens: `view-sign-in`, `view-builder`, `view-exam`, `view-result`, started from `app`.
- Question files: `site/bank/<chapter id>.json`, an array of `{ id, section, difficulty (1-3),
  source, stem, figure?, options[4], answer (0-3), solution, fixedOrder? }`. Update the count in
  `site/bank/index.json` too; `npm test` checks both.
- Questions are written in `tools/questions_<subject>.py`, which check every answer (calculation or an
  NCERT quote) and generate the JSON; `--check` only reports. Do not edit `site/bank/*.json` by hand.
  Rules for new questions are at the top of `tools/question_bank.py`. New questions also get a blind
  review: a second solver who has not seen the key must agree.
- Test modes (`test-builder.js`): exact previous year paper; mock (15 per subject at random, unseen
  first); own paper (a number per chapter, up to 60 in total).
- `extraTopic` marks a syllabus topic NCERT no longer teaches; the review points to R.D. Sharma.
- Saved results refer to question ids: only add questions at the end, never reorder or delete.
- Text markup: `$maths$` (KaTeX, `\ce{}` for formulae), `[[smiles:CCO]]` for structures.
- Options are shuffled for each test. Set `fixedOrder: true` when their order matters.
- Answers marked for review are scored (assumed; the IAT brochure does not say).
- KaTeX and SmilesDrawer are copied into `site/vendor` so tests do not depend on another site.

## Sign-in and results
- Google sign-in is required (`cloud.js`, Firebase SDK from gstatic.com). Results live in Firestore at
  `users/{uid}/attempts/{attemptId}`, with a copy in localStorage per person that is uploaded later
  if the connection fails. A test in progress is only on the device.
- `firestore.rules` is a copy; publish changes in the Firebase console. Users can add and read only
  their own results and cannot delete them.
- The question files are public whether or not someone signs in.

## Readiness (site/js/readiness.js, view-readiness.js)
- Score = sum over chapters of completed topics / counted topics, out of 106. Worked out from saved
  results each time, never stored. A topic is an NCERT section in the IAT syllabus, except sections
  titled Introduction and the like (`topicsOf` in `topic-map.js`; same rule in `tools/question_bank.py`).
- Topic complete: 3 different questions right and at least 70% of latest answers right (owner's
  decision). It can drop back. All tests count. Blank answers are ignored.
- The student can mark topics incomplete, never complete. The marks are times in
  `users/{uid}/state/readiness`; only answers after the mark count.
- Every counted topic needs at least 3 questions (`npm test` checks). Later questions live in
  `tools/more_<subject>_<class>.py`.

## Mistake reasons and flags (site/js/notes.js, view-mistakes.js)
- Saved inside the attempt: `notes: { questionId: { reason, flag, at } }`. When two devices differ,
  the later note on each question wins. The Firestore rules for attempts already allow this.
- Study list: questions tagged "Did not know the concept". A gap closes when the same question, or 3 on
  that topic, are later right. Exam habits count wrong answers only, not blank ones.
- Flags go nowhere by themselves: the student copies the list and sends it. Fix a faulty question in
  `tools/`, keeping its id.

## Navigation (site/js/navigation.js, view-nav.js)
- Every move to another page goes through `openPage()` in `app.js`. During a test it asks first.
- Leaving a test discards it: no result is saved (owner asked for a warning with OK or Continue).
  Reloading or closing the tab does not discard it; the test reopens with its clock still running.

## Past papers in the app
- The student picks a year from a dropdown. The questions are in Firestore (`pastPapers/{year}` and
  `pastPapers/index`), readable by anyone signed in (owner's decision 2026-12-31, for 1-2 users;
  revisit before sharing widely). Each browser keeps a copy in IndexedDB until the version changes.
- The owner stores them once in the app from `iat-past-papers.json` (built locally, git-ignored). The
  owner is the user id in the `uid` field of `settings/owner`, made by hand in the Firebase console.
- Their HTML goes through an allow-list (`safeHtml` in `dom.js`).
- 2023 Chemistry Q14 is marked by the official key. The 3 questions with no valid option appear in the
  exact paper but are not marked, and never appear in other tests.
- NCERT sections of past questions are in `tools/past_sections.json`; after changing it, rebuild the file
  and have the owner store it again.

## Topic map (site/data/topic-map.json)
- Ids: chapter `phy-11-07`, section `phy-11-07.8` = Class 11 Physics section 7.8.
  Questions and results must refer to topics by these ids.
- `page` is the page number printed in the book.
- `inSyllabus: false` means the 2026 IAT syllabus does not name the section. It may
  still be background for topics that are named, so do not treat it as banned.
- `syllabusExtras` are topics the IAT syllabus names but the current NCERT chapter
  does not teach (all Maths). They need another book, e.g. R.D. Sharma.
- Recheck both against the 2027 syllabus when it is released.

## Study material mapped to
- Core: NCERT textbooks (https://ncert.nic.in/textbook.php) + NCERT Exemplar
- References: Biology — MTG Objective NCERT at your Fingertips; Chemistry —
  N. Awasthi (physical), M.S. Chouhan (organic); Physics — H.C. Verma;
  Maths — R.D. Sharma

## Reference material (local only, NOT in this repo)
Copyrighted and large, so kept outside git at `D:\AI-Projects\IAT-Reference\`:
- `ncert\class11\<subject>\<book>\` and `ncert\class12\...` — NCERT chapter PDFs
  (all 13 books collected and verified, 106 chapters).
  File codes: `k`=Class 11, `l`=Class 12; `ph`/`ch`/`bo`/`mh` = subject;
  then book part and chapter, e.g. `lebo105.pdf` = Class 12 Biology ch 5,
  `keph203.pdf` = Class 11 Physics Part 2 ch 3. `..an.pdf` answers, `..a1.pdf` appendix.
- `iat-papers\official\` — official IISER PDFs: papers 2017–2019 and 2021–2024,
  answer keys 2023–2026 (these include the questions), 2026 brochure and syllabus.
  The admissions site stopped serving these, so they came from the Internet Archive;
  `sources.txt` lists each address. No official 2020 paper found. 2018 is a scan
  with no readable text.
- `iat-papers\iiser.in\` — all 420 questions for 2020–2026 from iiser.in, an unofficial
  site (Mathiit): `html\` original pages, `img\` diagrams, `json\` one file per year with
  question, options, answer, solution and answer caveats
- `extract-iiser-in.py` — rebuilds that JSON from the saved pages
- `compare-official.py` — compares the iiser.in answers with the 2023–2026 official keys
- `download-ncert.ps1` — script used to download the textbooks
  (the NCERT server drops connections; re-run to resume, and verify zips afterwards)

## Constraints and decisions
- Firebase web config is a public identifier, not a secret; security comes from
  Firestore rules. Any real secret (tokens, service-account keys) goes in `.env`.
- Answer keys ship in the static site; acceptable for self-practice.
- Past IAT papers (IISER copyright) stay out of this public repo and site (owner's decision,
  2026-12-31). The bank holds original variations on past questions plus new questions.
- Proposed (owner to confirm): the official key decides the correct answer; iiser.in supplies clean text, diagrams and
  worked solutions. Where they differ (known: 2023 Chemistry Q14), score by the official
  key and show a note.
- Official keys list the correct answer as option (a), so the app must shuffle options.
- Proposed (owner to confirm): leave out of scored tests the questions iiser.in marks as having no valid option:
  2020 Maths Q5, 2021 Maths Q8, 2022 Physics Q3.
- Questions authored by Claude must carry a worked solution; the app must let
  the student flag a disputed question/answer key.

## Known quirks
- Development machine is Windows (PowerShell / Git Bash).
