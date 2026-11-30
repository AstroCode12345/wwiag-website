"""Turn the old site's four past-event pages into events.json.

The old pages are tables: a grey row holds the year, then each row has a
date cell and a content cell. Three kinds of row:
  event   a date, a bold title, then lines (speakers, subtitles)
  series  no date, a heading that groups the events below it
  note    green text: something members attended, not a WWIAG program

Text is copied as written. Only whitespace is tidied.

Run from the project folder:
  uv run --with beautifulsoup4 python -I tools/extract_events.py
"""
import json
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup, Comment, NavigableString, Tag

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_source" / "html"
OUT = ROOT / "data" / "events.json"

PAGES = [
    ("past1.html", "1988-2000"),
    ("past2.html", "2001-2010"),
    ("past3.html", "2011-2020"),
    ("past4.html", "2021-2025"),
]


def tidy(s):
    s = s.replace("\xa0", " ")
    return re.sub(r"\s+", " ", s).strip()


def lines_of(cell):
    """Split a cell into lines at <br>, keeping which runs were bold or italic."""
    lines, cur = [], []

    def flush():
        text = tidy("".join(t for t, _ in cur))
        if text:
            bold = all(b for t, b in cur if t.strip())
            lines.append({"text": text, "bold": bold})
        cur.clear()

    def walk(node, bold):
        for child in node.children:
            if isinstance(child, Comment):
                continue
            if isinstance(child, NavigableString):
                cur.append((str(child), bold))
            elif isinstance(child, Tag):
                if child.name in ("tr", "td", "table", "tbody"):
                    continue  # a row nested by broken HTML; walked on its own
                if child.name == "br":
                    flush()
                elif child.name in ("p", "div", "blockquote", "ul", "li"):
                    flush()
                    walk(child, bold)
                    flush()
                elif child.name == "a":
                    href = child.get("href", "")
                    text = child.get_text()
                    cur.append((f"[{tidy(text)}]({href})" if href else text, bold))
                else:
                    walk(child, bold or child.name in ("b", "strong"))

    walk(cell, False)
    flush()
    return lines


def is_green(cell):
    return cell.find("font", attrs={"color": re.compile("009933", re.I)}) is not None


def parse(page, decade):
    html = (SRC / page).read_bytes().decode("cp1252", errors="replace")
    # The 1999 and 2000 year rows close with "<td><tr>" instead of
    # "</td></tr>", which nests every later row inside the year cell.
    html = re.sub(r"</span>\s*<td>\s*<tr>", "</span></td></tr>", html)
    # The April 30, 1998 row is missing its opening <tr>.
    html = re.sub(r"</tr>(\s*)<td width=110", r"</tr>\1<tr><td width=110", html)
    soup = BeautifulSoup(html, "html.parser")
    for c in soup.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()

    # Table nesting in the old pages is unreliable (unclosed rows and
    # tables), so walk rows and footnote spans in document order instead.
    years = []
    year = None
    series = None
    for el in soup.find_all(["tr", "span"]):
        style = el.get("style") or ""
        if el.name == "span":
            if "14.0pt" in style:
                year = {"year": tidy(el.get_text()), "items": []}
                years.append(year)
                series = None
            elif "8.0pt" in style and year is not None:
                # "* a joint program with ...", placed after a year's table
                text = tidy(el.get_text())
                if text:
                    year.setdefault("footnotes", []).append(text)
            continue
        if year is None:
            continue
        tds = el.find_all("td", recursive=False)
        if len(tds) == 1:
            td = tds[0]
            if (el.get("bgcolor") or "").upper() == "CCCCCC" or td.find("tr"):
                continue
            # A full-width line, like "Public programs suspended ..."
            text = tidy(td.get_text())
            if text:
                year["items"].append({"kind": "text", "text": text})
            continue
        if len(tds) == 2 and (tds[0].get("bgcolor") or "").upper() == "EEEEEE":
            date = tidy(tds[0].get_text())
            lines = lines_of(tds[1])
            if not lines:
                continue
            if is_green(tds[1]):
                item = {"kind": "note", "date": date,
                        "text": " ".join(l["text"] for l in lines)}
            elif not date:
                # A heading row with no date groups the events after it.
                series = " ".join(l["text"] for l in lines)
                item = {"kind": "series", "text": series}
            else:
                item = {"kind": "event", "date": date, "title": lines[0]["text"],
                        "lines": [l["text"] for l in lines[1:]]}
                if series:
                    item["series"] = series
            year["items"].append(item)
    return {"decade": decade, "years": years}


def main():
    data = [parse(p, d) for p, d in PAGES]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    for d in data:
        n = sum(len(y["items"]) for y in d["years"])
        kinds = {}
        for y in d["years"]:
            for it in y["items"]:
                kinds[it["kind"]] = kinds.get(it["kind"], 0) + 1
        print(d["decade"], len(d["years"]), "years", n, "rows", kinds, file=sys.stderr)


if __name__ == "__main__":
    main()
