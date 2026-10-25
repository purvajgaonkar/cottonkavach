"""A tiny SVG drawing kit for the blackbook's diagrams.

Coordinates are in a viewBox 800 units wide, which prints at the 156 mm text
width, so a font size of 15-16 units is about 9 pt on paper.
"""
from html import escape

KINDS = {
    "navy":   ("#EAF0F8", "#2B4C7E", "#1B2F4E"),
    "green":  ("#E7F3EC", "#2A7F55", "#174A31"),
    "amber":  ("#FCF1DF", "#B7791F", "#5E3D0A"),
    "red":    ("#FBE9E8", "#B23A3A", "#5C1C1C"),
    "grey":   ("#F2F3F5", "#6B7280", "#2D3138"),
    "violet": ("#EFEDFB", "#5B4BB7", "#2E2566"),
    "teal":   ("#E4F4F5", "#1F7A80", "#0F3E41"),
    "white":  ("#FFFFFF", "#6B7280", "#1D1D1B"),
    "solid":  ("#2B4C7E", "#2B4C7E", "#FFFFFF"),
    "solidg": ("#2A7F55", "#2A7F55", "#FFFFFF"),
}
FONT = "Arial, Helvetica, sans-serif"
LINE = "#4A5160"


class Diagram:
    def __init__(self, width=800, height=500, title=None):
        self.w, self.h = width, height
        self.parts = []

    # ------------------------------------------------------------- primitives
    def text(self, x, y, s, size=15, anchor="middle", weight="normal", color="#1D1D1B", italic=False):
        style = ' font-style="italic"' if italic else ""
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
            f'fill="{color}"{style}>{escape(s)}</text>')

    def lines(self, cx, cy, text, size=15, color="#1D1D1B", anchor="middle", gap=1.25, bold_first=False, x=None):
        rows = text.split("\n")
        top = cy - (len(rows) - 1) * size * gap / 2 + size * 0.35
        for i, r in enumerate(rows):
            weight = "bold" if (bold_first and i == 0) else "normal"
            if r.startswith("**") and r.endswith("**"):
                r, weight = r[2:-2], "bold"
            sz = size if (i == 0 or not bold_first) else size - 1.5
            self.text(x if x is not None else cx, top + i * size * gap, r, sz, anchor, weight, color)

    def box(self, x, y, w, h, text="", kind="navy", size=15, bold_first=True, rx=7, dashed=False, align="middle", sw=1.4):
        fill, stroke, ink = KINDS[kind]
        dash = ' stroke-dasharray="6 4"' if dashed else ""
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash}/>')
        if text:
            if align == "start":
                self.lines(x + 12, y + h / 2, text, size, ink, "start", bold_first=bold_first, x=x + 12)
            else:
                self.lines(x + w / 2, y + h / 2, text, size, ink, bold_first=bold_first)
        return (x, y, w, h)

    def group(self, x, y, w, h, title, kind="grey", size=14, fill=None):
        _, stroke, ink = KINDS[kind]
        f = fill or "none"
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{f}" stroke="{stroke}" stroke-width="1.2" stroke-dasharray="7 4"/>')
        self.text(x + 12, y + 20, title, size, "start", "bold", ink)

    def band(self, x, y, w, h, title, kind="navy"):
        fill, stroke, ink = KINDS[kind]
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" fill-opacity="0.55" stroke="{stroke}" stroke-width="1.2"/>')
        self.parts.append(f'<rect x="{x}" y="{y}" width="34" height="{h}" rx="10" fill="{stroke}"/>')
        self.parts.append(f'<rect x="{x+20}" y="{y}" width="14" height="{h}" fill="{stroke}"/>')
        self.parts.append(f'<text x="{x+17}" y="{y+h/2}" font-size="13" font-weight="bold" fill="#fff" text-anchor="middle" '
                          f'transform="rotate(-90 {x+17} {y+h/2})" dy="4.5">{escape(title)}</text>')

    def diamond(self, cx, cy, w, h, text, kind="amber", size=14):
        fill, stroke, ink = KINDS[kind]
        pts = f"{cx},{cy-h/2} {cx+w/2},{cy} {cx},{cy+h/2} {cx-w/2},{cy}"
        self.parts.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>')
        self.lines(cx, cy, text, size, ink)

    def pill(self, x, y, w, h, text, kind="solid", size=15):
        return self.box(x, y, w, h, text, kind, size, bold_first=True, rx=h / 2)

    def ellipse(self, cx, cy, rx, ry, text, kind="navy", size=14):
        fill, stroke, ink = KINDS[kind]
        self.parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>')
        self.lines(cx, cy, text, size, ink)

    def cylinder(self, x, y, w, h, text, kind="grey", size=14):
        fill, stroke, ink = KINDS[kind]
        e = 9
        self.parts.append(
            f'<path d="M{x},{y+e} a{w/2},{e} 0 0,0 {w},0 a{w/2},{e} 0 0,0 {-w},0 v{h-2*e} a{w/2},{e} 0 0,0 {w},0 v{-(h-2*e)}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>')
        self.lines(x + w / 2, y + h / 2 + e / 2, text, size, ink)

    def actor(self, cx, y, name, size=14):
        s = LINE
        self.parts.append(
            f'<g stroke="{s}" stroke-width="1.8" fill="none"><circle cx="{cx}" cy="{y+10}" r="9"/>'
            f'<line x1="{cx}" y1="{y+19}" x2="{cx}" y2="{y+46}"/><line x1="{cx-16}" y1="{y+28}" x2="{cx+16}" y2="{y+28}"/>'
            f'<line x1="{cx}" y1="{y+46}" x2="{cx-13}" y2="{y+66}"/><line x1="{cx}" y1="{y+46}" x2="{cx+13}" y2="{y+66}"/></g>')
        self.lines(cx, y + 84, name, size, "#1D1D1B", bold_first=True)

    def arrow(self, pts, label=None, dashed=False, color=LINE, lpos=0.5, ldx=0, ldy=-6, size=13, head=True, both=False, sw=1.5, lanchor="middle"):
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        dash = ' stroke-dasharray="5 4"' if dashed else ""
        mk = ' marker-end="url(#ah)"' if head else ""
        if both:
            mk += ' marker-start="url(#ahs)"'
        self.parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{dash}{mk}/>')
        if label:
            # label at fraction lpos along the longest segment
            segs = list(zip(pts, pts[1:]))
            (x1, y1), (x2, y2) = max(segs, key=lambda s: abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]))
            lx, ly = x1 + (x2 - x1) * lpos + ldx, y1 + (y2 - y1) * lpos + ldy
            for i, row in enumerate(label.split("\n")):
                self.parts.append(
                    f'<text x="{lx:.1f}" y="{ly + i*size*1.15:.1f}" font-size="{size}" text-anchor="{lanchor}" fill="#2D3138" '
                    f'paint-order="stroke" stroke="#ffffff" stroke-width="4" stroke-linejoin="round">{escape(row)}</text>')

    def raw(self, s):
        self.parts.append(s)

    def svg(self):
        defs = (
            '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{LINE}"/></marker>'
            '<marker id="ahs" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            f'<path d="M10,0 L0,5 L10,10 z" fill="{LINE}"/></marker></defs>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" class="diagram" '
                f'font-family="{FONT}" role="img">{defs}{"".join(self.parts)}</svg>')


# geometry helpers --------------------------------------------------------------
def right(b):  return (b[0] + b[2], b[1] + b[3] / 2)
def left(b):   return (b[0], b[1] + b[3] / 2)
def top(b):    return (b[0] + b[2] / 2, b[1])
def bottom(b): return (b[0] + b[2] / 2, b[1] + b[3])
