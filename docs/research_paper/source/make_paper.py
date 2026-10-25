"""Build the CottonKavach technical paper from the college template (Technical_Paper_Format.docx).

    cd docs/research_paper/source
    python make_paper.py      # -> ../CottonKavach_Technical_Paper.docx and .pdf

The template is in Word's Strict format; Word first re-saves it as template_transitional.docx.
Its styles carry the IEEE numbering (I., A., Fig. n., TABLE I, [n]), so text is written without numbers.
Needs python-docx, matplotlib and Microsoft Word (for the equations and the PDF).
"""
import copy
import re
import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from lxml import etree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from refs import REFS  # noqa: E402

IMG = HERE / "img"
PIMG = HERE / "charts"
TEMPLATE = HERE / "template_transitional.docx"
OUT_DOCX = HERE.parent / "CottonKavach_Technical_Paper.docx"
OUT_PDF = HERE.parent / "CottonKavach_Technical_Paper.pdf"
MML2OMML = Path(r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL")
COL_W = 3.35
FULL_W = 7.0

TITLE = ("CottonKavach: Uncertainty-Aware Agentic AI with Neuro-Symbolic Multimodal Fusion and "
         "Human‑in‑the‑Loop Safety for Voice-First Cotton Advisory")
AUTHORS = [
    ("Tanisha Sharma", "tanisha.sharma@vit.edu.in"),
    ("Srishti Yadav", "srishti.yadav@vit.edu.in"),
    ("Prashi Rawal", "prashi.rawal@vit.edu.in"),
    ("Purvaj Gaonkar", "purvaj.gaonkar@vit.edu.in"),
    ("Dr. Kavita Shirsat", "kavita.shirsat@vit.edu.in"),
]
AFFIL = "Department of Computer Engineering\nVidyalankar Institute of Technology\nMumbai, India"

BLUE, ORANGE, AQUA, INK, MUTED = "#2a78d6", "#eb6834", "#1baf7a", "#1d1d1b", "#52514e"


# ------------------------------------------------------------------ charts at column width
def charts():
    PIMG.mkdir(exist_ok=True)
    plt.rcParams.update({"font.family": "Arial", "font.size": 7.5, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": MUTED, "xtick.color": MUTED, "axes.grid": True, "grid.color": "#dddddd",
                         "grid.linewidth": 0.5, "axes.axisbelow": True, "legend.frameon": False})

    def save(fig, name):
        fig.savefig(PIMG / f"{name}.png", dpi=400, bbox_inches="tight", pad_inches=0.03)
        plt.close(fig)

    # CottonNet test confusion matrix
    m = np.array([[35, 0, 0, 2, 0], [0, 59, 0, 2, 0], [0, 0, 46, 0, 0], [0, 7, 0, 29, 0], [0, 0, 0, 0, 40]])
    labels = ["Bact. blight", "Curl virus", "Fus. wilt", "Healthy", "Vert. wilt"]
    norm = m / m.sum(1, keepdims=True)
    fig, ax = plt.subplots(figsize=(3.2, 2.7))
    ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
    for r in range(5):
        for c in range(5):
            ax.text(c, r, m[r, c], ha="center", va="center", fontsize=8, color="white" if norm[r, c] > .55 else INK)
    ax.set_xticks(range(5), labels, rotation=35, ha="right"); ax.set_yticks(range(5), labels)
    ax.set_xlabel("predicted"); ax.set_ylabel("true"); ax.grid(False)
    save(fig, "p_confusion")

    # audit ladder
    fig, ax = plt.subplots(figsize=(3.35, 2.0))
    names = ["Statistics-only forest", "Internal test (220)", "Masked leaves, original bg.", "In-family background",
             "Held-out background", "Outside photos (17)"]
    vals = [86.4, 95.0, 93.3, 88.6, 81.4, 47.1]
    ax.barh(range(6), vals, color=BLUE, height=0.6, edgecolor="white")
    for i, v in enumerate(vals):
        ax.text(v + 1, i, f"{v:.1f}", va="center", fontsize=7)
    ax.set_yticks(range(6), names); ax.invert_yaxis(); ax.grid(axis="y", visible=False); ax.set_xlim(0, 108)
    ax.set_xlabel("accuracy (%)")
    save(fig, "p_audit")

    # transfer learning vs CottonNet
    fig, ax = plt.subplots(figsize=(3.35, 2.1))
    rows = [("DenseNet121, binary", 99.48, 0), ("InceptionV3, binary", 95.15, 0), ("InceptionV3, 4-cl., leaked", 95.71, 0),
            ("Inception, 7-cl., val. only", 98.37, 0), ("EfficientNetB0, 4-cl., clean", 66.67, 1), ("CottonNet, 5-cl., clean", 95.0, 1)]
    for i, (n, v, clean) in enumerate(rows):
        ax.barh(i, v, color=AQUA if clean else ORANGE, height=0.6, edgecolor="white")
        ax.text(v + 1, i, f"{v:.1f}", va="center", fontsize=7)
    ax.set_yticks(range(6), [r[0] for r in rows]); ax.invert_yaxis(); ax.grid(axis="y", visible=False); ax.set_xlim(0, 112)
    ax.set_xlabel("reported accuracy (%)")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=ORANGE, label="binary, leaked or no test set"), Patch(color=AQUA, label="multi-class, leak-free")],
              fontsize=6.5, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
    save(fig, "p_transfer")

    # second opinion safety
    fig, ax = plt.subplots(figsize=(3.35, 2.1))
    meas = ["Photo alone correct", "Description alone correct", "Agreements correct", "Wrong photo answers caught",
            "Wrong answers passed on"]
    a = [8 / 23, 23 / 23, 8 / 8, 15 / 15, 0 / 23]
    b = [40 / 115, 102 / 115, 40 / 41, 75 / 75, 0 / 115]
    y = np.arange(5)
    ax.barh(y - .18, [v * 100 for v in a], .34, color=BLUE, label="benchmark (23)")
    ax.barh(y + .18, [v * 100 for v in b], .34, color=ORANGE, label="20 % wrong answers (115)")
    for i in range(5):
        ax.text(a[i] * 100 + 1, i - .18, f"{a[i]*100:.0f}", va="center", fontsize=6.5)
        ax.text(b[i] * 100 + 1, i + .18, f"{b[i]*100:.0f}", va="center", fontsize=6.5, color=MUTED)
    ax.set_yticks(y, meas); ax.invert_yaxis(); ax.grid(axis="y", visible=False); ax.set_xlim(0, 115)
    ax.set_xlabel("share of cases (%)")
    ax.legend(fontsize=6.5, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
    save(fig, "p_second")


# ------------------------------------------------------------------ text helpers
CITED = []


def cite(text):
    def rep(m):
        nums = []
        for k in m.group(1).split(","):
            k = k.strip()
            if k not in REFS:
                raise KeyError(k)
            if k not in CITED:
                CITED.append(k)
            nums.append(CITED.index(k) + 1)
        nums.sort()
        out, run = [], [nums[0]]
        for n in nums[1:]:
            if n == run[-1] + 1:
                run.append(n)
            else:
                out.append(run); run = [n]
        out.append(run)
        return ", ".join(f"[{r[0]}]–[{r[-1]}]" if len(r) > 2 else ", ".join(f"[{x}]" for x in r) for r in out)
    return re.sub(r"\{([a-z0-9_,\s]+)\}", rep, text)


def runs(p, text, size=None):
    """Add text with **bold** and *italic* markup."""
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not part:
            continue
        if part.startswith("**"):
            r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith("*"):
            r = p.add_run(part[1:-1]); r.italic = True
        else:
            r = p.add_run(part)
        if size:
            r.font.size = Pt(size)


def html_runs(p, html):
    for part in re.split(r"(<i>.*?</i>)", html):
        if not part:
            continue
        txt = re.sub(r"<[^>]+>", "", part).replace("&amp;", "&")
        r = p.add_run(txt)
        if part.startswith("<i>"):
            r.italic = True


_xslt = None


def omml(mathml):
    global _xslt
    if _xslt is None:
        _xslt = etree.XSLT(etree.parse(str(MML2OMML)))
    tree = etree.fromstring(f'<math xmlns="http://www.w3.org/1998/Math/MathML">{mathml}</math>'.encode("utf-8"))
    return etree.tostring(_xslt(tree).getroot())


# ------------------------------------------------------------------ document assembly
class Paper:
    def __init__(self):
        self.doc = Document(TEMPLATE)
        body = self.doc.element.body
        els = list(body)
        self.final_sect = els[-1]
        # section properties to reuse: two-column body and one-column full width
        sects = [p for p in body.iter(qn("w:sectPr"))]
        self.two_col = copy.deepcopy(next(s for s in sects if s.find(qn("w:cols")) is not None and s.find(qn("w:cols")).get(qn("w:num")) == "2"))
        self.one_col = copy.deepcopy(self.final_sect)
        # keep: title (0), sub-title note (1, removed), section end (2), author table (3), section ends (4, 5)
        self.title_p, note_p, self.table_el = els[0], els[1], els[3]
        for el in els[6:-1]:
            body.remove(el)
        body.remove(note_p)
        # the body after the authors is two-column: make the final section two-column
        body.remove(self.final_sect)
        new_final = copy.deepcopy(self.two_col)
        body.append(new_final)
        self.body = body
        self.anchor = new_final
        # the template's first-page footer holds the IEEE copyright placeholder (XXX-X-XXXX... ©20XX IEEE)
        for s in self.doc.sections:
            for footer in (s.footer, s.first_page_footer, s.even_page_footer):
                for p in footer.paragraphs:
                    for r in p.runs:
                        r.text = ""

    def _insert(self, el):
        self.anchor.addprevious(el)

    def par(self, style, text="", size=None, align=None):
        p = self.doc.add_paragraph(style=style)
        self.body.remove(p._p)
        self._insert(p._p)
        if text:
            runs(p, cite(text), size)
        if align is not None:
            p.alignment = align
        return p

    def set_title_and_authors(self):
        from docx.text.paragraph import Paragraph
        tp = Paragraph(self.title_p, self.doc._body)
        first = tp.runs[0]
        for r in tp.runs[1:]:
            r._r.getparent().remove(r._r)
        first.text = TITLE
        table = self.doc.tables[0]
        rows = table.rows
        template_rows = [copy.deepcopy(r._tr) for r in rows[:4]]   # name, affiliation, email, spacer
        # need 3 author pairs: 4 + 4 + 3 rows
        while len(table.rows) < 11:
            src = template_rows[len(table.rows) % 4]
            table._tbl.append(copy.deepcopy(src))
        pairs = [AUTHORS[0:2], AUTHORS[2:4], AUTHORS[4:5]]
        for b, pair in enumerate(pairs):
            for c in range(2):
                author = pair[c] if c < len(pair) else None
                for k, value in enumerate((author[0] if author else "", AFFIL if author else "", author[1] if author else "")):
                    cell = table.rows[b * 4 + k].cells[c]
                    p = cell.paragraphs[0]
                    for extra in cell.paragraphs[1:]:
                        extra._p.getparent().remove(extra._p)
                    rs = p.runs
                    keep = rs[0] if rs else p.add_run()
                    for r in rs[1:]:
                        r._r.getparent().remove(r._r)
                    keep.text = ""
                    lines = value.split("\n")
                    for i, line in enumerate(lines):
                        if i:
                            keep.add_break()
                        keep.add_text(line)
        # the guide sits alone in the last row: merge the two cells so the name is centred
        for k in range(3):
            row = table.rows[8 + k]
            merged = row.cells[0].merge(row.cells[1])
            for extra in merged.paragraphs[1:]:
                if not extra.text.strip():
                    extra._p.getparent().remove(extra._p)

    def bullets(self, items):
        for it in items:
            self.par("bullet list", it)

    def equation(self, mathml, number):
        p = self.par("equation")
        p.add_run("\t")
        p._p.append(parse_xml(omml(mathml)))
        p.add_run(f"\t({number})")

    def figure(self, path, width, caption):
        p = self.par("Body Text", align=WD_ALIGN_PARAGRAPH.CENTER)
        p.paragraph_format.first_line_indent = Inches(0)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(path), width=Inches(width))
        self.par("figure caption", caption)

    def full_width(self, build):
        """Content spanning both columns between two continuous section breaks."""
        end_two = self.doc.add_paragraph(); self.body.remove(end_two._p); self._insert(end_two._p)
        end_two._p.get_or_add_pPr().append(copy.deepcopy(self.two_col))
        build()
        end_one = self.doc.add_paragraph(); self.body.remove(end_one._p); self._insert(end_one._p)
        sp = copy.deepcopy(self.one_col)
        t = sp.find(qn("w:type"))
        if t is None:
            t = OxmlElement("w:type"); sp.insert(0, t)
        t.set(qn("w:val"), "continuous")
        end_one._p.get_or_add_pPr().append(sp)

    def screens(self, files, caption):
        def build():
            t = self.doc.add_table(rows=2, cols=len(files))
            self.body.remove(t._tbl); self._insert(t._tbl)
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for i, (f, label) in enumerate(files):
                p = t.cell(0, i).paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(str(IMG / f), width=Inches(1.3))
                q = t.cell(1, i).paragraphs[0]; q.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = q.add_run(label); r.font.size = Pt(8)
            self.par("figure caption", caption)
        self.full_width(build)

    def table(self, caption, header, rows, widths=None, size=8, aligns=None):
        """Booktabs-style table: heavy top and bottom rules, a light rule under the shaded header, no inner lines.
        A first cell in **bold** marks a total row, which gets a rule above it. The table never splits."""
        cap = self.par("table head", caption)
        cap.paragraph_format.keep_with_next = True
        t = self.doc.add_table(rows=len(rows) + 1, cols=len(header))
        self.body.remove(t._tbl); self._insert(t._tbl)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        widths = widths or [COL_W / len(header)] * len(header)
        tblPr = t._tbl.tblPr

        def el(tag, **attrs):
            e = OxmlElement(f"w:{tag}")
            for k, v in attrs.items():
                e.set(qn(f"w:{k}"), str(v))
            return e

        def rule(parent, edge, sz):
            parent.append(el(edge, val="single", sz=sz, space=0, color="000000"))

        tblW = tblPr.find(qn("w:tblW"))
        if tblW is None:
            tblW = el("tblW"); tblPr.append(tblW)
        tblW.set(qn("w:w"), str(int(sum(widths) * 1440))); tblW.set(qn("w:type"), "dxa")
        borders = el("tblBorders")
        rule(borders, "top", 12); rule(borders, "bottom", 12)
        margins = el("tblCellMar")
        for edge, w in (("top", 30), ("left", 70), ("bottom", 30), ("right", 70)):
            margins.append(el(edge, w=w, type="dxa"))
        # schema order: ... tblW, jc, tblBorders, shd, tblLayout, tblCellMar, tblLook
        layout = tblPr.find(qn("w:tblLayout"))
        (layout if layout is not None else tblPr.find(qn("w:tblLook"))).addprevious(borders)
        look = tblPr.find(qn("w:tblLook"))
        (look.addprevious(margins) if look is not None else tblPr.append(margins))
        grid = t._tbl.tblGrid
        for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
            gc.set(qn("w:w"), str(int(w * 1440)))

        all_rows = [header] + rows
        for r, values in enumerate(all_rows):
            tr = t.rows[r]._tr
            trPr = tr.get_or_add_trPr()
            trPr.append(el("cantSplit"))
            if r == 0:
                trPr.append(el("tblHeader"))
            total = r > 0 and values[0].startswith("**")
            for c, v in enumerate(values):
                cell = t.cell(r, c)
                cell.width = Inches(widths[c])
                tcPr = cell._tc.get_or_add_tcPr()   # schema order: tcW, tcBorders, shd, vAlign
                if r == 0 or total:
                    tcb = el("tcBorders")
                    rule(tcb, "top" if total else "bottom", 6)
                    tcPr.append(tcb)
                if r == 0:
                    tcPr.append(el("shd", val="clear", color="auto", fill="EDEDED"))
                tcPr.append(el("vAlign", val="center"))
                p = cell.paragraphs[0]
                pf = p.paragraph_format
                pf.space_after = Pt(0); pf.space_before = Pt(0); pf.line_spacing = 1.0
                pf.first_line_indent = Inches(0)
                pf.keep_with_next = r < len(all_rows) - 1
                a = aligns[c] if aligns else ("l" if c == 0 else "c")
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if a == "l" else WD_ALIGN_PARAGRAPH.CENTER
                runs(p, cite(v), size)
                if r == 0:
                    for run in p.runs:
                        run.bold = True
        sp = self.par("Body Text"); sp.paragraph_format.space_after = Pt(2)
        sp.paragraph_format.line_spacing = Pt(6)

    def references(self):
        for k in CITED:
            p = self.par("references")
            html_runs(p, REFS[k])


