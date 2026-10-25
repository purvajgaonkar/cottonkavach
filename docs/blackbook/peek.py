"""Rasterise PDF pages for a visual check: python peek.py <pdf> <out dir> <page numbers (1-based)...> [--sheet]"""
import sys
from pathlib import Path

import pypdfium2 as pdfium
from PIL import Image

pdf, out = sys.argv[1], Path(sys.argv[2])
args = [a for a in sys.argv[3:] if not a.startswith("--")]
out.mkdir(parents=True, exist_ok=True)
doc = pdfium.PdfDocument(pdf)
pages = []
for a in args:
    lo, _, hi = a.partition("-")
    pages += list(range(int(lo), int(hi or lo) + 1))
if "--sheet" in sys.argv:
    # contact sheet, 4 pages per row at low resolution
    ims = [doc[p - 1].render(scale=0.45).to_pil() for p in pages]
    w, h = ims[0].size
    cols = 4
    sheet = Image.new("RGB", (cols * (w + 8), ((len(ims) + cols - 1) // cols) * (h + 8)), "#888")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * (w + 8), (i // cols) * (h + 8)))
    sheet.save(out / f"sheet_{pages[0]}-{pages[-1]}.png")
else:
    for p in pages:
        doc[p - 1].render(scale=1.3).to_pil().save(out / f"p{p:03d}.png")
print(len(doc), "pages")
