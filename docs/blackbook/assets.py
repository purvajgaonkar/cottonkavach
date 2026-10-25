"""Prepare the blackbook's images: screenshots, notebook figures and charts.

Run from docs/blackbook/:  python assets.py <cottonnet_paper_source dir> <old blackbook image dir>
Output goes to build/img/.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "build" / "img"
OUT.mkdir(parents=True, exist_ok=True)

# Categorical slots 1-3 of the validated reference palette (light mode).
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, MUTED, GRID = "#1d1d1b", "#52514e", "#d9d8d3"

plt.rcParams.update({
    "font.family": "Arial", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "svg.fonttype": "none", "figure.dpi": 150,
})


def save(fig, name):
    fig.savefig(OUT / f"{name}.svg", bbox_inches="tight", pad_inches=0.05)
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", pad_inches=0.05, dpi=300)
    plt.close(fig)


def previous_work_charts():
    """Transfer-learning experiments (Feb-Jun 2026) and the project timeline."""
    import matplotlib.dates as mdates
    from datetime import date

    # test accuracy per experiment, coloured by whether the evaluation was leak-controlled
    fig, ax = plt.subplots(figsize=(6.4, 2.9))
    rows = [("DenseNet121, binary (Exp 3)", 99.48, False), ("InceptionV3, binary (Exp 1)", 95.15, False),
            ("InceptionV3, 4-class, full Mendeley (Exp 5)", 95.71, False),
            ("Inception, 7-class, validation only (Exp 4)", 98.37, False),
            ("EfficientNetB0, 4-class, originals only (Exp 2)", 66.67, True),
            ("CottonNet, 5-class, grouped leak-free split", 95.0, True)]
    for i, (name, v, clean) in enumerate(rows):
        ax.barh(i, v, color=AQUA if clean else ORANGE, height=0.62, edgecolor="white")
        ax.text(v + 0.8, i, f"{v:.2f} %", va="center", fontsize=8.5)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows]); ax.invert_yaxis(); ax.grid(axis="y", visible=False)
    ax.set_xlim(0, 110); ax.set_xlabel("reported accuracy (%)")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=ORANGE, label="binary task, augmented copies in splits, or no test set"),
                       Patch(color=AQUA, label="multi-class, leakage controlled")], loc="lower right", fontsize=7.8)
    save(fig, "chart_prev_compare")

    # confusion matrices of the three experiments with a recorded matrix
    mats = [("Exp 1: InceptionV3 binary (392 test)", ["Healthy", "Unhealthy"], [[91, 15], [4, 282]]),
            ("Exp 3: DenseNet121 binary (767 test)", ["Healthy", "Unhealthy"], [[405, 0], [4, 358]]),
            ("Exp 2: EfficientNetB0 4-class (147 test)", ["Healthy", "Fus. wilt", "Bact. blight", "Curl virus"],
             [[88, 13, 17, 0], [4, 2, 1, 0], [4, 7, 7, 0], [0, 1, 2, 1]])]
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.6), gridspec_kw={"width_ratios": [1, 1, 1.45]})
    for ax, (title, labels, m) in zip(axes, mats):
        import numpy as np
        a = np.array(m, dtype=float)
        norm = a / a.sum(axis=1, keepdims=True)
        ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
        for r in range(len(m)):
            for c in range(len(m)):
                ax.text(c, r, str(m[r][c]), ha="center", va="center", fontsize=8.5,
                        color="white" if norm[r, c] > 0.55 else INK)
        ax.set_xticks(range(len(labels)), labels, rotation=30 if len(labels) > 2 else 0, ha="right" if len(labels) > 2 else "center", fontsize=7.5)
        ax.set_yticks(range(len(labels)), labels, fontsize=7.5)
        ax.set_title(title, fontsize=8, loc="left")
        ax.grid(False)
        ax.set_xlabel("predicted", fontsize=7.5)
    axes[0].set_ylabel("true", fontsize=7.5)
    fig.tight_layout()
    save(fig, "chart_prev_confusion")

    # Inception 7-class training log
    ep = list(range(1, 11))
    vacc = [85.92, 91.06, 93.15, 96.85, 97.66, 97.99, 98.26, 98.21, 98.23, 98.37]
    tl = [1.3588, 0.8680, 0.7999, 0.6959, 0.6089, 0.5713, 0.5509, 0.5376, 0.5281, 0.5207]
    vl = [0.8137, 0.6813, 0.6423, 0.5590, 0.5316, 0.5154, 0.5095, 0.5063, 0.5042, 0.5002]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.4, 2.2))
    a1.plot(ep, vacc, color=BLUE, lw=2, marker="o", ms=4)
    a1.axvline(3.5, color=MUTED, lw=1, ls="--"); a1.text(3.65, 88, "backbone\nunfrozen", fontsize=7.5, color=MUTED)
    a1.set_title("Validation accuracy (%)", fontsize=9, loc="left"); a1.set_xlabel("epoch")
    a2.plot(ep, tl, color=BLUE, lw=2, label="training loss"); a2.plot(ep, vl, color=ORANGE, lw=2, label="validation loss")
    a2.set_title("Loss", fontsize=9, loc="left"); a2.set_xlabel("epoch"); a2.legend(fontsize=7.5)
    fig.tight_layout()
    save(fig, "chart_prev_inception7")

    # Gantt chart, February to November 2026
    groups = {"Research": BLUE, "Data and models": ORANGE, "Application": AQUA, "Validation and reporting": "#6250d6"}
    tasks = [
        ("Problem study, farmer needs, guide approval", "Research", date(2026, 2, 2), date(2026, 2, 28)),
        ("Literature survey (8 core papers)", "Research", date(2026, 2, 16), date(2026, 4, 10)),
        ("Dataset search, EDA, cleaning", "Data and models", date(2026, 3, 16), date(2026, 5, 8)),
        ("Transfer-learning experiments (5 models)", "Data and models", date(2026, 4, 13), date(2026, 6, 26)),
        ("Requirements, use cases, UI design", "Application", date(2026, 5, 18), date(2026, 6, 30)),
        ("Back end: farm, weather, pests, market", "Application", date(2026, 6, 22), date(2026, 8, 28)),
        ("Front end, 3 languages, voice", "Application", date(2026, 7, 13), date(2026, 9, 25)),
        ("ResNet pair in app; first prototype", "Application", date(2026, 8, 17), date(2026, 9, 11)),
        ("Leak-free dataset, CottonNet design", "Data and models", date(2026, 8, 24), date(2026, 9, 25)),
        ("CottonNet training, shortcut audit", "Data and models", date(2026, 9, 14), date(2026, 10, 3)),
        ("Assistant, yield, notifications, map", "Application", date(2026, 10, 5), date(2026, 10, 24)),
        ("CottonNet in app; second opinion; cures", "Data and models", date(2026, 10, 12), date(2026, 10, 24)),
        ("Testing (94 tests) and evaluation", "Validation and reporting", date(2026, 9, 28), date(2026, 10, 24)),
        ("Blackbook, IEEE paper, final review", "Validation and reporting", date(2026, 10, 6), date(2026, 11, 13)),
    ]
    fig, ax = plt.subplots(figsize=(7.0, 4.3))
    for i, (name, g, s, e) in enumerate(tasks):
        ax.barh(i, (e - s).days, left=mdates.date2num(s), height=0.58, color=groups[g], edgecolor="white")
    ax.set_yticks(range(len(tasks)), [t[0] for t in tasks], fontsize=8)
    ax.invert_yaxis()
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.set_xlim(mdates.date2num(date(2026, 2, 1)), mdates.date2num(date(2026, 11, 20)))
    ax.grid(axis="y", visible=False)
    for d, label, ha, y in ((date(2026, 9, 11), "repository created, 11 Sep ", "right", -1.3),
                            (date(2026, 10, 3), "final CottonNet run, 3 Oct ", "right", -0.75),
                            (date(2026, 10, 24), " in app,\n 24 Oct", "left", -1.3)):
        x = mdates.date2num(d)
        ax.axvline(x, color=MUTED, lw=0.8, ls=":")
        ax.text(x, y, label, fontsize=6.8, ha=ha, va="bottom", color=MUTED)
    ax.set_ylim(len(tasks) - 0.4, -1.6)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=c, label=g) for g, c in groups.items()], ncol=4, fontsize=7.5,
              loc="upper center", bbox_to_anchor=(0.42, -0.07))
    ax.set_xlabel("")
    save(fig, "chart_gantt")


def jpeg(src, name, width, quality=86):
    im = Image.open(src).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(OUT / f"{name}.jpg", quality=quality, optimize=True)


def png(src, name, width):
    im = Image.open(src)
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(OUT / f"{name}.png", optimize=True)


def hbar(ax, labels, values, fmt="{:.1f}", color=BLUE, xmax=None):
    y = range(len(labels))
    ax.barh(y, values, color=color, height=0.62, edgecolor="white", linewidth=1)
    ax.set_yticks(list(y), labels)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    for i, v in enumerate(values):
        ax.text(v + (xmax or max(values)) * 0.01, i, fmt.format(v), va="center", fontsize=8.5, color=INK)
    if xmax:
        ax.set_xlim(0, xmax)


def paired(ax, labels, a, b, name_a, name_b, fmt, xmax):
    y = range(len(labels))
    ax.barh([i - 0.18 for i in y], a, height=0.34, color=BLUE, label=name_a, edgecolor="white")
    ax.barh([i + 0.18 for i in y], b, height=0.34, color=ORANGE, label=name_b, edgecolor="white")
    for i in y:
        ax.text(a[i] + xmax * 0.01, i - 0.18, fmt(i, a[i], "a"), va="center", fontsize=8)
        ax.text(b[i] + xmax * 0.01, i + 0.18, fmt(i, b[i], "b"), va="center", fontsize=8, color=MUTED)
    ax.set_yticks(list(y), labels)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, xmax)


def charts():
    classes = ["Bacterial blight", "Curl virus", "Fusarium wilt", "Healthy leaf", "Verticillium wilt"]

    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    train, val, test = [171, 284, 214, 169, 190], [37, 61, 46, 37, 41], [37, 61, 46, 36, 40]
    left = [0] * 5
    for vals, name, col in ((train, "Train", BLUE), (val, "Validation", ORANGE), (test, "Test", AQUA)):
        ax.barh(classes, vals, left=left, color=col, label=name, height=0.6, edgecolor="white", linewidth=1.2)
        left = [a + b for a, b in zip(left, vals)]
    for i, t in enumerate(left):
        ax.text(t + 4, i, str(t), va="center", fontsize=8.5)
    ax.invert_yaxis(); ax.grid(axis="y", visible=False)
    ax.set_xlabel("images"); ax.set_xlim(0, 450)
    ax.legend(ncol=3, loc="lower right", bbox_to_anchor=(1, 1.0), fontsize=8.5)
    save(fig, "chart_split")

    fig, ax = plt.subplots(figsize=(6.2, 2.2))
    hbar(ax, classes + ["Powdery mildew (removed)"], [0.168, 0.095, 0.461, 0.045, 0.418, 0.113], "{:.2f}", xmax=0.55)
    ax.set_xlabel("median share of near-white pixels per image")
    save(fig, "chart_white")

    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    labels = ["Statistics-only random forest (no image content)", "CottonNet, internal test set (220)",
              "Test leaves with a mask, original background (210)", "Same leaves, in-family background",
              "Same leaves, held-out background", "Out-of-source photographs (17)"]
    hbar(ax, labels, [86.4, 95.0, 93.3, 88.6, 81.4, 47.1], "{:.1f} %", xmax=105)
    ax.set_xlabel("accuracy (%)")
    save(fig, "chart_audit")

    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    hbar(ax, ["Original (no TTA)", "Centre zoom 50 %", "Darker (×0.6)", "Low resolution (×0.25)", "JPEG quality 15",
              "Blur (σ = 3)", "Grayscale", "Border masked"], [93.6, 95.0, 91.8, 90.5, 90.5, 86.4, 70.9, 62.3], "{:.1f} %", xmax=105)
    ax.set_xlabel("test accuracy (%)")
    save(fig, "chart_probes")

    fig, ax = plt.subplots(figsize=(6.2, 2.2))
    paired(ax, ["Fusarium wilt", "Verticillium wilt", "Curl virus", "Bacterial blight"], [0.848, 0.125, 0.433, 0.0],
           [0.161, 0.029, 0.152, 0.006], "Grad-CAM peak inside a lesion (hit rate)", "chance (mean lesion-area share)",
           lambda i, v, s: f"{v:.3f}", 1.0)
    ax.legend(loc="lower right", fontsize=8)
    save(fig, "chart_pointing")

    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    prec, rec, f1 = [1.0, 0.894, 1.0, 0.879, 1.0], [0.946, 0.967, 1.0, 0.806, 1.0], [0.972, 0.929, 1.0, 0.841, 1.0]
    x = range(5)
    for off, vals, name, col in ((-0.26, prec, "Precision", BLUE), (0, rec, "Recall", ORANGE), (0.26, f1, "F1", AQUA)):
        ax.bar([i + off for i in x], vals, width=0.25, color=col, label=name, edgecolor="white")
    ax.set_xticks(list(x), classes); ax.set_ylim(0.6, 1.04); ax.grid(axis="x", visible=False)
    ax.legend(ncol=3, loc="lower right", bbox_to_anchor=(1, 1.0), fontsize=8.5)
    save(fig, "chart_perclass")

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.4, 2.1))
    parts = ["Stem", "Stage 1", "Stage 2", "Stage 3", "Stage 4", "Head"]
    hbar(a1, parts, [0.0148, 0.0874, 0.4694, 2.5479, 4.7970, 0.0019], "{:.2f} M", xmax=6.2)
    a1.set_title("Parameters (millions)", fontsize=9, loc="left")
    hbar(a2, parts, [376.0, 545.6, 737.3, 1002.7, 471.9, 0.002], "{:.0f} M", color=AQUA, xmax=1300)
    a2.set_title("Multiply–accumulates at 320 × 320", fontsize=9, loc="left")
    a2.set_yticklabels([])
    fig.tight_layout()
    save(fig, "chart_stages")

    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    measures = ["Photo alone correct", "Description alone correct", "Correct when photo and\ndescription agree",
                "Wrong photo answers caught", "Wrong answers reaching the\nfarmer without an expert"]
    clean = [8 / 23, 23 / 23, 8 / 8, 15 / 15, 0 / 23]
    noisy = [40 / 115, 102 / 115, 40 / 41, 75 / 75, 0 / 115]
    paired(ax, measures, [v * 100 for v in clean], [v * 100 for v in noisy], "Benchmark (23 cases)",
           "Farmer answers 20 % wrongly, 5 runs (115 cases)", lambda i, v, s: f"{v:.0f} %", 112)
    ax.set_xlabel("share of cases (%)")
    ax.legend(loc="lower right", bbox_to_anchor=(1, 1.0), ncol=2, fontsize=8)
    save(fig, "chart_second_opinion")

    fig, ax = plt.subplots(figsize=(6.2, 2.0))
    v1, v2 = [8, 5, 4, 3, 3], [41, 36, 20, 16, 2]
    paired(ax, ["agree", "photo_blind", "partial", "disagree", "photo_only"], [a / 23 * 100 for a in v1],
           [a / 115 * 100 for a in v2], "Benchmark (23)", "Noisy farmer (115)",
           lambda i, v, s: str(v1[i] if s == "a" else v2[i]), 45)
    ax.set_xlabel("share of cases (%); bar labels give counts")
    ax.legend(loc="lower right", fontsize=8)
    save(fig, "chart_verdicts")

    fig, ax = plt.subplots(figsize=(6.2, 1.5))
    hbar(ax, ["Marathi (10 questions)", "Hindi (10)", "English (10)", "All 30"], [90, 80, 50, 73.3], "{:.0f} %", xmax=105)
    ax.set_xlabel("questions whose reference passage is in the top 3 retrieved (%)")
    save(fig, "chart_sahayak")


def images(cn_src, old):
    figs = Path(cn_src) / "figs"
    png(figs / "cottonnet_architecture.png", "cn_architecture", 2222)
    for n in ("test_confusion_matrix", "test_roc_pr", "test_calibration", "training_curves", "risk_coverage"):
        png(figs / f"{n}.png", n, 1800)
    for n in ("bg_swap_examples", "gradcam_gallery", "leaf_masks_check", "test_errors_gallery"):
        jpeg(figs / f"{n}.png", n, 1700)
    old = Path(old)
    png(old / "p01_0_Image11.png", "vit_logo", 400)
    jpeg(old / "p70_0_Image446.jpg", "synthetic_probes", 1500)
    jpeg(old / "p72_0_Image451.jpg", "oos_gradcam", 1500)
    jpeg(old / "p71_0_Image449.jpg", "oos_predictions", 1500)
    for f in sorted((ROOT / "screenshots" / "phone-framed").glob("*.png")):
        im = Image.open(f).convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        bg = bg.convert("RGB").resize((450, round(im.height * 450 / im.width)), Image.LANCZOS)
        bg.save(OUT / f"ss_{f.stem[:2]}.jpg", quality=88, optimize=True)
    png(ROOT / "screenshots" / "CottonKavach-logo.png", "ck_logo", 900)


if __name__ == "__main__":
    charts()
    previous_work_charts()
    images(sys.argv[1], sys.argv[2])
    print(len(list(OUT.iterdir())), "files")
