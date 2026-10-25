"""Build the CottonNet paper in the IEEE conference template (same template as the technical paper).

    cd docs/research_paper/source
    python make_cottonnet_paper.py      # -> ../CottonNet_IEEE_Paper.docx and .pdf

Content follows the LaTeX version in ../cottonnet_latex/ (for Overleaf); the numbers come from the
final CottonNet run (results_v2). Reuses the document helpers of make_paper.py.
"""
import make_paper as mp

mp.TITLE = ("CottonNet: A Compact Residual-SE Network Trained from Scratch for Cotton Leaf Disease Classification, "
            "with a Leak-Free Evaluation and a Background-Reliance Audit")
mp.OUT_DOCX = mp.HERE.parent / "CottonNet_IEEE_Paper.docx"
mp.OUT_PDF = mp.HERE.parent / "CottonNet_IEEE_Paper.pdf"
IMG, COL_W, FULL_W = mp.IMG, mp.COL_W, mp.FULL_W


def write(pp):
    P = pp.par
    a = P("Abstract")
    r = a.add_run("Abstract—"); r.bold = True; r.italic = True
    mp.runs(a, mp.cite(
        "Image classifiers for plant disease often report very high accuracy on random splits, yet fail on new photographs "
        "because they exploit photo style rather than symptoms. We study this problem on a five-class cotton-leaf dataset "
        "(bacterial blight, curl virus, Fusarium wilt, Verticillium wilt and healthy leaf; 1,470 images) using CottonNet, a "
        "7.92 M-parameter residual network with squeeze-and-excitation blocks trained from scratch. We build group-aware, "
        "duplicate-free train, validation and test splits, select the model on validation macro-F1 only, and evaluate the "
        "test set once. CottonNet reaches 95.0 % test accuracy (95 % CI 92.0–97.8 %), macro-F1 0.948 and MCC 0.937. A "
        "statistics-only random forest that sees no image content already reaches 86.4 %, which shows that photo style "
        "carries much of the class signal. To reduce this shortcut we introduce leaf-aware augmentation: GrabCut leaf "
        "masks, random background replacement and leaf-centred crops. On the same test leaves placed on background "
        "families never used in training, accuracy falls from 93.3 % to 81.4 % (95 % CI 75.6–86.1 %), so background "
        "reliance is reduced but not removed. A reject option based on a quality gate and a calibrated confidence "
        "threshold refuses 8 of 10 synthetic non-leaf inputs, but none of the 220 test photos. On 22 photographs taken "
        "outside the dataset, healthy, wilt and whole-plant images are mostly read as curl virus (8 of 17 labelled photos "
        "correct, 95 % CI 26–69 %). We therefore present the results as a within-dataset benchmark and document the "
        "domain gap as the main limitation."))
    k = P("Keywords")
    r = k.add_run("Keywords—"); r.bold = True; r.italic = True
    mp.runs(k, "cotton leaf disease, convolutional neural network, shortcut learning, background augmentation, "
               "selective classification, Grad-CAM")

    H1 = lambda t: P("Heading 1", t)
    H2 = lambda t: P("Heading 2", t)
    B = lambda t: P("Body Text", t)

    H1("Introduction")
    B("Cotton is exposed to several foliar and vascular diseases, and early recognition from a leaf photograph could "
      "support timely treatment. Deep networks are the standard tool for this task, and benchmark accuracies above 95 % "
      "are common {mohanty}. Such figures need careful reading. Barbedo {barbedo16,barbedo} showed that plant-disease "
      "models degrade when image conditions differ from those of the training set, and shortcut learning in general is "
      "well documented {geirhos,xiao}. When each class is photographed in a different setting, a network can predict the "
      "class from the setting alone.")
    B("This work has three goals: to design and train a compact network from scratch, without ImageNet pre-training, so "
      "that every component can be explained and ablated; to evaluate it without leakage and measure explicitly how much "
      "of its accuracy depends on the background; and to report what happens when the model meets photographs from "
      "outside the dataset. Our contributions are as follows.")
    pp.bullets([
        "CottonNet, a residual network with squeeze-and-excitation (SE) and stochastic depth (7.92 M parameters), trained "
        "from scratch on 1,028 images.",
        "An evaluation protocol with grouped splits, a duplicate check, a statistics-only baseline, robustness probes, a "
        "Grad-CAM pointing game and a *held-out* background-swap test.",
        "Leaf-aware augmentation and an analysis of how far it reduces background reliance.",
        "A reject option (“give a disease, or ask for a new photo”), tested on the internal test set, on "
        "synthetic non-leaf inputs and on external photographs.",
    ])

    H1("Related Work")
    B("**Plant-disease recognition.** Large public leaf collections made deep learning practical for plant pathology "
      "{mohanty}. Reviews note that laboratory-style images give optimistic estimates and that variety in backgrounds, "
      "illumination and symptoms is needed for field use {barbedo16,barbedo}.")
    B("**Shortcut learning and backgrounds.** Geirhos et al. describe how networks adopt decision rules that work on the "
      "benchmark but not beyond it {geirhos}. Xiao et al. show that models can classify objects from background pixels "
      "alone and that background changes reduce accuracy {xiao}. We apply the same idea to leaves: we replace the "
      "background of the same test leaf and measure the change.")
    B("**Architectures and training.** CottonNet combines residual learning {resnet}, SE channel attention {se}, "
      "stochastic depth {stochdepth} and the downsampling shortcut of ResNet-D {tricks}. EfficientNet-B0 {efficientnet} "
      "serves as a pre-trained reference. Training uses AdamW {adamw}, a one-cycle schedule {onecycle}, label smoothing "
      "{labelsmooth} and MixUp/CutMix {mixup,cutmix}.")
    B("**Calibration and rejection.** Modern networks are often miscalibrated {guo}. Thresholding the maximum softmax "
      "probability is a simple baseline for detecting errors and unfamiliar inputs {hendrycks}, and selective "
      "classification studies the trade-off between coverage and risk {geifman}.")

    H1("Dataset and Evaluation Protocol")
    H2("Data")
    B("The dataset has five classes, bacterial blight, curl virus, Fusarium wilt, Verticillium wilt and healthy leaf, "
      "with 1,470 images in total (Table I). They come from a six-class collection of 2,204 images "
      "taken from Mendeley Data {mendeley}, whose lesions we annotated manually with polygons and binary masks. We audited it "
      "first: near-duplicates were removed with SIFT matching, perceptual hashing and embedding "
      "similarity, and powdery mildew, which came from another source with unverified labels, was dropped. All remaining "
      "images are square (700 or 800 px side); the largest class is 1.68 times the smallest, and a SHA-256 check found "
      "no duplicate files.")
    pp.table("Images per Class and Split",
             ["Class", "Train", "Val", "Test", "Total"],
             [["Bacterial blight", "171", "37", "37", "245"], ["Curl virus", "284", "61", "61", "406"],
              ["Fusarium wilt", "214", "46", "46", "306"], ["Healthy leaf", "169", "37", "36", "242"],
              ["Verticillium wilt", "190", "41", "40", "271"], ["**Total**", "**1,028**", "**222**", "**220**", "**1,470**"]],
             [1.25, 0.5, 0.45, 0.45, 0.55])
    H2("Leak-Free Splits and Selection")
    B("Images that belong to the same group (the same photo or near-duplicate crops of it) are always placed in the same "
      "split, so no group spans more than one split. Checkpoint selection, early stopping and the reject threshold use "
      "validation data only, and the test set is evaluated once.")
    H2("Metrics")
    B("We report accuracy, balanced accuracy, macro and weighted precision, recall and F1, specificity, Cohen's κ, "
      "the Matthews correlation coefficient (MCC) {matthews}, top-2 accuracy, one-vs-rest ROC-AUC, mean average "
      "precision, log-loss, Brier score and expected calibration error (ECE, 15 bins) {guo}. Confidence intervals come "
      "from a grouped bootstrap with 1,000 resamples; proportions on small external sets use Wilson intervals {wilson}. "
      "Paired comparisons use the exact McNemar test {mcnemar}.")

    H1("Method")
    H2("CottonNet")
    B("Fig. 1 shows the architecture. The stem has two 3×3 convolutions (32 and 48 channels, the first with stride 2). "
      "Four stages follow, with widths 48/96/192/384 and depths 2/3/4/2. The first block of each stage uses stride 2, so "
      "a 320×320 input reaches a 10×10 map before global average pooling, dropout (0.3) and a linear classifier.")
    B("Each block applies two 3×3 convolutions with batch normalisation and SiLU {silu}, then an SE module with "
      "reduction 8 and a residual addition. The SE module rescales the channels of the block output u:")
    pp.equation("<mi>SE</mi><mo>(</mo><mi mathvariant='bold'>u</mi><mo>)</mo><mo>=</mo><mi mathvariant='bold'>u</mi><mo>⊙</mo>"
                "<mi>σ</mi><mo>(</mo><msub><mi>W</mi><mn>2</mn></msub><mi>SiLU</mi><mo>(</mo><msub><mi>W</mi><mn>1</mn></msub>"
                "<mi>GAP</mi><mo>(</mo><mi mathvariant='bold'>u</mi><mo>)</mo><mo>)</mo><mo>)</mo>", 1)
    B("The last batch-norm scale in every block is initialised to zero, so each block starts as an identity. When the "
      "shape changes, the shortcut is an average pool followed by a 1×1 convolution {tricks}. Stochastic depth "
      "{stochdepth} rises linearly from 0 to 0.15 over the blocks. The model has 7.92 M parameters and needs 3.13 GMACs "
      "at 320×320.")
    pp.full_width(lambda: pp.figure(IMG / "cn_architecture.png", 6.2, "CottonNet architecture. Top: overall network "
                  "with tensor shapes for a 320×320 input. Middle: the residual block used in every stage (stride s is 2 "
                  "in the first block of a stage and 1 otherwise). Bottom: the squeeze-and-excitation module."))
    H2("Training Recipe")
    B("We use AdamW (learning rate 2×10⁻³, weight decay 0.05), a one-cycle schedule with 15 % warm-up, bf16 mixed "
      "precision, gradient clipping at 2.0, weight EMA (0.995), label smoothing 0.1, MixUp/CutMix with probability 0.25, "
      "a class-balanced sampler, batch size 32, input size 320 and seed 42, for at most 150 epochs with patience 40. "
      "Standard augmentation includes random resized crops, flips, rotation, colour jitter, random grayscale, random "
      "erasing, and random down-scaling with JPEG re-compression. Inference averages four flipped views. Training used "
      "one RTX 4090 GPU and PyTorch {pytorch}.")
    H2("Leaf-Aware Augmentation")
    B("White-paper backgrounds co-occur with Fusarium and Verticillium wilt in the data, while field backgrounds co-occur "
      "with the other classes. To break this link we segment each leaf with GrabCut {grabcut} and accept a mask when the "
      "leaf covers 12–92 % of the frame (Fig. 2). Accepted masks cover 78–100 % of the images per class (both wilts 100 "
      "%, bacterial blight 78–84 %), so the augmentation is not applied equally to every image. During training, with "
      "probability 0.6 the background is replaced by a blurred natural crop from training images, paper, a solid colour, "
      "a gradient or smooth noise, and with probability 0.5 the image is cropped around the leaf. Both operations are "
      "applied to all classes.")
    pp.figure(IMG / "cn_leaf_masks_check.jpg", COL_W, "Leaf masks from GrabCut on dataset photographs (quality check).")
    H2("Reject Option")
    B("A photo is answered only if it passes two checks fitted without test data. First, a rule-based quality gate "
      "rejects images that are too dark or too bright, flat, noise-like or without leaf-coloured pixels. Second, the "
      "temperature-scaled maximum probability {guo} must reach a threshold chosen on validation data to give 95 % "
      "accuracy on answered photos:")
    pp.equation("<msub><mover><mi>p</mi><mo>^</mo></mover><mi>k</mi></msub><mo>=</mo><mfrac><mrow><mi>exp</mi><mo>(</mo>"
                "<msub><mi>z</mi><mi>k</mi></msub><mo>/</mo><mi>T</mi><mo>)</mo></mrow><mrow><msub><mo>∑</mo><mi>j</mi></msub>"
                "<mi>exp</mi><mo>(</mo><msub><mi>z</mi><mi>j</mi></msub><mo>/</mo><mi>T</mi><mo>)</mo></mrow></mfrac><mo>,</mo>"
                "<mspace width='0.5em'/><mi>T</mi><mo>=</mo><mn>0.375</mn><mo>,</mo><mspace width='0.5em'/><munder><mi>max</mi>"
                "<mi>k</mi></munder><msub><mover><mi>p</mi><mo>^</mo></mover><mi>k</mi></msub><mo>≥</mo><mn>0.434</mn>", 2)
    B("An optional Mahalanobis feature-distance check exists but is switched off, because on real photographs it "
      "rejected good close-ups and accepted whole-plant shots.")

    H1("Results")
    H2("Ablation and Reference Model")
    B("Table II lists the development steps. Training longer with weaker mixing raised test accuracy from 86.8 % to "
      "95.5 % in a first ablation. With leaf-aware augmentation added, the same recipe gave 97.7 % in one run and 95.0 % "
      "in the final retraining with all settings fixed. This 2.7-point gap between two runs of one recipe shows that "
      "differences of a few points between single runs are not reliable, and that a single test accuracy should be read "
      "with its interval (Table III). A pre-trained EfficientNet-B0 (4.01 M parameters, 0.78 GMACs) reached 99.1 % "
      "internal accuracy; the difference to CottonNet was not significant (McNemar p = 0.25).")
    pp.table("Development Steps (Test Accuracy)",
             ["Configuration", "Test acc. (%)"],
             [["50 epochs, MixUp/CutMix 0.5", "86.8"], ["150 epochs, MixUp/CutMix 0.25", "95.5"],
              ["+ leaf-aware augmentation (run 1)", "97.7"], ["+ leaf-aware augmentation (final run)", "95.0"]],
             [2.3, 0.9])
    H2("Test Performance")
    B("Table III gives the final test metrics (116 epochs run; best validation macro-F1 0.974). Of 220 test images, 11 "
      "are misclassified (Fig. 3). Fusarium and Verticillium wilt are perfect, which is expected to be partly a "
      "photo-style effect (Section V-C). The dominant error is a healthy leaf predicted as curl virus (7 of 36 healthy "
      "images), and healthy leaf has the lowest recall, 0.806 (Table IV). All 11 errors have confidence below 85 %.")
    pp.table("Test Metrics of CottonNet (n = 220)",
             ["Metric", "Value", "95 % CI"],
             [["Accuracy", "0.950", "0.920–0.978"], ["Balanced accuracy", "0.944", "0.912–0.976"],
              ["Macro-F1", "0.948", "0.918–0.977"], ["MCC", "0.937", "0.899–0.973"],
              ["Cohen's κ", "0.937", "0.898–0.972"], ["Top-2 accuracy", "0.995", "—"],
              ["ROC-AUC (macro, OvR)", "0.995", "—"], ["mAP (macro)", "0.980", "—"], ["Log-loss", "0.229", "—"],
              ["Brier score", "0.091", "—"], ["ECE (15 bins)", "0.113", "—"]],
             [1.5, 0.7, 1.1])
    pp.table("Per-Class Test Results",
             ["Class", "Prec.", "Recall", "F1", "Spec."],
             [["Bacterial blight", "1.000", "0.946", "0.972", "1.000"], ["Curl virus", "0.894", "0.967", "0.929", "0.956"],
              ["Fusarium wilt", "1.000", "1.000", "1.000", "1.000"], ["Healthy leaf", "0.879", "0.806", "0.841", "0.978"],
              ["Verticillium wilt", "1.000", "1.000", "1.000", "1.000"]],
             [1.2, 0.5, 0.5, 0.5, 0.5])
    pp.full_width(lambda: pp.figure(IMG / "cn_confusion_clean.png", 5.4, "Test confusion matrix: counts (left) and "
                  "row-normalised (right)."))
    B("Validation accuracy was 96.4 % (macro-F1 0.965), close to the test value, and the training curves are smooth "
      "(Fig. 4). The ECE of 0.113 with a fitted temperature below one (T = 0.375) indicates under-confidence, which is "
      "plausible given label smoothing and mixed batches.")
    pp.full_width(lambda: pp.figure(IMG / "cn_training_curves_clean.png", FULL_W, "Validation macro-F1, validation negative "
                  "log-likelihood and training loss; the loss stays high by design because of mixed batches."))

    H2("Is the Model Using Shortcuts?")
    B("**Statistics-only baseline.** A random forest on 13 global image statistics (colour spread, file size, image size "
      "and similar, with no image content) reaches 86.4 % accuracy (macro-F1 0.847). Its recall is 1.00 on both wilts and "
      "0.44 on healthy leaves, and its most used feature is file size. Part of the accuracy on the wilt classes can "
      "therefore come from photo style, and the 95.0 % of CottonNet should not be read as pure symptom recognition.")
    B("**Robustness probes.** Table V gives test accuracy when a single property of the input is destroyed (single pass "
      "without flip averaging, hence 93.6 % for the unmodified input). Accuracy falls by 23 points without colour and by "
      "31 points when the central part is hidden by a border mask, so the model uses colour and the whole frame. "
      "Down-scaling, JPEG compression and a 50 % centre zoom change little.")
    pp.table("Test Accuracy under Input Probes",
             ["Probe", "Acc."],
             [["Original", "0.936"], ["Grayscale", "0.709"], ["Blur (σ = 3)", "0.864"], ["Low resolution (×0.25)", "0.905"],
              ["JPEG quality 15", "0.905"], ["Centre zoom 50 %", "0.950"], ["Darker (×0.6)", "0.918"],
              ["Border masked", "0.623"]],
             [1.8, 0.7])
    B("**Background-swap test.** For the 210 test images with an accepted leaf mask, we kept the leaf and replaced the "
      "background (Fig. 5). Two swaps were used: *in-family*, which uses the background families seen in training "
      "augmentation and therefore favours our method by construction, and *held-out*, which uses stripes, colour mosaics "
      "and sharp zoomed photo textures that never occur in training. Accuracy is 93.3 % on the unmodified subset, 88.6 % "
      "with in-family backgrounds and 81.4 % (CI 75.6–86.1 %) with held-out backgrounds. Recall under held-out "
      "backgrounds is 0.677 for blight, 0.845 for curl virus, 0.891 for Fusarium, 0.686 for healthy and 0.900 for "
      "Verticillium. The wilt classes thus keep most of their accuracy, but a drop of 11.9 points remains, so the model "
      "still depends on context to a measurable degree. We use only the held-out number as evidence of robustness. "
      "Without leaf-aware augmentation, accuracy on in-family swapped backgrounds was 55 % against 88 % with it; this "
      "comparison favours augmentation by design and we do not claim more from it.")
    pp.figure(IMG / "bg_swap_examples.jpg", COL_W, "The same test leaves with original (top), in-family (middle) and "
                                                   "held-out (bottom) backgrounds.")
    B("**Grad-CAM pointing game.** We checked whether the strongest Grad-CAM {gradcam} pixel falls inside our manually "
      "annotated lesion mask (Table VI). The lift over chance is above one for curl virus (2.9), Fusarium (5.3) and Verticillium "
      "(4.3), but the absolute hit rate is high only for Fusarium (0.85); for bacterial blight it is zero, which is "
      "consistent with very small lesions. The Grad-CAM evidence is therefore mixed.")
    pp.table("Grad-CAM Pointing Game on Test Images",
             ["Class", "n", "Hit rate", "Chance", "Lift"],
             [["Bacterial blight", "37", "0.000", "0.006", "0.0"], ["Curl virus", "60", "0.433", "0.152", "2.9"],
              ["Fusarium wilt", "46", "0.848", "0.161", "5.3"], ["Verticillium wilt", "40", "0.125", "0.029", "4.3"]],
             [1.2, 0.35, 0.6, 0.6, 0.45])

    H2("Efficiency")
    B("CottonNet has 7.92 M parameters and needs 3.13 GMACs at 320×320. On the RTX 4090 it takes 7.3 ms per image at "
      "batch size 1 and processes about 3,880 images/s at batch size 32. On an Intel Core i3-1305U laptop without a GPU, "
      "one forward pass takes 82.5 ms (median of 30), and a full service call with decoding, quality gate, four flipped "
      "views and calibration takes 425 ms (median of 19 photos), so a district server can run the model without an "
      "accelerator. CottonNet is larger than EfficientNet-B0 in parameters (4.01 M) and cost (0.78 GMACs), so we claim "
      "no efficiency advantage.")
    H2("Reject Option")
    B("On the internal test set the reject option answered all 220 photos (quality-gate false-reject rate 0 % on the "
      "training, validation and test sets), so it did not change internal accuracy. Selective prediction by confidence "
      "alone does help in principle (Fig. 6): accuracy rises from 95 % at full coverage to 99 % at about 85 % coverage, "
      "but the deployed threshold (43.4 %) is too low to act on in-distribution photos.")
    pp.figure(IMG / "cn_risk_coverage.png", 2.9, "Risk–coverage curve on the test set using calibrated confidence.")
    B("Of ten synthetic non-leaf inputs, the system refused eight (black, white, solid green, solid grey, grey noise, "
      "colour noise, blobs and a checkerboard) and answered two (a colour gradient and random colour blocks). Without the "
      "option, the network labelled these inputs with up to 100 % confidence, for example “healthy leaf, 100 %” "
      "for a white frame. The gate cannot recognise leaves of other crops or non-cotton photos with natural texture.")
    H2("Photographs from Outside the Dataset")
    B("We tried 22 photographs collected by the authors and named by intended class: 6 blight, 4 curl virus, 3 Fusarium, "
      "3 healthy, 1 Verticillium and 5 powdery mildew. Powdery mildew is not a class of the model, the labels were "
      "assigned by the authors rather than verified by a plant pathologist, and some images show whole plants. All 22 "
      "passed the gate and the confidence check. Of the 17 photos of modelled classes, 8 were correct (47 %, Wilson 95 % "
      "CI 26–69 %): 4 of 6 blight and 4 of 4 curl virus, but none of the 3 Fusarium, 3 healthy or 1 Verticillium photos. "
      "Every wrong prediction was curl virus, often with high confidence, and all 5 powdery-mildew photos were also "
      "labelled curl virus. The optional feature-distance check refused 11 of the 22 photos but, as noted, was not "
      "reliable on real images. This set is small and unvalidated and must be read as an indication of failure, not as "
      "an accuracy estimate.")

    H1("Discussion and Limitations")
    B("**Within-dataset performance.** The internal result is solid under the stated protocol of grouped splits, no "
      "duplicates and a single test evaluation. Yet it comes from one source collection, and the statistics-only "
      "baseline (86.4 %) shows that the task is easy for a large share of the images.")
    B("**Domain gap.** The training set has no healthy field photographs and no wilt photographs taken in the field. The "
      "model therefore learned that a field-like background suggests curl virus or a healthy leaf and that a paper "
      "background suggests wilt. Leaf-aware augmentation reduces this dependence but leaves an 11.9-point loss under "
      "held-out backgrounds and does not repair the external photos. Closing the gap needs field data for every class, "
      "not further augmentation.")
    B("**Further limitations.** The results come from one training run, and the same recipe gave 95.0 % and 97.7 % in "
      "two runs, so several seeds or grouped cross-validation are needed for firm claims. GrabCut masks are approximate "
      "and missing for part of the blight images. There is no class for other diseases such as powdery mildew or for "
      "other crops. The test set has 220 images, and the interval of about ±2.9 points around 95.0 % is wide compared "
      "with the differences between recipes. Finally, the pointing game is mixed, and the reject option neither fired "
      "on real photos from the dataset nor detects non-cotton natural images.")

    H1("Conclusion")
    B("CottonNet, a compact residual-SE network trained from scratch, classifies five cotton-leaf conditions with 95.0 % "
      "test accuracy (macro-F1 0.948) on a leak-free split. Diagnostics show that part of this accuracy relies on photo "
      "style: a statistics-only model reaches 86.4 %, and replacing the background of test leaves with unseen patterns "
      "lowers accuracy to 81.4 %. Leaf-aware augmentation and a reject option make the model more robust to synthetic "
      "backgrounds and non-leaf inputs, but they do not solve generalisation to photographs from outside the dataset, "
      "where most healthy, wilt and whole-plant images are read as curl virus. Future work should add field photographs "
      "of every class, several seeds or cross-validation, and a class for out-of-scope inputs.")

    P("Heading 5", "Acknowledgment")
    B("The authors thank the Department of Computer Engineering, Vidyalankar Institute of Technology, for facilities and "
      "GPU access, and the contributors of the cotton-leaf images published on Mendeley Data.")
    P("Heading 5", "References")
    pp.references()


def main():
    pp = mp.Paper()
    pp.set_title_and_authors()
    write(pp)
    pp.doc.core_properties.title = mp.TITLE
    pp.doc.save(mp.OUT_DOCX)
    print("saved", mp.OUT_DOCX, len(mp.CITED), "references")
    mp.word_finish()


if __name__ == "__main__":
    main()
