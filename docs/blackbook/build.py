"""Build the CottonKavach blackbook PDF.

    cd docs/blackbook
    python assets.py <paper-source dir> <old-blackbook image dir>   # once: images and charts
    python build.py                                                 # -> ../../blackbook.pdf

Content lives in content/*.html (in file-name order). Light markup, resolved here:
  <h1 class="chapter">Title</h1>, <h2>, <h3>     numbered per chapter; ids added
  <figure id="f-x"> ... <figcaption>            "Fig. c.n: ..."
  <table id="t-x" data-cap="...">               caption above, "Table c.n: ..."
  <div class="eq" id="e-x"><math>..</math></div> numbered "(c.n)"
  [[f-x]] [[t-x]] [[e-x]] [[s-x]]               cross-references
  {cite:key1,key2}                              IEEE numbers in order of first use (refs.py)
  {{svg:name}}  {{img:file}}                    diagram from diagrams.py / image from build/img
Page numbers for the contents lists come from the PDF's named destinations
(two passes); headers and footers are stamped afterwards with reportlab.
"""
import html
import io
import os
import re
import subprocess
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

import diagrams
from refs import REFS

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
OUT = HERE.parents[1] / "blackbook.pdf"
SHORT_TITLE = "CottonKavach: Agentic, Explainable and Voice-First Edge AI for Cotton Farmers"


