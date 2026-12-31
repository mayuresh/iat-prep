"""Shared by the tools/questions_<subject>.py files: records questions, checks them, writes JSON.

    from question_bank import Bank, num, only
    bank = Bank("phy"); q = bank.q
    q(section, difficulty, stem, options, solution, check, extra=None, covers="", figure=None, fixed=False)

section     NCERT section, e.g. "11-07.8" (class 11, section 7.8); must exist in the topic map
difficulty  1 easy, 2 IAT level, 3 hard
options     four strings, the RIGHT ANSWER FIRST (the app shuffles them)
check       num(...) or only(...) below: evidence for the answer that does not repeat the solution.
            For facts that cannot be calculated: a string quoting the NCERT chapter that proves
            the answer, e.g. "NCERT 11-15.1: a few consecutive words from one line of the book".
            The quote must really occur in the text made by build_topic_map.py (its --cache folder).
extra       a topic from the chapter's syllabusExtras, for topics NCERT no longer teaches
covers      past-paper questions this is a variation of, e.g. "2023-4 2025-11" (year-number in subject)
figure      (path under site/, alt text)
fixed       True keeps the option order

Questions added later live in tools/more_<subject>_<class>.py, each with a function add(q).
`--check --only 11` checks the original questions plus the class 11 additions.

Ids come from the position within a chapter, and saved results refer to them:
add questions at the end of a chapter, and never reorder or delete.
"""
import importlib
import json
import re
import sys
import tempfile
from math import isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = Path(tempfile.gettempdir()) / "iat-ncert-text"
# Opening sections that teach nothing testable. site/js/topic-map.js has the same rule.
PREAMBLE = re.compile(r"(General )?Introduction|What do we Know\?")
PER_TOPIC = 3  # different right answers needed to complete a topic (site/js/readiness.js)
PAST = {f"{year}-{n}" for year in range(2020, 2027) for n in range(1, 16)}


def num(value, *options, tol=1e-5):
    """`value`, computed separately from the solution, equals the first option and no other."""
    same = [isclose(value, o, rel_tol=tol, abs_tol=min(tol, 1e-5) if value == 0 else 0) for o in options]
    return same == [True, False, False, False], f"computed {value}, options {options}"


def only(*truths):
    """The first statement is true and the other three are false."""
    return [bool(t) for t in truths] == [True, False, False, False], f"truth of options {truths}"


def squash(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


class Bank:
    def __init__(self, subject):
        self.subject, self.items, self.problems, self.covered = subject, {}, [], set()
        topics = json.loads((ROOT / "site/data/topic-map.json").read_text(encoding="utf-8"))
        self.chapters = {c["id"]: c for c in topics["chapters"] if c["subject"] == subject}
        self.stems = set()
        self.quoted = 0
        self.texts = {}

    def q(self, section, difficulty, stem, options, solution, check, extra=None, covers="", figure=None, fixed=False):
        chapter = f"{self.subject}-{section.split('.')[0]}"
        items = self.items.setdefault(chapter, [])
        item = {"id": f"{chapter}-q{len(items) + 1:03d}", "section": f"{self.subject}-{section}",
                "difficulty": difficulty, "source": "authored", "stem": stem}
        def bad(text):
            self.problems.append(f"{item['id']}: {text}")
        if item["section"] not in {s["id"] for s in self.chapters.get(chapter, {"sections": []})["sections"]}:
            bad(f"no section {section}")
        if extra:
            item["extraTopic"] = extra
        if figure:
            item["figure"] = {"src": figure[0], "alt": figure[1]}
        if fixed:
            item["fixedOrder"] = True
        if len(set(options)) != 4:
            bad("needs 4 different options")
        if stem in self.stems:
            bad("repeats an earlier stem")
        self.stems.add(stem)
        if isinstance(check, str):
            self.quoted += 1
            quote = re.fullmatch(r"NCERT (1[12]-\d\d)\.\d+: (.{15,})", check)
            if not quote:
                bad('a text check must look like "NCERT 11-15.1: words from the book"')
            elif squash(quote[2]) not in self.chapter_text(quote[1]):
                bad(f"quote not found in the chapter: {quote[2]}")
        elif not check[0]:
            bad(check[1])
        for ref in covers.split():
            if ref not in PAST:
                bad(f"unknown past question {ref}")
            self.covered.add(ref)
        items.append({**item, "options": options, "answer": 0, "solution": solution})

    def load_more(self, name):
        only_class = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
        if only_class and "--check" not in sys.argv:
            sys.exit("--only works with --check, because the JSON needs every question")
        for cls in ("11", "12"):
            module = f"more_{name}_{cls}"
            if only_class in (None, cls) and (ROOT / "tools" / f"{module}.py").exists():
                importlib.import_module(module).add(self.q)

    def short_topics(self):
        """{section id: questions missing} for counted topics; extra-topic questions do not count."""
        have = {}
        for item in (i for items in self.items.values() for i in items if "extraTopic" not in i):
            have[item["section"]] = have.get(item["section"], 0) + 1
        return {s["id"]: PER_TOPIC - have.get(s["id"], 0) for c in self.chapters.values() for s in c["sections"]
                if s["inSyllabus"] and not PREAMBLE.fullmatch(s["title"]) and have.get(s["id"], 0) < PER_TOPIC}

    def chapter_text(self, chapter):
        file = self.chapters[f"{self.subject}-{chapter}"]["ncertFile"]
        if file not in self.texts:
            self.texts[file] = squash((TEXT / f"{file}.txt").read_text(encoding="utf-8"))
        return self.texts[file]

    def main(self):
        """`--check` reports without writing."""
        total = sum(map(len, self.items.values()))
        missing = sorted(PAST - self.covered, key=lambda r: tuple(map(int, r.split("-"))))
        print(f"{total} questions in {len(self.items)} of {len(self.chapters)} chapters; "
              f"{total - self.quoted} calculated, {self.quoted} from NCERT text")
        print("chapters without questions:", ", ".join(sorted(set(self.chapters) - set(self.items))) or "none")
        print(f"past questions without a variation ({len(missing)}):", " ".join(missing) or "none")
        short = {t: n for t, n in self.short_topics().items() if "--only" not in sys.argv or f"-{sys.argv[sys.argv.index('--only') + 1]}-" in t}
        print(f"topics short of {PER_TOPIC} questions ({len(short)}, {sum(short.values())} missing):",
              " ".join(f"{t}(+{n})" for t, n in short.items()) or "none")
        if self.problems:
            print(f"{len(self.problems)} problem(s), nothing written:", *self.problems, sep="\n  ")
            return 1
        if "--check" in sys.argv:
            return 0
        folder = ROOT / "site" / "bank"
        dump = lambda path, data: path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        for chapter, items in self.items.items():
            dump(folder / f"{chapter}.json", items)
        dump(folder / "index.json", {f.stem: len(json.loads(f.read_text(encoding="utf-8")))
                                     for f in sorted(folder.glob("*.json")) if f.stem != "index"})
        return 0
