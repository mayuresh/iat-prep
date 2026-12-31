"""Builds iat-past-papers.json, the PRIVATE file that puts the real 2020-2026 papers in the app.

    python -X utf8 tools/build_past_papers.py D:/AI-Projects/IAT-Reference

The papers are IISER copyright, so the file is written beside the reference material, never into
this repo. The student adds it once in the app, which keeps it in that browser only.
Each question borrows its NCERT section from the variation written on it (`covers=` in
tools/questions_*.py).
"""
import base64
import importlib
import json
import re
import sys
from pathlib import Path

SUBJECTS = {"Biology": "biology", "Chemistry": "chemistry", "Mathematics": "maths", "Physics": "physics"}
# Where the official key and iiser.in disagree, the official key decides.
OFFICIAL = {(2023, "Chemistry", 14): ("D", "The official IISER key gives \"No deviation (ideal behaviour) and "
            "negative deviation\" as the answer, and this test is marked by that key. The explanation below is from "
            "iiser.in, which prefers \"Positive deviation and negative deviation\".")}


def main(reference):
    source = reference / "iat-papers" / "iiser.in"

    def picture(match):
        tag = match[0]
        file = source / re.search(r'src="([^"]+)"', tag)[1]
        data = base64.b64encode(file.read_bytes()).decode()
        width = re.search(r'width="(\d+)"', tag)
        # The site's alt text names the printed option letter, which is wrong once options are shuffled.
        alt = "Diagram for this option" if "option" in tag else "Diagram for the question"
        return f'<img src="data:image/svg+xml;base64,{data}" alt="{alt}"' + (f' width="{width[1]}"' if width else "") + ">"

    def clean(html):
        html = re.sub(r"<annotation.*?</annotation>", "", html or "", flags=re.S)
        return re.sub(r"<img[^>]*>", picture, html).strip()

    sections = {name: importlib.import_module(f"questions_{module}").bank.sections for name, module in SUBJECTS.items()}
    papers = []
    for year in range(2020, 2027):
        questions = json.loads((source / "json" / f"{year}.json").read_text(encoding="utf-8"))["questions"]
        assert [q["number"] for q in questions] == list(range(1, 61)), year
        for q in questions:
            letter, note = OFFICIAL.get((year, q["subject"], q["number_in_subject"]), (q["answer"], ""))
            solution = re.sub(r'<strong class="answer-label">.*?</strong>', "", clean(q["solution"]), count=1, flags=re.S)
            papers.append({
                "id": f"past-{year}-{q['number']:02d}", "year": year, "number": q["number"],
                "section": sections[q["subject"]][f"{year}-{q['number_in_subject']}"],
                "source": "past", "html": True, "stem": clean(q["stem"]),
                "options": [clean(q["options"][k]) for k in "ABCD"],
                "answer": "ABCD".index(letter) if letter else None,
                "solution": (f"<p><strong>{note}</strong></p>" if note else "") + solution,
            })
    out = reference / "iat-past-papers.json"
    out.write_text(json.dumps({"format": "iat-past-papers", "version": 1, "questions": papers},
                              ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    none = [q["id"] for q in papers if q["answer"] is None]
    print(f"{len(papers)} questions, {out.stat().st_size / 1e6:.1f} MB -> {out}\nno valid option (not scored): {none}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