def write(pp):
    P = pp.par
    a = pp.par("Abstract")
    r = a.add_run("Abstract—"); r.bold = True; r.italic = True
    runs(a, cite(
        "Photo-based cotton disease classifiers routinely report more than 95 % accuracy, yet they can fail silently on "
        "farmers' own photographs. We present CottonKavach, an uncertainty-aware, safety-gated agentic advisory system for Indian cotton farmers in "
        "English, Marathi and Hindi, built so that its vision model never acts alone. Our transfer-learning baselines reached "
        "95.71 % on four classes until augmented duplicates were removed from the test split, after which accuracy fell to "
        "66.67 %. We therefore designed CottonNet, a 7.92 M-parameter residual network with squeeze-and-excitation attention "
        "trained from scratch on a de-duplicated, group-split dataset of 1,470 images. It reaches 95.0 % test accuracy "
        "(95 % CI 92.0–97.8 %) and runs in 0.43 s per photo on a laptop CPU, but a shortcut audit shows 86.4 % accuracy from "
        "global image statistics alone and 47 % on outside photographs. The application fuses the photo with the farmer's "
        "spoken description, interpreted against the Government of India IPM package through adaptive questions, into six "
        "explicit verdicts; registered treatments unlock only after confirmation, and other cases go to an expert. On a "
        "benchmark of 23 outside photographs with simulated farmers, the photo alone was right 35 % of the time, yet no wrong "
        "answer reached the farmer without an expert, also when one answer in five was wrong. A tool-calling assistant "
        "answers with citations from official guidance and live farm data."))
    k = pp.par("Keywords")
    r = k.add_run("Keywords—"); r.bold = True; r.italic = True
    runs(k, "agentic AI, cotton leaf disease, neuro-symbolic fusion, multimodal second opinion, selective prediction, "
            "shortcut learning, retrieval-augmented generation, human-in-the-loop, voice interface")

    H1 = lambda t: P("Heading 1", t)
    H2 = lambda t: P("Heading 2", t)
    B = lambda t: P("Body Text", t)

    H1("Introduction")
    B("Cotton supports millions of smallholder farmers in India, and in Maharashtra most of it is a rain-fed crop on small "
      "holdings, where a single wrong decision in a critical week can cost much of the season's income. Advice is scattered "
      "across packages of practice, extension centres, market portals and dealers, and is rarely in the farmer's language "
      "or tied to the farmer's own field {cicr,niphm}. Phone-based advice is known to change practice at low cost "
      "{fabregas,cole}, which makes a field-aware advisory application an attractive target.")
    B("Photo diagnosis is the most visible part of such an application, and deep networks report 96–99 % on cotton "
      "leaves {azath,vitkab,multicotnet}. The same literature warns that accuracy collapses on photographs from other sources "
      "{mohanty,barbedo,plantdoc} because networks learn shortcuts such as background and photographic style {geirhos}. "
      "For an advisory tool, a confident wrong answer is worse than no answer: it can lead to a wrong spray.")
    B("This paper reports a system designed around that risk. Its contributions are:")
    pp.bullets([
        "An account of how a leaked split inflated our transfer-learning results, and CottonNet, a compact network trained "
        "from scratch and evaluated without leakage, with a four-part shortcut audit and a calibrated reject option.",
        "A photo + spoken-description second opinion with six explicit verdicts, grounded in the Government of India IPM "
        "package, and a gate that releases registered treatments only after confirmation.",
        "A tool-calling assistant that answers in Marathi, Hindi or English with citations, and an evaluation of each AI "
        "component, including a benchmark showing that no wrong photo answer reached the farmer.",
    ])

    H1("Related Work")
    B("PlantVillage made deep learning practical for plant pathology {plantvillage}, and models trained on it reached 99 % "
      "but about 31 % on images from other sources {mohanty}. Barbedo found data variety to matter more than architecture "
      "{barbedo}, and PlantDoc showed that laboratory-trained models fail in the field {plantdoc}. Cotton studies report "
      "96.4 % with a custom CNN {azath}, 98.7 % with Xception {islam}, 98.05 % with a vision transformer {vitkab} and 96.6 % "
      "with multispatial attention {multicotnet}, all on internal splits. Shortcut learning {geirhos} and background "
      "reliance {xiao} explain such gaps. Temperature scaling {guo}, selective classification {geifman} and maximum-softmax "
      "baselines {hendrycks} support abstention; learning to defer {defer} motivates expert escalation. Retrieval-augmented "
      "generation {rag} and tool use {react,toolformer} ground language-model answers; Farmer.Chat applied them to "
      "agriculture {farmerchat}. Voice interfaces suit low-literacy users {medhi,avaaj}. We found no cotton system that "
      "cross-checks a photo against the farmer's description and gates treatment advice on that check.")

    H1("Preliminary Study: Transfer Learning and Leakage")
    B("We first fine-tuned ImageNet backbones, freezing the backbone before unfreezing it at a lower learning rate "
      "(Table I, Fig. 1). Binary screens worked: DenseNet121 classified 763 of 767 test leaves correctly. On four classes, "
      "InceptionV3 trained on all 3,568 Mendeley files {mendeley} reached 95.71 %, but most files were augmented copies made "
      "before the split, so variants of one leaf could sit in both training and test sets. Trained on the 980 originals "
      "only, EfficientNetB0 reached 66.67 % with macro-F1 0.417, and 80.5 % of those images were healthy. We concluded "
      "that the evaluation, not the backbone, was the problem, and rebuilt the dataset and the model.")
    pp.table("Transfer-Learning Experiments",
             ["Model", "Task", "Images", "Test acc."],
             [["InceptionV3", "binary", "2,609", "95.15 %"], ["DenseNet121", "binary", "3,834", "99.48 %"],
              ["InceptionV3", "4-class, leaked", "3,568", "95.71 %"], ["EfficientNetB0", "4-class, originals", "980", "66.67 %"],
              ["Inception", "7-class", "18,251", "val. 98.37 %"]], [0.95, 1.05, 0.55, 0.8])
    pp.figure(PIMG / "p_transfer.png", COL_W, "Reported accuracy of the early models and CottonNet, coloured by whether the "
                                             "evaluation controlled leakage on a multi-class task.")

    H1("System Overview")
    B("CottonKavach is a progressive web application (React) backed by a FastAPI server with 90 REST operations over 24 "
      "tables. It covers the season: growth stage from days after sowing, hourly spray windows, pest risk against economic "
      "thresholds {niphm}, mandi prices against the Minimum Support Price {agmarknet}, yield estimates, a voice diary, "
      "claims, notifications and a weekly spoken bulletin. Every screen exists in three languages; dictation, voice "
      "navigation and read-aloud use the Web Speech API {webspeech}. Fig. 2 shows the decision layer around the disease "
      "model, which is the subject of the rest of the paper.")
    pp.full_width(lambda: (pp.figure(IMG / "diag_decision_layer.png", 3.45, "Decision layer: the photo opinion (CottonNet) "
                  "and the spoken-description opinion are fused into a verdict that gates treatment advice; the assistant "
                  "and a KVK expert support every step.")))
    H2("Implementation and Deployment")
    B("The client is a React 19 single-page application with 35 lazy-loaded pages, built with Vite and installable as a "
      "progressive web application, so it opens full screen from the phone's home screen and keeps working on weak "
      "connections through a service worker. The server is FastAPI with SQLAlchemy over SQLite (PostgreSQL in "
      "production); CottonNet runs in PyTorch on the CPU of the same server. Live data come from Agmarknet (prices), "
      "Open-Meteo (forecasts) and Google News (market headlines); SMS one-time passwords use 2Factor or Twilio.")
    B("Farmers sign in with a mobile number and a PIN stored as PBKDF2-SHA256; each sign-in issues a random session token "
      "whose SHA-256 hash is stored, and every farmer route checks that the token belongs to the farmer whose data it "
      "touches. Uploaded photos are stamped with GPS position and time on the phone, which makes them usable as evidence "
      "for crop-insurance claims and complaints. The service needs HTTPS because browsers allow the microphone and "
      "location only in a secure context; it is served behind a TLS reverse proxy, and the planned Play Store release "
      "wraps the same application as a Trusted Web Activity. The back end has 94 automated tests.")

    H1("CottonNet")
    H2("Data and Protocol")
    B("We collected 2,204 cotton-leaf images in six classes from Mendeley Data {mendeley} and annotated the lesions manually with "
      "polygons and binary masks. Near-duplicates were removed with SIFT matching, "
      "perceptual hashing and embedding similarity (940 images), and copies of one leaf share a split group, so no group "
      "spans two splits. Powdery mildew came from another source with unverified labels and was dropped, leaving 1,470 "
      "images in five classes split 1,028/222/220. Model selection used validation macro-F1 only, and the test set was "
      "evaluated once.")
    H2("Architecture and Training")
    B("CottonNet (Fig. 3) has a two-convolution stem and four stages of residual blocks {resnet} with widths 48/96/192/384 "
      "and depths 2/3/4/2. Each block applies two 3×3 convolutions with batch normalisation and SiLU {silu}, a "
      "squeeze-and-excitation module {se} and a residual addition with a ResNet-D shortcut {tricks}; the last BN scale is "
      "initialised to zero and stochastic depth rises to 0.15 {stochdepth}. The network has 7.92 M parameters and needs "
      "3.13 GMACs at 320×320. The squeeze-and-excitation step rescales the channels of a feature map u:")
    pp.equation("<mi>SE</mi><mo>(</mo><mi mathvariant='bold'>u</mi><mo>)</mo><mo>=</mo><mi mathvariant='bold'>u</mi><mo>⊙</mo>"
                "<mi>σ</mi><mo>(</mo><msub><mi>W</mi><mn>2</mn></msub><mi>SiLU</mi><mo>(</mo><msub><mi>W</mi><mn>1</mn></msub>"
                "<mi>GAP</mi><mo>(</mo><mi mathvariant='bold'>u</mi><mo>)</mo><mo>)</mo><mo>)</mo>", 1)
    B("Training used AdamW {adamw} with a one-cycle schedule {onecycle}, label smoothing 0.1 {labelsmooth}, MixUp/CutMix "
      "with probability 0.25 {mixup,cutmix}, weight EMA and a class-balanced sampler. Because wilt classes were photographed "
      "on white paper, leaf-aware augmentation pastes GrabCut leaf masks {grabcut} onto random backgrounds (p = 0.6) and "
      "crops around the leaf (p = 0.5), for every class.")
    pp.full_width(lambda: pp.figure(IMG / "cn_architecture.png", FULL_W, "CottonNet: network with tensor shapes for a "
                  "320×320 input (top), the residual block (middle) and the squeeze-and-excitation module (bottom)."))
    H2("Reject Option")
    B("A photo is answered only if it passes a quality gate (brightness, structure, leaf-coloured area) and its "
      "temperature-scaled confidence {guo} reaches a threshold fitted on validation data:")
    pp.equation("<msub><mover><mi>p</mi><mo>^</mo></mover><mi>k</mi></msub><mo>=</mo><mfrac><mrow><mi>exp</mi><mo>(</mo>"
                "<msub><mi>z</mi><mi>k</mi></msub><mo>/</mo><mi>T</mi><mo>)</mo></mrow><mrow><msub><mo>∑</mo><mi>j</mi></msub>"
                "<mi>exp</mi><mo>(</mo><msub><mi>z</mi><mi>j</mi></msub><mo>/</mo><mi>T</mi><mo>)</mo></mrow></mfrac><mo>,</mo>"
                "<mspace width='0.5em'/><mi>T</mi><mo>=</mo><mn>0.375</mn><mo>,</mo><mspace width='0.5em'/><munder><mi>max</mi>"
                "<mi>k</mi></munder><msub><mover><mi>p</mi><mo>^</mo></mover><mi>k</mi></msub><mo>≥</mo><mn>0.434</mn>", 2)
    B("Predictions average four flipped views. Otherwise the farmer is asked to retake the photo with a reason.")

    H1("Agentic and Explainable Decision Layer")
    H2("Symptom Check")
    B("The farmer describes the problem by voice. A language model (Gemini {gemini}) or, as a fallback, keyword lists in "
      "three languages map the description to 27 symptoms; weights for 11 conditions, including grey mildew, root rot and "
      "insect damage that CottonNet cannot see, come from cited pages of the IPM package {niphm}. With Y and N the symptoms "
      "answered yes and no, the score of condition c is")
    pp.equation("<msub><mi>s</mi><mi>c</mi></msub><mo>=</mo><munder><mo>∑</mo><mrow><mi>f</mi><mo>∈</mo><mi>Y</mi></mrow>"
                "</munder><msub><mi>w</mi><mrow><mi>f</mi><mi>c</mi></mrow></msub><mo>−</mo><mn>0.5</mn><munder><mo>∑</mo>"
                "<mrow><mi>f</mi><mo>∈</mo><mi>N</mi><mo>,</mo><msub><mi>w</mi><mrow><mi>f</mi><mi>c</mi></mrow></msub>"
                "<mo>≥</mo><mn>2.5</mn></mrow></munder><msub><mi>w</mi><mrow><mi>f</mi><mi>c</mi></mrow></msub>", 3)
    B("A match is strong when s ≥ 6, its lead is at least 2.5 and a tell-tale symptom matched. Up to eight yes/no questions "
      "are chosen greedily to separate the leading candidates, weighting each by softmax(s). Results list the matching "
      "symptoms and page references, never an invented probability.")
    H2("Second Opinion and Gated Advice")
    B("The photo result and the leading symptom condition are combined by explicit rules into one of six verdicts "
      "(Table II), a neuro-symbolic late fusion {multimodal} of the neural photo opinion and the rule-based symptom opinion, in which neither silently overrides the other. Only an agreement with "
      "a photo confidence of at least 0.7 skips the expert. Treatment advice always shows IPM practices; products registered "
      "for the problem on cotton in the CIB&RC list {mup}, cross-checked against the banned list {banned}, are shown only "
      "when photo and description agree, an expert confirms, or a strong match identifies a pest the camera cannot see.")
    pp.table("Second-Opinion Verdicts",
             ["Verdict", "Rule", "Expert"],
             [["agree", "both name the same condition", "if photo < 0.7"], ["partial", "matches photo's 2nd choice", "yes"],
              ["disagree", "different known conditions", "yes"], ["photo_blind", "condition outside CottonNet", "yes"],
              ["photo_only", "no clear description match", "yes"], ["symptoms_only", "photo refused (retake)", "yes"]],
             [0.9, 1.55, 0.9], aligns="llc")
    H2("Kapas Sahayak")
    B("The assistant runs Gemini with function calling in the ReAct style {react}: it may call a BM25 {bm25} search over "
      "297 official passages and seven farm tools (profile, weather and spray times, pest risk, prices, schemes, yield, "
      "accounts) for up to five rounds, then answers in the farmer's language, citing each fact as [S#] or [F#]. It never "
      "names a pesticide or dose, and low-confidence answers point to the Kisan Call Centre {kcc}.")
    pp.screens([("ss_27.jpg", "(a) CottonNet result"), ("ss_28.jpg", "(b) Symptom question"),
                ("ss_29.jpg", "(c) Second opinion"), ("ss_30.jpg", "(d) Cure advice")],
               "The decision layer in the app: photo result, adaptive question, combined verdict and gated advice.")

    H1("Experiments and Results")
    H2("Internal Test Set")
    B("On the 220 test images CottonNet reaches 95.0 % accuracy (group-bootstrap CI 92.0–97.8 %), macro-F1 0.948 and MCC "
      "0.937 (Table III). The 11 errors are mostly healthy leaves called curl virus (Fig. 5); all have confidence below 85 %.")
    pp.table("CottonNet Test Results (n = 220)",
             ["Metric", "Value", "95 % CI"],
             [["Accuracy", "0.950", "0.920–0.978"], ["Balanced accuracy", "0.944", "0.912–0.976"], ["Macro-F1", "0.948", "0.918–0.977"],
              ["MCC", "0.937", "0.899–0.973"], ["ROC-AUC (macro)", "0.995", "—"], ["ECE (15 bins)", "0.113", "—"]],
             [1.3, 0.8, 1.2])
    H2("Shortcut Audit")
    B("A random forest on 13 global statistics with no image content reaches 86.4 % (Fig. 6). Replacing the background of "
      "the same test leaves with held-out patterns (Fig. 7) lowers accuracy from 93.3 % to 81.4 %, grayscale costs 23 points and "
      "masking the border 31 points. The Grad-CAM {gradcam} peak falls inside our annotated lesions far above chance for "
      "Fusarium wilt (0.85) but never for bacterial blight. On 17 outside photographs of modelled classes, only 8 are correct "
      "(47 %, Wilson CI 26–69 %) {wilson}, and all five grey-mildew photographs are called curl virus with confidence near 1.")
    pp.figure(PIMG / "p_confusion.png", 2.5, "Test confusion matrix of CottonNet (shade: share of the true class).")
    pp.figure(PIMG / "p_audit.png", COL_W, "Accuracy across the audit.")
    pp.figure(IMG / "bg_swap_examples.jpg", COL_W, "Same test leaves with original (top), in-family (middle) and held-out "
                                                  "(bottom) backgrounds.")
    H2("Efficiency")
    B("On an Intel Core i3-1305U laptop without a GPU, one forward pass takes 82.5 ms (median of 30) and a full service call "
      "with decoding, gate, four views and calibration takes 425 ms (median of 19 photos), so a district server or a KVK "
      "computer can serve the model without accelerators. On-phone inference remains future work.")
    H2("Second-Opinion Benchmark")
    B("Before expert-labelled field cases exist, we ran the 23 outside photographs through CottonNet and simulated a farmer "
      "with the true problem who describes it and answers the questions; a second run repeats this five times with 20 % of "
      "answers wrong. The description side is near-ideal by construction, so the benchmark measures how the combination "
      "handles photo errors. All 15 wrong photo answers were sent to the expert and all 8 agreements were correct; with "
      "noisy answers, 40 of 41 agreements were correct and no wrong answer reached the farmer (Fig. 8). The cost is expert "
      "load: at least 64 % of noisy cases needed an expert, and each such case becomes labelled field data.")
    pp.figure(PIMG / "p_second.png", COL_W, "Safety of the second opinion on the benchmark and with a noisy farmer.")
    H2("Assistant Retrieval")
    B("On 30 questions (ten each in Marathi, Hindi and English) the search component placed the reference passage in its "
      "top three for 22 (73 %): 9 in Marathi, 8 in Hindi and 5 in English. A comparison of full, retrieval-only and plain "
      "modes with agronomist scoring is prepared but not yet run.")

    H1("Discussion and Limitations")
    B("The internal 95 % is legitimate under its protocol but is not field accuracy: one image source, wilts on paper, no "
      "healthy field photographs and a small external set labelled from file names. The second-opinion benchmark uses "
      "idealised descriptions, and the symptom weights and treatment lists need review by an agricultural expert. The design "
      "response is to make uncertainty visible and to route it to a person, and to collect the expert's answers as the field "
      "test set for the next model.")

    H1("Conclusion")
    B("Our experience suggests that, for farm advisory, the evaluation protocol and the decision design matter more than the "
      "headline accuracy of the classifier. A leaked split made a transfer-learning model look as good as published work; a "
      "clean protocol and a shortcut audit showed the real limits of CottonNet. Combining the photo with the farmer's own "
      "words, gating treatments on agreement and deferring the rest to an expert kept every wrong photo answer away from "
      "the farmer in our benchmark. Future work will add expert-labelled field photographs, on-device inference and a field "
      "study with farmers in Vidarbha.")

    P("Heading 5", "Acknowledgment")
    B("The authors thank the Department of Computer Engineering, Vidyalankar Institute of Technology, for facilities and GPU "
      "access, and the contributors of the cotton-leaf images published on Mendeley Data.")
    P("Heading 5", "References")
    pp.references()


def word_finish():
    ps = f"""
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$d = $w.Documents.Open('{OUT_DOCX}')
$d.Fields.Update() | Out-Null
$d.Save()
$d.ExportAsFixedFormat('{OUT_PDF}', 17, $false, 0, 0, 1, 1, 0, $true, $true, 0, $true, $true, $false)
"pages: " + $d.ComputeStatistics(2)
$d.Close(0)
$w.Quit()
"""
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip()[:1500])


def main():
    charts()
    pp = Paper()
    pp.set_title_and_authors()
    write(pp)
    pp.doc.core_properties.title = TITLE
    pp.doc.save(OUT_DOCX)
    print("saved", OUT_DOCX, len(CITED), "references")
    word_finish()


if __name__ == "__main__":
    main()