def roman(n):
    vals = [(10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    s = ""
    for v, r in vals:
        while n >= v:
            s, n = s + r, n - v
    return s


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


class Doc:
    def __init__(self):
        self.parts = sorted((HERE / "content").glob("*.html"))
        self.labels = {}      # id -> "Fig. 3.1" / "Table 2.1" / "(5.3)" / "3.2"
        self.headings = []    # (level, id, number, text)
        self.figures = []     # (id, label, caption)
        self.tables = []
        self.cites = []

    # ------------------------------------------------------------ numbering
    def number(self, src):
        chapter, appendix = 0, 0
        sec = sub = fig = tab = eq = 0
        out = []
        pos = 0
        token = re.compile(r'<h1 class="(chapter|appendix|front|backmatter)"([^>]*)>(.*?)</h1>|<h2([^>]*)>(.*?)</h2>|<h3([^>]*)>(.*?)</h3>'
                           r'|<figure([^>]*)>|<figcaption>(.*?)</figcaption>|<table([^>]*)data-cap="([^"]*)"([^>]*)>|<div class="eq"([^>]*)>', re.S)
        current_fig = None
        prefix = ""
        for m in token.finditer(src):
            out.append(src[pos:m.start()])
            pos = m.end()
            g = m.groups()
            if g[0]:
                kind, attrs, text = g[0], g[1], g[2]
                hid = self._id(attrs) or f"h-{len(self.headings)}"
                if kind == "chapter":
                    chapter += 1
                    prefix = str(chapter)
                    sec = sub = fig = tab = eq = 0
                    self.headings.append((1, hid, f"Chapter {chapter}", strip_tags(text)))
                    out.append(f'<h1 class="chapter" id="{hid}" data-chapter="{chapter}"><span class="chap-no">Chapter {chapter}</span>'
                               f'<span class="chap-title">{text}</span></h1>')
                elif kind == "appendix":
                    appendix += 1
                    prefix = chr(64 + appendix)
                    sec = sub = fig = tab = eq = 0
                    self.headings.append((1, hid, f"Appendix {prefix}", strip_tags(text)))
                    out.append(f'<h1 class="appendix" id="{hid}"><span class="chap-no">Appendix {prefix}</span><span class="chap-title">{text}</span></h1>')
                else:
                    self.headings.append((0 if kind == "front" else 1, hid, "", strip_tags(text)))
                    out.append(f'<h1 class="{kind}" id="{hid}">{text}</h1>')
                self.labels[hid] = prefix
            elif g[3] is not None:
                sec += 1
                sub = 0
                hid = self._id(g[3]) or f"h-{len(self.headings)}"
                num = f"{prefix}.{sec}"
                self.labels[hid] = num
                self.headings.append((2, hid, num, strip_tags(g[4])))
                out.append(f'<h2 id="{hid}"><span class="num">{num}</span>{g[4]}</h2>')
            elif g[5] is not None:
                sub += 1
                hid = self._id(g[5]) or f"h-{len(self.headings)}"
                num = f"{prefix}.{sec}.{sub}"
                self.labels[hid] = num
                self.headings.append((3, hid, num, strip_tags(g[6])))
                out.append(f'<h3 id="{hid}"><span class="num">{num}</span>{g[6]}</h3>')
            elif g[7] is not None:
                fig += 1
                fid = self._id(g[7]) or f"fig-{prefix}-{fig}"
                current_fig = (fid, f"Fig. {prefix}.{fig}")
                self.labels[fid] = current_fig[1]
                attrs = re.sub(r'\sid="[^"]*"', "", g[7])
                out.append(f'<figure id="{fid}"{attrs}>')
            elif g[8] is not None:
                fid, label = current_fig
                self.figures.append((fid, label, strip_tags(g[8])))
                out.append(f'<figcaption><b>{label}:</b> {g[8]}</figcaption>')
            elif g[9] is not None:
                tab += 1
                tid = self._id(g[9] + g[11]) or f"tab-{prefix}-{tab}"
                label = f"Table {prefix}.{tab}"
                self.labels[tid] = label
                self.tables.append((tid, label, strip_tags(g[10])))
                attrs = re.sub(r'\sid="[^"]*"', "", g[9] + g[11])
                out.append(f'<div class="tcap" id="{tid}"><b>{label}:</b> {g[10]}</div><table{attrs}>')
            elif g[12] is not None:
                eq += 1
                eid = self._id(g[12]) or f"eq-{prefix}-{eq}"
                self.labels[eid] = f"({prefix}.{eq})"
                out.append(f'<div class="eq" id="{eid}"><span class="eqno">({prefix}.{eq})</span>')
        out.append(src[pos:])
        return "".join(out)

    @staticmethod
    def _id(attrs):
        m = re.search(r'\sid="([^"]+)"', attrs or "")
        return m.group(1) if m else None

    # -------------------------------------------------------------- resolve
    def resolve(self, src):
        def ref(m):
            key = m.group(1)
            if key not in self.labels:
                print(f"warning: unknown reference [[{key}]]")
                return "??"
            label = self.labels[key]
            if key.startswith(("s-", "ch-")):
                label = ("Section " if "." in label else "Chapter ") + label
            return f'<a class="xref" href="#{key}">{label}</a>'
        src = re.sub(r"\[\[([\w-]+)\]\]", ref, src)

        def cite(m):
            nums = []
            for key in [k.strip() for k in m.group(1).split(",")]:
                if key not in REFS:
                    raise KeyError(f"unknown citation {key}")
                if key not in self.cites:
                    self.cites.append(key)
                nums.append(self.cites.index(key) + 1)
            nums.sort()
            groups, run = [], [nums[0]]
            for n in nums[1:]:
                if n == run[-1] + 1:
                    run.append(n)
                else:
                    groups.append(run); run = [n]
            groups.append(run)
            txt = ", ".join(f"[{g[0]}]–[{g[-1]}]" if len(g) > 2 else ", ".join(f"[{x}]" for x in g) for g in groups)
            return f'<span class="cite">{txt}</span>'
        src = re.sub(r"\{cite:([^}]+)\}", cite, src)
        src = re.sub(r"\{\{svg:(\w+)\}\}", lambda m: getattr(diagrams, m.group(1))(), src)
        src = re.sub(r"\{\{img:([\w.\-]+)\}\}", lambda m: f'<img src="img/{m.group(1)}" alt="">', src)
        return src

    def references_html(self):
        items = "".join(f'<li><span class="rn">[{i}]</span>{REFS[k]}</li>' for i, k in enumerate(self.cites, 1))
        return f'<ol class="refs">{items}</ol>'

    # ---------------------------------------------------------------- lists
    def lists_html(self, pages):
        def pg(i):
            return f'<span class="pg">{pages.get(i, "")}</span>'
        toc = ['<h1 class="front" id="toc">Table of Contents</h1><div class="toc">']
        for level, hid, num, text in self.headings:
            if hid in ("toc", "lof", "lot", "cover") or level == 0 and hid in ("certificate", "approval", "declaration"):
                continue
            cls = {0: "t1 front", 1: "t1", 2: "t2", 3: "t3"}[level]
            label = f"{num}: {text}" if level == 1 and num else (f"{num}&nbsp;&nbsp;{html.escape(text)}" if num else html.escape(text))
            if level == 1 and num:
                label = f"{num}&ensp;{html.escape(text)}"
            toc.append(f'<a class="{cls}" href="#{hid}"><span class="tt">{label}</span><span class="dots"></span>{pg(hid)}</a>')
        toc.append("</div>")
        lof = ['<h1 class="front" id="lof">List of Figures</h1><div class="toc lof">']
        for fid, label, cap in self.figures:
            lof.append(f'<a class="t2" href="#{fid}"><span class="tt"><b>{label}</b>&ensp;{html.escape(cap)}</span><span class="dots"></span>{pg(fid)}</a>')
        lof.append("</div>")
        lot = ['<h1 class="front" id="lot">List of Tables</h1><div class="toc lof">']
        for tid, label, cap in self.tables:
            lot.append(f'<a class="t2" href="#{tid}"><span class="tt"><b>{label}</b>&ensp;{html.escape(cap)}</span><span class="dots"></span>{pg(tid)}</a>')
        lot.append("</div>")
        return "".join(toc), "".join(lof), "".join(lot)


def page_labels(pdf, ids):
    """Printed page label for each id, and the index where chapter 1 starts."""
    r = PdfReader(str(pdf))
    dests = {k.lstrip("/"): r.get_destination_page_number(v) for k, v in r.named_destinations.items()}
    return dests, len(r.pages)


def render(html_path, pdf_path):
    env = dict(os.environ)
    subprocess.run(["node", str(HERE / "render.mjs"), "pdf", str(html_path), str(pdf_path)], check=True, env=env)


def stamp(src, dst, body_start, chapters, front_start):
    """Header (short title | chapter) and page numbers: roman in front matter, arabic from Chapter 1."""
    pdfmetrics.registerFont(TTFont("Times", "C:/Windows/Fonts/times.ttf"))
    pdfmetrics.registerFont(TTFont("Times-I", "C:/Windows/Fonts/timesi.ttf"))
    reader = PdfReader(str(src))
    writer = PdfWriter()
    writer.append(reader)
    starts = sorted(chapters.items(), key=lambda kv: kv[1])
    chapter_pages = {p for _, p in starts}
    for i, page in enumerate(writer.pages):
        if i < front_start:
            continue
        w, h = float(page.mediabox.width), float(page.mediabox.height)
        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=(w, h))
        c.setFillColor(HexColor("#333333"))
        c.setFont("Times", 11)
        label = roman(i - front_start + 1) if i < body_start else str(i - body_start + 1)
        c.drawCentredString(w / 2 + (32 - 22) / 2 * 2.8346, 15 * 2.8346, label)
        if i >= body_start and i not in chapter_pages:
            title = ""
            for name, p in starts:
                if p <= i:
                    title = name
            left, right = 32 * 2.8346, w - 22 * 2.8346
            y = h - 15 * 2.8346
            c.setFont("Times-I", 9.5)
            c.setFillColor(HexColor("#555555"))
            c.drawString(left, y, SHORT_TITLE)
            c.drawRightString(right, y, title)
            c.setStrokeColor(HexColor("#9AA5B1"))
            c.setLineWidth(0.5)
            c.line(left, y - 4, right, y - 4)
        c.save()
        buf.seek(0)
        page.merge_page(PdfReader(buf).pages[0])
    writer.add_metadata({"/Title": "CottonKavach – Empowering Indian Cotton Farmers with Agentic, Explainable and Voice-First Edge AI",
                         "/Author": "Srishti Yadav, Prashi Rawal, Tanisha Sharma, Purvaj Gaonkar",
                         "/Subject": "B.Tech Computer Engineering project report, Vidyalankar Institute of Technology, 2026-27"})
    with open(dst, "wb") as f:
        writer.write(f)


def main():
    BUILD.mkdir(exist_ok=True)
    doc = Doc()
    raw = "\n".join(p.read_text(encoding="utf-8") for p in doc.parts)
    body = doc.resolve(doc.number(raw))
    body = body.replace("<!--REFERENCES-->", doc.references_html())
    unused = [k for k in REFS if k not in doc.cites]
    if unused:
        print("note: references not cited:", ", ".join(unused))
    css = (HERE / "style.css").read_text(encoding="utf-8")

    pages = {}
    for attempt in range(3):
        toc, lof, lot = doc.lists_html(pages)
        page = body.replace("<!--TOC-->", toc).replace("<!--LOF-->", lof).replace("<!--LOT-->", lot)
        html_text = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>CottonKavach Blackbook</title><style>{css}</style></head><body>{page}</body></html>'
        html_path = BUILD / "blackbook.html"
        html_path.write_text(html_text, encoding="utf-8")
        raw_pdf = BUILD / "raw.pdf"
        render(html_path, raw_pdf)
        dests, total = page_labels(raw_pdf, None)
        body_start = dests["ch-intro"]
        front_start = 1  # the cover is one page
        new = {}
        for hid, idx in dests.items():
            new[hid] = roman(idx - front_start + 1) if idx < body_start else str(idx - body_start + 1)
        if new == pages:
            break
        pages = new
    chapters = {}
    for level, hid, num, text in doc.headings:
        if level == 1 and hid in dests and dests[hid] >= body_start:
            chapters[(f"{num}: " if num else "") + text] = dests[hid]
    stamp(raw_pdf, OUT, body_start, chapters, front_start)
    print(f"{OUT}  ({total} pages; body from page {body_start + 1}; {len(doc.figures)} figures, {len(doc.tables)} tables, "
          f"{len(doc.cites)} references; passes {attempt + 1})")


if __name__ == "__main__":
    main()
