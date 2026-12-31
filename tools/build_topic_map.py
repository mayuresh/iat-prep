"""Build site/data/topic-map.json from tools/topic_map_source.txt.

Every section title is checked against the local NCERT chapter PDFs, which also
supply the printed page number. Nothing is written unless every heading is found.

Usage: python tools/build_topic_map.py [--ncert DIR] [--cache DIR]
Needs `pdftotext` (ships with Git for Windows). Standard library only.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "tools" / "topic_map_source.txt"
OUTPUT = ROOT / "site" / "data" / "topic-map.json"
SUBJECTS = {"bio": "Biology", "chem": "Chemistry", "math": "Mathematics", "phy": "Physics"}

# Headings that text extraction garbles, each confirmed by reading the PDF page.
# (NCERT file, section number) -> page within that PDF, counted from 1.
CONFIRMED_BY_EYE = {
    ("lebo107", "7.3"): 12, ("lech101", "1.5"): 13, ("lech103", "3.2"): 6,
    ("lech104", "4.5"): 20, ("lech104", "4.6"): 23, ("lech201", "6.3"): 5,
    ("lech201", "6.5"): 8, ("lech203", "8.6"): 18, ("lech203", "8.7"): 19,
    ("lech203", "8.9"): 23, ("lech204", "9.3"): 2, ("kemh110", "10.5"): 12,
    ("keph107", "7.1"): 1, ("keph107", "7.3"): 3, ("keph107", "7.7"): 8,
    ("keph204", "11.7"): 7, ("leph202", "10.3"): 4,
}
# Chapters whose page numbers do not extract: printed number of the PDF's first page.
FIRST_PAGE = {"lebo101": 1, "kech202": 256}


def parse_source(text):
    chapters = []
    for line_no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("@"):
            head, title = line[1:].split("|", 1)
            subject, klass, number, file = head.split()
            if subject not in SUBJECTS:
                raise ValueError(f"line {line_no}: unknown subject {subject!r}")
            chapters.append({
                "id": f"{subject}-{klass}-{int(number):02d}",
                "subject": subject, "class": int(klass), "number": int(number),
                "title": title.strip(), "ncertFile": file,
                "sections": [], "syllabusExtras": [],
            })
            continue
        chapter = chapters[-1]
        if line.startswith("+"):
            chapter["syllabusExtras"].append(line[1:].strip())
            continue
        number = f"{chapter['number']}.{len(chapter['sections']) + 1}"
        chapter["sections"].append({
            "id": f"{chapter['id']}.{len(chapter['sections']) + 1}",
            "number": number, "title": line.lstrip("~^").strip(),
            "inSyllabus": not line.startswith("~"),
        })
        if line.startswith("^"):
            chapter["sections"][-1]["supplementary"] = True
    return chapters


def chapter_pages(pdf, cache):
    """Text of each PDF page, cached because extraction is the slow part."""
    out = cache / f"{pdf.stem}.txt"
    if not out.exists() or out.stat().st_mtime < pdf.stat().st_mtime:
        partial = out.with_suffix(".part")
        subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(pdf), str(partial)],
                       check=True, capture_output=True)
        partial.replace(out)
    return out.read_text(encoding="utf-8", errors="replace").split("\f")[:-1]


def first_printed_page(pages):
    """Printed number of the PDF's first page, by majority vote of page headers/footers."""
    votes = Counter()
    for index, page in enumerate(pages):
        lines = [l for l in page.splitlines() if l.strip()]
        found = set()
        for line in lines[:3] + lines[-4:]:
            if "Reprint" in line:
                line = line.split("Reprint")[0]
            found.update(int(n) for n in re.findall(r"^\s*(\d{1,3})(?=\s|$)|", line) if n)
            found.update(int(n) for n in re.findall(r"(?:^|\s)(\d{1,3})\s*$", line))
        votes.update(n - index for n in found if n - index > 0)
    (start, count), *rest = votes.most_common(2)
    if count < 3 or (rest and rest[0][1] * 2 > count):
        raise ValueError(f"page numbers unclear: {votes.most_common(3)}")
    return start


