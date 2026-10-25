# Research papers

| File | What it is |
|---|---|
| `CottonKavach_Technical_Paper.pdf` / `.docx` | Technical paper on the whole CottonKavach system, in the college format (IEEE conference template, A4, two columns). |
| `CottonNet_IEEE_Paper.pdf` / `.docx` | Paper on the CottonNet disease model, in the same IEEE conference template. |
| `cottonnet_latex/` | The CottonNet paper in LaTeX (`IEEEtran`, conference) for Overleaf: upload the folder and compile `cottonnet_paper.tex` with BibTeX. |
| `source/` | Scripts that build the two Word/PDF papers, the college template, figures and references. |

## Rebuilding the Word/PDF papers

Needs Python with `python-docx`, `matplotlib` and `lxml`, and Microsoft Word (it converts the equations and saves the PDF).

```
cd docs/research_paper/source
python make_paper.py             # CottonKavach_Technical_Paper.docx + .pdf
python make_cottonnet_paper.py   # CottonNet_IEEE_Paper.docx + .pdf
```

## Before submission

- Fill in the three `[email]` placeholders (author list in `source/make_paper.py` and `cottonnet_latex/cottonnet_paper.tex`).
- Add the citation and licence of the cotton-leaf dataset that CottonNet was trained on.
- Replace the template's copyright line (`XXX-X-XXXX-XXXX-X/XX/$XX.00 ©20XX IEEE`) with the one the conference gives you.
