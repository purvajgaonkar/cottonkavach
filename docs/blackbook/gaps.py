"""List pages whose content stops well before the bottom margin: python gaps.py <pdf> [min blank share]"""
import sys

import numpy as np
import pypdfium2 as pdfium

pdf = pdfium.PdfDocument(sys.argv[1])
limit = float(sys.argv[2]) if len(sys.argv) > 2 else 0.30
for i in range(len(pdf)):
    im = np.asarray(pdf[i].render(scale=0.4).to_pil().convert("L"))
    h = im.shape[0]
    body = im[int(h * 0.09):int(h * 0.90)]          # between header and footer
    rows = np.where((body < 200).sum(axis=1) > 2)[0]
    last = rows.max() / body.shape[0] if len(rows) else 0
    blank = 1 - last
    if blank >= limit:
        text = pdf[i].get_textpage().get_text_range()[:90].replace("\n", " ").replace("\r", "")
        print(f"page {i + 1:3d}  blank {blank:4.0%}  {text}")