def squash(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def find_heading(pages, number, title):
    """Index of the page where the heading is. The last strong match wins because
    chapters repeat their headings in a box on the first page."""
    want = [w for w in re.findall(r"[a-z]{3,}", title.lower())]
    hits = []
    for index, page in enumerate(pages):
        lines = page.splitlines()
        for i, line in enumerate(lines):
            for m in re.finditer(rf"(?<![\d.]){re.escape(number)}\.?(?![\d.]*\d)\s+(?=\S)", line):
                near = squash(line[m.end():] + " ".join(lines[i + 1:i + 5]))
                # Heading's first word must follow the number directly.
                first = squash(title)[:4]
                if not squash(line[m.end():]).startswith(first):
                    continue
                score = sum(w in near for w in want) / max(len(want), 1)
                if score >= 0.75:
                    caps = line[m.end():m.end() + 6].isupper()
                    hits.append((caps, index))
    if not hits:
        return None
    capital = [i for caps, i in hits if caps]
    return capital[0] if capital else hits[-1][1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ncert", type=Path, default=ROOT.parent / "IAT-Reference" / "ncert")
    ap.add_argument("--cache", type=Path, default=Path(tempfile.gettempdir()) / "iat-ncert-text")
    args = ap.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)

    chapters = parse_source(SOURCE.read_text(encoding="utf-8"))
    pdfs = {p.stem: p for p in args.ncert.rglob("*.pdf")}
    # Supplementary pages sit in a separate PDF named after the book, e.g. kemh1sm.
    files = {c["ncertFile"] for c in chapters} | {
        c["ncertFile"][:5] + "sm" for c in chapters if any("supplementary" in s for s in c["sections"])}
    with ThreadPoolExecutor(4) as pool:
        texts = dict(zip(files, pool.map(lambda f: chapter_pages(pdfs[f], args.cache), files)))

    problems = []
    for chapter in chapters:
        file, pages = chapter["ncertFile"], texts[chapter["ncertFile"]]
        try:
            start = FIRST_PAGE.get(file) or first_printed_page(pages)
        except ValueError as error:
            problems.append(f"{file}: {error}")
            continue
        previous = 0
        for section in chapter["sections"]:
            if section.get("supplementary"):
                extra = texts[file[:5] + "sm"]
                index = find_heading(extra, section["number"], section["title"])
                if index is None:
                    problems.append(f"{file} {section['number']}: not in supplementary pages")
                else:
                    section["page"] = first_printed_page(extra) + index
                continue
            by_eye = CONFIRMED_BY_EYE.get((file, section["number"]))
            index = by_eye - 1 if by_eye else find_heading(pages, section["number"], section["title"])
            if index is None:
                problems.append(f"{file} {section['number']} {section['title']}: heading not found")
                continue
            section["page"] = start + index
            if section["page"] < previous:
                problems.append(f"{file} {section['number']}: page {section['page']} is before {previous}")
            previous = section["page"]
        # Numbered headings past the last listed one would mean a missing section.
        after = f"{chapter['number']}.{len(chapter['sections']) + 1}"
        for page in pages:
            for m in re.finditer(rf"^\s*{re.escape(after)}\s+([A-Z][A-Z' -]{{5,}})", page, re.M):
                problems.append(f"{file}: possible unlisted section {after} {m.group(1).strip()}")

    if problems:
        print(f"{len(problems)} problem(s), nothing written:", *problems, sep="\n  ")
        return 1
    data = {
        "source": "NCERT textbooks, 2026-27 reprint; IAT syllabus 2026",
        "subjects": [{"id": k, "name": v} for k, v in SUBJECTS.items()],
        "chapters": chapters,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {len(chapters)} chapters, {sum(len(c['sections']) for c in chapters)} sections")
    return 0


if __name__ == "__main__":
    sys.exit(main())
