"""Build the blackbook as a Word document in the college format, then let Word fill the
contents lists and export the PDF.

    cd docs/blackbook
    python make_docx.py            # -> ../../CottonKavach_Blackbook.docx and .pdf

College format (B.E. SEM VIII project report format 2026-27): US Letter, 1-inch margins,
Times New Roman 12, justified, 1.5 line spacing, single-spaced captions; title page in capitals
without a page number; preliminary pages in Roman numerals; appendices in 10 pt.
Content comes from content/*.html (the same sources as the HTML build), numbered by build.Doc.
"""
import copy
import os
import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor
from lxml import etree, html as lhtml
from PIL import Image

import diagrams
from build import Doc

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
IMG = HERE / "build" / "img"
OUT_DOCX = ROOT / "CottonKavach_Blackbook.docx"
OUT_PDF = ROOT / "CottonKavach_Blackbook.pdf"
MML2OMML = Path(r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL")
FONT = "Times New Roman"
ACCENT = RGBColor(0x1F, 0x3A, 0x5F)
TEXT_W = 6.5      # inches
MAX_FIG_H = 6.4   # inches, so a figure can share a page with some text

TITLE = "CottonKavach – Empowering Indian Cotton Farmers with Agentic, Explainable and Voice-First Edge AI"
STUDENTS = [("Srishti Yadav", "23102C0014"), ("Prashi Rawal", "23102C0067"),
            ("Tanisha Sharma", "23102C0077"), ("Purvaj Gaonkar", "23102C0083")]

ABSTRACT = [
    "Cotton farmers in India make many costly decisions in a season, from recognising a disease to choosing a legal "
    "spray and a fair price, yet the advice they need is scattered, seldom in Marathi or Hindi, and rarely tied to their "
    "own field. Photo-diagnosis tools add a hidden risk: classifiers that score above 95 % on benchmark images can fail "
    "silently on real photographs.",
    "This project presents CottonKavach, a voice-first progressive web application in English, Marathi and Hindi that "
    "supports the farmer from sowing to selling. Its disease component, CottonNet, is a 7.92 M-parameter residual network "
    "with squeeze-and-excitation attention, trained from scratch after our early transfer-learning models were found to "
    "owe their best multi-class score (95.71 %) to leaked augmented copies; on clean data that model fell to 66.67 %. "
    "On a de-duplicated, group-split test set used once, CottonNet reaches 95.0 % accuracy (95 % CI 92.0–97.8 %) and "
    "macro-F1 0.948, and runs on a laptop CPU in 0.43 s per photo. An audit shows the limits of that number: image "
    "statistics alone give 86.4 %, and only 8 of 17 outside photographs are classified correctly.",
    "The application therefore never lets the photo model act alone. The farmer's spoken description is mapped to "
    "symptoms from the Government of India IPM package, refined by a few adaptive questions and combined with the photo "
    "into one of six explicit verdicts. Registered pesticide options from the official CIB&RC list are shown only when "
    "the problem is confirmed, and other cases go to a KVK expert whose answers become labelled field data. In a "
    "benchmark on 23 outside photographs, the photo alone was right 35 % of the time, yet no wrong answer reached the "
    "farmer without an expert. A tool-using assistant, Kapas Sahayak, answers questions with citations from official "
    "guidance and the farmer's own data. The system offers 90 REST operations and passes 94 automated tests.",
]
KEYWORDS = ("cotton, plant disease classification, shortcut learning, transfer learning, selective prediction, "
            "multimodal second opinion, retrieval-augmented generation, voice interface, Marathi, edge inference")


# ---------------------------------------------------------------- XML helpers
def set_cell_shading(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def set_table_borders(table, color="9AA5B1", size=4, inside=True):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    edges = ("top", "left", "bottom", "right") + (("insideH", "insideV") if inside else ())
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        if edge in edges:
            el.set(qn("w:val"), "single"); el.set(qn("w:sz"), str(size)); el.set(qn("w:color"), color)
        else:
            el.set(qn("w:val"), "nil")
        borders.append(el)
    tblPr.append(borders)


def cell_margins(table, top=40, bottom=40, left=80, right=80):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for k, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement(f"w:{k}"); el.set(qn("w:w"), str(v)); el.set(qn("w:type"), "dxa"); mar.append(el)
    tblPr.append(mar)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader"); el.set(qn("w:val"), "true"); trPr.append(el)


def no_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def add_field(paragraph, code, placeholder=""):
    run = paragraph.add_run()
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin"); run._r.append(b)
    run2 = paragraph.add_run()
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = f" {code} "; run2._r.append(instr)
    run3 = paragraph.add_run()
    s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate"); run3._r.append(s)
    paragraph.add_run(placeholder)
    run5 = paragraph.add_run()
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end"); run5._r.append(e)


def para_border_bottom(p, color="9AA5B1"):
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    bot = OxmlElement("w:bottom")
    bot.set(qn("w:val"), "single"); bot.set(qn("w:sz"), "4"); bot.set(qn("w:space"), "1"); bot.set(qn("w:color"), color)
    bdr.append(bot); pPr.append(bdr)


def page_number_format(section, fmt, start=1):
    sectPr = section._sectPr
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:fmt"), fmt); pg.set(qn("w:start"), str(start))
    sectPr.append(pg)


# ---------------------------------------------------------------- styles
def setup_styles(doc):
    st = doc.styles
    normal = st["Normal"]
    normal.font.name = FONT; normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    pf = normal.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.line_spacing = 1.5; pf.space_after = Pt(6); pf.space_before = Pt(0)
    pf.widow_control = True
    for name, size, before, after in (("Heading 1", 16, 0, 18), ("Heading 2", 14, 14, 6), ("Heading 3", 12, 10, 4)):
        s = st[name]
        s.font.name = FONT; s.font.size = Pt(size); s.font.bold = True; s.font.italic = False
        s.font.color.rgb = ACCENT if name != "Heading 3" else RGBColor(0x1B, 0x1B, 0x1B)
        rpr = s.element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts"); rpr.append(rfonts)
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rfonts.set(qn(a), FONT)
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if rfonts.get(qn(a)) is not None:
                del rfonts.attrib[qn(a)]
        f = s.paragraph_format
        f.space_before = Pt(before); f.space_after = Pt(after); f.keep_with_next = True
        f.line_spacing = 1.15; f.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h1 = st["Heading 1"].paragraph_format
    h1.page_break_before = True; h1.alignment = WD_ALIGN_PARAGRAPH.CENTER

    def para_style(name, size, align, bold=False, italic=False, spacing=1.0, before=0, after=6, base="Normal"):
        s = st.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        s.base_style = st[base]
        s.font.name = FONT; s.font.size = Pt(size); s.font.bold = bold; s.font.italic = italic
        f = s.paragraph_format
        f.alignment = align; f.line_spacing = spacing; f.space_before = Pt(before); f.space_after = Pt(after)
        return s

    para_style("Figure Caption", 11, WD_ALIGN_PARAGRAPH.CENTER, before=4, after=12)
    tc = para_style("Table Caption", 11, WD_ALIGN_PARAGRAPH.CENTER, before=10, after=4)
    tc.paragraph_format.keep_with_next = True
    para_style("Front Title", 16, WD_ALIGN_PARAGRAPH.CENTER, bold=True, spacing=1.15, after=18).paragraph_format.page_break_before = True
    st["Front Title"].font.color.rgb = ACCENT
    para_style("Table Text", 10, WD_ALIGN_PARAGRAPH.LEFT, spacing=1.0, after=0)
    para_style("Figure", 12, WD_ALIGN_PARAGRAPH.CENTER, spacing=1.0, before=6, after=2).paragraph_format.keep_with_next = True
    para_style("Code", 8.5, WD_ALIGN_PARAGRAPH.LEFT, spacing=1.0, after=0)
    st["Code"].font.name = "Consolas"
    para_style("Note", 10, WD_ALIGN_PARAGRAPH.LEFT, italic=False, spacing=1.0, after=10)
    para_style("Reference", 10, WD_ALIGN_PARAGRAPH.LEFT, spacing=1.0, after=3)
    para_style("Equation", 12, WD_ALIGN_PARAGRAPH.LEFT, spacing=1.0, before=6, after=8)
    para_style("List Para", 12, WD_ALIGN_PARAGRAPH.JUSTIFY, spacing=1.5, after=3)
    # Word's own TOC levels
    for lvl, ind, b in ((1, 0, True), (2, 0.25, False), (3, 0.55, False)):
        name = f"TOC {lvl}"
        try:
            s = st[name]
        except KeyError:
            s = st.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        s.base_style = st["Normal"]
        s.font.name = FONT; s.font.size = Pt(12 if lvl == 1 else 11); s.font.bold = b
        f = s.paragraph_format
        f.left_indent = Inches(ind); f.line_spacing = 1.15; f.space_before = Pt(6 if lvl == 1 else 0); f.space_after = Pt(2)
        f.alignment = WD_ALIGN_PARAGRAPH.LEFT
        f.tab_stops.add_tab_stop(Inches(TEXT_W), WD_TAB_ALIGNMENT.RIGHT, 1)  # dotted leader
    try:
        tf = st["Table of Figures"]
    except KeyError:
        tf = st.add_style("Table of Figures", WD_STYLE_TYPE.PARAGRAPH)
    tf.base_style = st["Normal"]; tf.font.size = Pt(11)
    f = tf.paragraph_format
    f.left_indent = Inches(0.9); f.first_line_indent = Inches(-0.9); f.line_spacing = 1.15; f.space_after = Pt(3)
    f.alignment = WD_ALIGN_PARAGRAPH.LEFT
    f.tab_stops.add_tab_stop(Inches(TEXT_W), WD_TAB_ALIGNMENT.RIGHT, 1)


# ---------------------------------------------------------------- inline runs
class Inline:
    def __init__(self, size=None):
        self.size = size

    def add(self, p, node, fmt=None):
        fmt = dict(fmt or {})
        tag = node.tag if isinstance(node.tag, str) else ""
        if tag in ("b", "strong"):
            fmt["bold"] = True
        elif tag in ("i", "em"):
            fmt["italic"] = True
        elif tag == "code":
            fmt["code"] = True
        elif tag == "sub":
            fmt["sub"] = True
        elif tag == "sup":
            fmt["sup"] = True
        elif tag == "span" and "mr" in (node.get("class") or ""):
            fmt["deva"] = True
        elif tag == "br":
            p.add_run().add_break()
        if node.text:
            self.run(p, node.text, fmt)
        for child in node:
            self.add(p, child, fmt)
            if child.tail:
                self.run(p, child.tail, dict(fmt_without(fmt)) if False else fmt_parent(fmt, tag))

    def run(self, p, text, fmt):
        text = re.sub(r"\s+", " ", text)
        if not text:
            return
        r = p.add_run(text)
        if fmt.get("bold"):
            r.bold = True
        if fmt.get("italic"):
            r.italic = True
        if fmt.get("sub"):
            r.font.subscript = True
        if fmt.get("sup"):
            r.font.superscript = True
        if fmt.get("code"):
            r.font.name = "Consolas"; r.font.size = Pt((self.size or 12) - 1.5)
        elif self.size:
            r.font.size = Pt(self.size)
        if fmt.get("deva"):
            r.font.name = "Nirmala UI"
            r._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:cs"), "Nirmala UI")
        if fmt.get("color"):
            r.font.color.rgb = fmt["color"]


def fmt_parent(fmt, tag):
    # formatting after a child element returns to the parent's formatting
    return fmt


def fmt_without(fmt):
    return fmt


def add_inline(p, node, size=None, fmt=None):
    """Add node.text and children (not node.tail) with formatting."""
    inl = Inline(size)
    if node.text and node.text.strip():
        inl.run(p, node.text.lstrip(), fmt or {})
    for child in node:
        inl.add(p, child, fmt or {})
        if child.tail:
            inl.run(p, child.tail, fmt or {})


# ---------------------------------------------------------------- equations
_xslt = None


def omml(math_node):
    global _xslt
    if _xslt is None:
        _xslt = etree.XSLT(etree.parse(str(MML2OMML)))
    src = lhtml.tostring(math_node, encoding="unicode")
    src = re.sub(r"<math[^>]*>", '<math xmlns="http://www.w3.org/1998/Math/MathML">', src, count=1)
    src = src.replace("&nbsp;", " ")
    tree = etree.fromstring(src.encode("utf-8"))
    result = _xslt(tree)
    return result.getroot()


# ---------------------------------------------------------------- builder
class Builder:
    def __init__(self, doc):
        self.doc = doc
        self.appendix = False

    def size(self):
        return 10 if self.appendix else None

    def para(self, node=None, style=None, align=None, text=None, size=None):
        p = self.doc.add_paragraph(style=style)
        if align is not None:
            p.alignment = align
        if text is not None:
            r = p.add_run(text)
            if size or self.size():
                r.font.size = Pt(size or self.size())
        if node is not None:
            add_inline(p, node, size or self.size())
        return p

    # images ---------------------------------------------------------
    def picture(self, p, path, width_in=None, max_h=MAX_FIG_H):
        im = Image.open(path)
        w, h = im.size
        width = width_in or TEXT_W
        if width * h / w > max_h:
            width = max_h * w / h
        p.add_run().add_picture(str(path), width=Inches(width))

    def figure(self, node):
        cls = node.get("class") or ""
        scale = 1.0
        for c, s in (("w90", 0.9), ("w80", 0.8), ("w70", 0.7)):
            if c in cls:
                scale = s
        m = re.search(r"\bh(\d\d)\b", cls)
        limit = int(m.group(1)) / 10 if m else (8.0 if "fit" in cls else MAX_FIG_H)
        shots = node.find(".//div[@class='shots']")
        caption = node.find(".//figcaption")
        if shots is not None:
            self.shots(shots)
        else:
            for img in node.iter("img"):
                p = self.para(style="Figure")
                path = IMG / Path(img.get("src")).name
                width = TEXT_W * scale
                if path.suffix == ".png" and path.name.startswith("chart_") and scale == 1.0:
                    width = 5.6
                self.picture(p, path, width, limit)
        if caption is not None:
            p = self.para(style="Figure Caption")
            label = caption.find("b")
            add_inline(p, caption, 11)
            p.paragraph_format.keep_together = True

    def shots(self, node):
        cells = node.findall("div")
        cols = 3
        rows = (len(cells) + cols - 1) // cols
        t = self.doc.add_table(rows=rows, cols=cols)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(t, inside=False, size=0, color="FFFFFF")
        for i, c in enumerate(cells):
            cell = t.cell(i // cols, i % cols)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(0)
            img = c.find(".//img")
            self.picture(p, IMG / Path(img.get("src")).name, 1.85, 3.9)
            cap = cell.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap.paragraph_format.line_spacing = 1.0; cap.paragraph_format.space_after = Pt(4)
            text = "".join(c.itertext()).strip()
            r = cap.add_run(text); r.font.size = Pt(10)
        for row in t.rows:
            no_split(row)

    # tables -----------------------------------------------------------
    def table(self, caption_node, node):
        if caption_node is not None:
            p = self.para(style="Table Caption")
            add_inline(p, caption_node, 11)
        trs = node.findall(".//tr")
        grid = []
        for tr in trs:
            cells = [c for c in tr if c.tag in ("td", "th")]
            grid.append(cells)
        ncols = max(sum(int(c.get("colspan", 1)) for c in r) for r in grid)
        t = self.doc.add_table(rows=len(grid), cols=ncols)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        set_table_borders(t)
        cell_margins(t)
        compact = "compact" in (node.get("class") or "") or ncols > 3
        size = 9.5 if compact else 10
        if self.appendix:
            size = 9.5
        # column widths from th style="width:NN%"
        head = grid[0]
        widths, given = [], 0.0
        for c in head:
            m = re.search(r"width:\s*(\d+)%", c.get("style") or "")
            widths.append(float(m.group(1)) if m else None)
        free = [w for w in widths if w is None]
        rest = (100 - sum(w for w in widths if w)) / max(1, len(free)) if free else 0
        widths = [w if w else rest for w in widths]
        if len(widths) == ncols:
            for i, col in enumerate(t.columns):
                for cell in col.cells:
                    cell.width = Inches(TEXT_W * widths[i] / 100)
        for r, cells in enumerate(grid):
            row = t.rows[r]
            no_split(row)
            ci = 0
            is_head = all(c.tag == "th" for c in cells) and r == 0
            if is_head:
                repeat_header(row)
            for c in cells:
                span = int(c.get("colspan", 1))
                cell = row.cells[ci]
                if span > 1:
                    cell = cell.merge(row.cells[ci + span - 1])
                ci += span
                p = cell.paragraphs[0]
                p.style = self.doc.styles["Table Text"]
                cls = c.get("class") or ""
                if "n" in cls.split():
                    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                elif "c" in cls.split():
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_inline(p, c, size, {"bold": True} if c.tag == "th" else None)
                if c.tag == "th":
                    set_cell_shading(cell, "E6ECF3")
                elif r % 2 == 0:
                    set_cell_shading(cell, "F6F8FA")
        sp = self.doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(2); sp.paragraph_format.line_spacing = 0.8

    # boxes ------------------------------------------------------------
    def box(self, node, fill="F2F7F4", edge="2A7F55"):
        t = self.doc.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(t, color="9AA5B1")
        cell = t.cell(0, 0)
        set_cell_shading(cell, fill)
        tcPr = cell._tc.get_or_add_tcPr()
        b = OxmlElement("w:tcBorders"); l = OxmlElement("w:left")
        l.set(qn("w:val"), "single"); l.set(qn("w:sz"), "24"); l.set(qn("w:color"), edge); b.append(l); tcPr.append(b)
        first = True
        for child in node:
            p = cell.paragraphs[0] if first else cell.add_paragraph()
            first = False
            p.paragraph_format.line_spacing = 1.3; p.paragraph_format.space_after = Pt(2)
            add_inline(p, child, 11.5)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(0)

    def kpis(self, node):
        items = node.findall("div")
        t = self.doc.add_table(rows=1, cols=len(items))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(t, color="9AA5B1")
        for i, it in enumerate(items):
            cell = t.cell(0, i)
            set_cell_shading(cell, "F3F6FA")
            b = it.find("b")
            p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(2)
            r = p.add_run(b.text); r.bold = True; r.font.size = Pt(16); r.font.color.rgb = ACCENT
            p2 = cell.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p2.paragraph_format.line_spacing = 1.0; p2.paragraph_format.space_after = Pt(2)
            r2 = p2.add_run((b.tail or "").strip()); r2.font.size = Pt(9.5)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(0)

    def pre(self, node):
        lines = "".join(node.itertext()).rstrip("\n").split("\n")
        t = self.doc.add_table(rows=1, cols=1)
        set_table_borders(t, color="C9D1DA")
        cell = t.cell(0, 0); set_cell_shading(cell, "F6F8FA")
        for i, line in enumerate(lines):
            p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
            p.style = self.doc.styles["Code"]
            p.add_run(line.replace(" ", "\u00a0") if line.startswith(" ") else line).font.size = Pt(8 if self.appendix else 8.5)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(0)

    def equation(self, node):
        no = node.find("span[@class='eqno']")
        math = node.find(".//math")
        p = self.para(style="Equation")
        pf = p.paragraph_format
        pf.tab_stops.add_tab_stop(Inches(TEXT_W / 2), WD_TAB_ALIGNMENT.CENTER)
        pf.tab_stops.add_tab_stop(Inches(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
        p.add_run("\t")
        om = omml(math)
        # the stylesheet returns m:oMath; insert it inline
        p._p.append(parse_xml(etree.tostring(om)))
        p.add_run("\t" + (no.text if no is not None else ""))

    def list_(self, node, ordered):
        for i, li in enumerate(node.findall("li"), 1):
            p = self.para(style="List Para")
            pf = p.paragraph_format
            pf.left_indent = Inches(0.35); pf.first_line_indent = Inches(-0.25)
            pf.tab_stops.add_tab_stop(Inches(0.35))
            r = p.add_run(f"{i}.\t" if ordered else "•\t")
            if self.size():
                r.font.size = Pt(self.size())
            add_inline(p, li, self.size())

    def references(self, node):
        for li in node.findall("li"):
            p = self.para(style="Reference")
            pf = p.paragraph_format
            pf.left_indent = Inches(0.45); pf.first_line_indent = Inches(-0.45)
            pf.tab_stops.add_tab_stop(Inches(0.45))
            rn = li.find("span")
            p.add_run(rn.text + "\t").font.size = Pt(11)
            inl = Inline(10)
            if rn.tail:
                inl.run(p, rn.tail, {})
            for child in list(li)[1:]:
                inl.add(p, child, {})
                if child.tail:
                    inl.run(p, child.tail, {})

    # dispatch --------------------------------------------------------
    def walk(self, root):
        children = list(root)
        i = 0
        while i < len(children):
            n = children[i]
            tag = n.tag if isinstance(n.tag, str) else ""
            cls = n.get("class") or ""
            if tag == "h1":
                self.heading1(n)
            elif tag == "h2":
                self.para(n, style="Heading 2")
            elif tag == "h3":
                self.para(n, style="Heading 3")
            elif tag == "p":
                if "tnote" in cls or "note" in cls:
                    self.para(n, style="Note", size=10)
                else:
                    self.para(n)
            elif tag == "ul":
                self.list_(n, False)
            elif tag == "ol":
                if "refs" in cls:
                    self.references(n)
                else:
                    self.list_(n, True)
            elif tag == "div" and cls == "tcap":
                self.table(n, children[i + 1]); i += 1
            elif tag == "figure":
                self.figure(n)
            elif tag == "div" and "eq" in cls.split():
                self.equation(n)
            elif tag == "div" and "box" in cls:
                self.box(n, "FCF8F0", "B7791F") if "warn" in cls else self.box(n)
            elif tag == "div" and "kpis" in cls:
                self.kpis(n)
            elif tag == "pre":
                self.pre(n)
            elif tag == "table":
                self.table(None, n)
            i += 1

    def heading1(self, n):
        cls = n.get("class") or ""
        if "chapter" in cls or "appendix" in cls:
            no = n.find("span[@class='chap-no']").text
            title = "".join(n.find("span[@class='chap-title']").itertext())
            later_appendix = "appendix" in cls and self.appendix
            if "appendix" in cls:
                self.appendix = True
            p = self.doc.add_paragraph(style="Heading 1")
            p.add_run(f"{no}: {title}")
            if later_appendix:
                # short appendices follow each other instead of each starting a page
                p.paragraph_format.page_break_before = False
                p.paragraph_format.space_before = Pt(24)
        else:
            p = self.doc.add_paragraph(style="Heading 1")
            p.add_run("".join(n.itertext()).strip())
        hid = n.get("id")
        if hid:
            bookmark(p, hid)


_bm = [0]


def bookmark(p, name):
    _bm[0] += 1
    s = OxmlElement("w:bookmarkStart"); s.set(qn("w:id"), str(_bm[0])); s.set(qn("w:name"), name.replace("-", "_")[:40])
    e = OxmlElement("w:bookmarkEnd"); e.set(qn("w:id"), str(_bm[0]))
    p._p.insert(0, s); p._p.append(e)


# ---------------------------------------------------------------- front matter
def centered(doc, text, size=12, bold=False, before=0, after=0, caps=False, color=None, spacing=1.15):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(before); p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = spacing
    r = p.add_run(text.upper() if caps else text)
    r.font.size = Pt(size); r.bold = bold
    if color:
        r.font.color.rgb = color
    return p


def title_page(doc):
    centered(doc, TITLE, 18, True, before=18, after=24, caps=True, color=ACCENT)
    centered(doc, "Submitted in partial fulfillment of the requirements", 12, caps=True)
    centered(doc, "of the degree of", 12, caps=True, after=10)
    centered(doc, "Bachelor of Technology in Computer Engineering", 13, True, caps=True, after=14)
    centered(doc, "By", 12, caps=True, after=10)
    t = doc.add_table(rows=len(STUDENTS), cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (name, roll) in enumerate(STUDENTS):
        for j, txt in enumerate((name.upper(), f"(ROLL NO. {roll})")):
            p = t.cell(i, j).paragraphs[0]
            p.paragraph_format.line_spacing = 1.2; p.paragraph_format.space_after = Pt(0)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.add_run(txt).font.size = Pt(12)
        t.cell(i, 0).width = Inches(2.3); t.cell(i, 1).width = Inches(2.3)
    centered(doc, "Under the Guidance of", 12, before=18, caps=True)
    centered(doc, "Dr. Kavita Shirsat", 12, True, caps=True, after=14)
    centered(doc, "Department of Computer Engineering", 13, True, caps=True, after=8)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    p.add_run().add_picture(str(IMG / "vit_logo.png"), width=Inches(2.4))
    centered(doc, "(An Autonomous Institute Affiliated to University of Mumbai)", 11, caps=True)
    centered(doc, "Vidyalankar Institute of Technology", 13, True, caps=True)
    centered(doc, "Wadala(E), Mumbai-400437", 12, caps=True, after=14)
    centered(doc, "University of Mumbai", 13, True, caps=True)
    centered(doc, "2026-27", 13, True)


def student_lines(doc, size=12):
    t = doc.add_table(rows=len(STUDENTS), cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (name, roll) in enumerate(STUDENTS):
        for j, txt in enumerate((name, f"(Roll No. {roll})")):
            p = t.cell(i, j).paragraphs[0]
            p.paragraph_format.line_spacing = 1.3; p.paragraph_format.space_after = Pt(0)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.add_run(txt).font.size = Pt(size)
        t.cell(i, 0).width = Inches(2.3); t.cell(i, 1).width = Inches(2.3)


def front_pages(doc):
    # Specimen B
    p = doc.add_paragraph("Certificate of Approval".upper(), style="Front Title")
    centered(doc, "This is to certify that the project entitled", before=24, spacing=1.5)
    centered(doc, f"“{TITLE}”", 13, True, before=6, after=6, spacing=1.3)
    centered(doc, "is a bonafide work of", after=10, spacing=1.5)
    student_lines(doc)
    centered(doc, "submitted to the University of Mumbai in partial fulfillment of the requirement for the award of the "
                  "degree of", before=14, spacing=1.5)
    centered(doc, "Undergraduate in “Computer Engineering”.", spacing=1.5)
    sig = doc.add_table(rows=3, cols=3)
    sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, (role, name) in enumerate((("Guide", "Dr. Kavita Shirsat"), ("Head of Department", "Dr. Ravindra Sangle"),
                                      ("Principal", "Dr. Sangeeta Joshi"))):
        for i, (txt, b) in enumerate((("\n\n\n\n_____________________", False), (role, False), (name, True))):
            c = sig.cell(i, j).paragraphs[0]; c.alignment = WD_ALIGN_PARAGRAPH.CENTER
            c.paragraph_format.line_spacing = 1.15; c.paragraph_format.space_after = Pt(0)
            r = c.add_run(txt); r.bold = b
    # Specimen C
    doc.add_paragraph("Project Report Approval for", style="Front Title")
    centered(doc, "B.Tech in Computer Engineering", 14, True, after=24)
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(10)
    p.add_run("This project report entitled ")
    p.add_run(TITLE).bold = True
    p.add_run(" by")
    student_lines(doc)
    p = doc.add_paragraph("is approved for the degree of Bachelor of Technology in Computer Engineering.")
    p.paragraph_format.space_before = Pt(12)
    doc.add_paragraph().paragraph_format.space_after = Pt(30)
    p = doc.add_paragraph(); p.add_run("Examiners").bold = True
    for k in (1, 2):
        p = doc.add_paragraph(f"{k}. ---------------------------------------------")
        p.paragraph_format.space_before = Pt(26)
    p = doc.add_paragraph("Date:"); p.paragraph_format.space_before = Pt(40)
    doc.add_paragraph("Place:")
    # Specimen D
    doc.add_paragraph("Declaration", style="Front Title")
    doc.add_paragraph(
        "We declare that this written submission represents our ideas in our own words and where others' ideas or words "
        "have been included, we have adequately cited and referenced the original sources. We also declare that we have "
        "adhered to all principles of academic honesty and integrity and have not misrepresented or fabricated or falsified "
        "any idea/data/fact/source in our submission. We understand that any violation of the above will be cause for "
        "disciplinary action by the Institute and can also evoke penal action from the sources which have thus not been "
        "properly cited or from whom proper permission has not been taken when needed.")
    doc.add_paragraph().paragraph_format.space_after = Pt(12)
    t = doc.add_table(rows=len(STUDENTS) + 1, cols=4)
    set_table_borders(t, color="555555")
    for j, h in enumerate(("Sr. No.", "Name of Student", "Roll No.", "Signature")):
        c = t.cell(0, j).paragraphs[0]; c.add_run(h).bold = True; c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, (name, roll) in enumerate(STUDENTS, 1):
        for j, txt in enumerate((f"{i}.", name, roll, "")):
            c = t.cell(i, j).paragraphs[0]; c.add_run(txt)
            c.alignment = WD_ALIGN_PARAGRAPH.CENTER if j != 1 else WD_ALIGN_PARAGRAPH.LEFT
            c.paragraph_format.space_before = Pt(8); c.paragraph_format.space_after = Pt(8)
    for row in t.rows:
        for j, w in enumerate((0.8, 2.4, 1.5, 1.8)):
            row.cells[j].width = Inches(w)
    p = doc.add_paragraph("Date:"); p.paragraph_format.space_before = Pt(30)
    # Acknowledgement
    doc.add_paragraph("Acknowledgement", style="Heading 1")
    for txt in (
        "We express our sincere gratitude to our project guide, Dr. Kavita Shirsat, Department of Computer Engineering, "
        "Vidyalankar Institute of Technology, for her guidance, encouragement and critical feedback at every stage of this "
        "project, from the first study of the farmers' problem and our early transfer-learning experiments to the final "
        "evaluation of CottonNet and its safeguards.",
        "We thank the Head of the Department of Computer Engineering, Dr. Ravindra Sangle, and the Principal, Dr. Sangeeta "
        "Joshi, for the facilities and the academic environment that made this work possible, and the department's project "
        "coordinators for their reviews and suggestions.",
        "We are grateful to the laboratory staff for access to the GPU workstation on which our models were trained, and to "
        "the scientists of ICAR–CICR, NIPHM, the Directorate of Plant Protection, Quarantine & Storage and the Krishi Vigyan "
        "Kendras, whose published guidance forms the knowledge base of the application.",
        "Finally, we thank our families and friends for their patience and support throughout the year."):
        doc.add_paragraph(txt)
    p = doc.add_paragraph("\n".join(n for n, _ in STUDENTS))
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT; p.paragraph_format.space_before = Pt(30)
    # Abstract
    doc.add_paragraph("Abstract", style="Heading 1")
    for txt in ABSTRACT:
        doc.add_paragraph(txt)
    p = doc.add_paragraph(); p.add_run("Keywords: ").bold = True; p.add_run(KEYWORDS)
    words = sum(len(t.split()) for t in ABSTRACT)
    print(f"abstract: {words} words")
    # Contents lists (Word fills them)
    doc.add_paragraph("Table of Contents", style="Front Title")
    add_field(field_para(doc), 'TOC \\o "1-3" \\h \\z \\u', "Right-click and choose Update Field to build the contents.")
    doc.add_paragraph("List of Figures", style="Heading 1")
    add_field(field_para(doc), 'TOC \\h \\z \\t "Figure Caption,1"', "Update field.")
    doc.add_paragraph("List of Tables", style="Heading 1")
    add_field(field_para(doc), 'TOC \\h \\z \\t "Table Caption,1"', "Update field.")


def field_para(doc):
    """Paragraph holding a contents field. Its closing mark is made 1 pt high, so it can never
    spill alone onto a new page when the list ends at the bottom of a page."""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_after = Pt(0); pf.space_before = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY; pf.line_spacing = Pt(1)
    mark = OxmlElement("w:rPr"); sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "2"); mark.append(sz)
    p._p.get_or_add_pPr().append(mark)
    return p


# ---------------------------------------------------------------- sections
def footer_page_number(section):
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(p, "PAGE", "1")
    for r in p.runs:
        r.font.size = Pt(11); r.font.name = FONT


def body_header(section):
    section.header.is_linked_to_previous = False
    p = section.header.paragraphs[0]
    p.paragraph_format.tab_stops.add_tab_stop(Inches(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
    r = p.add_run("CottonKavach\t"); r.italic = True; r.font.size = Pt(9.5); r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    add_field(p, 'STYLEREF "Heading 1"', "Chapter")
    for r in p.runs[1:]:
        r.italic = True; r.font.size = Pt(9.5); r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    para_border_bottom(p)


def letter(section, left=1.0):
    section.page_width = Inches(8.5); section.page_height = Inches(11)
    section.top_margin = section.bottom_margin = Inches(1)
    section.left_margin = Inches(left); section.right_margin = Inches(1)
    section.header_distance = Inches(0.45); section.footer_distance = Inches(0.45)


# ---------------------------------------------------------------- diagrams
def render_diagrams(names):
    out = HERE / "build" / "img"
    html = "".join(f'<h3>diag_{n}</h3><div class="d" style="width:156mm">{getattr(diagrams, n)()}</div>' for n in names)
    page = HERE / "build" / "diagrams_all.html"
    page.write_text(f"<html><body style='font-family:Arial;margin:0'>{html}</body></html>", encoding="utf-8")
    env = dict(os.environ, SHOT_SCALE="3.6")
    subprocess.run(["node", str(HERE / "render.mjs"), "shots", str(page), str(out)], check=True, env=env)


def word_finish():
    """Let Word update the TOC / lists and export the PDF."""
    ps = f"""
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
$d = $w.Documents.Open('{OUT_DOCX}')
$d.Fields.Update() | Out-Null
foreach ($t in $d.TablesOfContents) {{ $t.Update() | Out-Null }}
$d.Repaginate()
foreach ($t in $d.TablesOfContents) {{ $t.Update() | Out-Null }}
$d.Fields.Update() | Out-Null
$d.Save()
$d.ExportAsFixedFormat('{OUT_PDF}', 17, $false, 0, 0, 1, 1, 0, $true, $true, 1, $true, $true, $false)
"pages: " + $d.ComputeStatistics(2)
$d.Close(0)
$w.Quit()
"""
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip()[:2000])


def main():
    doc_src = Doc()
    parts = [p for p in doc_src.parts if not p.name.startswith("00_front")]
    raw = "\n".join(p.read_text(encoding="utf-8") for p in parts)
    svg_names = sorted(set(re.findall(r"\{\{svg:(\w+)\}\}", raw)))
    if "--no-render" not in sys.argv:
        render_diagrams(svg_names)
    raw = re.sub(r"\{\{svg:(\w+)\}\}", lambda m: "{{img:diag_" + m.group(1) + ".png}}", raw)
    raw = re.sub(r"\{\{img:(chart_\w+)\.svg\}\}", lambda m: "{{img:" + m.group(1) + ".png}}", raw)
    body = doc_src.resolve(doc_src.number(raw))
    body = body.replace("<!--REFERENCES-->", doc_src.references_html())
    body = re.sub(r'(<span class="num">[^<]*)</span>', lambda m: m.group(1) + "</span> ", body)
    root = lhtml.fragment_fromstring(body, create_parent="div")

    doc = Document()
    setup_styles(doc)
    sec = doc.sections[0]
    letter(sec)
    title_page(doc)
    # preliminary pages, Roman numerals
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    letter(sec2)
    page_number_format(sec2, "upperRoman", 1)
    footer_page_number(sec2)
    sec2.header.is_linked_to_previous = False
    front_pages(doc)
    b = Builder(doc)
    # abbreviations belong to the preliminary pages
    nodes = list(root)
    split = next(i for i, n in enumerate(nodes) if n.tag == "h1" and n.get("id") == "ch-intro")
    pre_root = lhtml.fragment_fromstring("<div></div>")
    for n in nodes[:split]:
        pre_root.append(n)
    b.walk(pre_root)
    # main body, Arabic numerals
    sec3 = doc.add_section(WD_SECTION.NEW_PAGE)
    letter(sec3)
    page_number_format(sec3, "decimal", 1)
    footer_page_number(sec3)
    body_header(sec3)
    b.walk(root)
    doc.core_properties.title = TITLE
    doc.core_properties.author = "Srishti Yadav, Prashi Rawal, Tanisha Sharma, Purvaj Gaonkar"
    doc.core_properties.subject = "B.Tech Computer Engineering project report, Vidyalankar Institute of Technology, 2026-27"
    doc.save(OUT_DOCX)
    print("saved", OUT_DOCX, f"({len(doc_src.figures)} figures, {len(doc_src.tables)} tables, {len(doc_src.cites)} references)")
    if "--no-word" not in sys.argv:
        word_finish()


if __name__ == "__main__":
    main()
