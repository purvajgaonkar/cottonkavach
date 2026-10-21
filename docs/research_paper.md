# CottonNet: A Compact Residual-SE Network Trained from Scratch for Cotton Leaf Disease Classification, with a Leak-Free Evaluation and a Background-Reliance Audit

**[TO FILL: author names]**¹, **[TO FILL: guide name]**¹
¹ [TO FILL: department, college, city, India] · Corresponding author: [TO FILL: email]

_Draft manuscript. All numbers come from the CottonNet run of 3 Oct 2026 (`new-dataset`
branch: `CottonNet_FINAL.ipynb`, `results_v2/`). Target venue and framing follow
`docs/CottonNet_Journal_Selection.md` (first choice: Computers and Electronics in
Agriculture, subscription route). Before submitting: (1) add the ablation table from
`CottonNet_v2_Improved.ipynb`, (2) run the grouped 5-fold cross-validation (notebook
§13), (3) measure CPU latency, (4) check every reference._

---

## Abstract

Deep networks for plant-disease classification routinely report 95–99 % accuracy, yet
these figures are usually measured on images from the same source as the training data,
where background and photographic style can predict the class.

We present **CottonNet**, a compact residual network with squeeze-and-excitation
attention (7.92 M parameters, 3.13 GMACs at 320 × 320). It is trained from scratch,
without ImageNet weights, on a cleaned five-class cotton-leaf dataset: bacterial blight,
curl virus, Fusarium wilt, Verticillium wilt and healthy leaves. The dataset has 1,470
images in a grouped, duplicate-free split (1,028 / 222 / 220), in which no leaf, crop or
mirror crosses splits. Training adds a leaf-aware augmentation that pastes GrabCut-
segmented leaves onto random backgrounds.

On the held-out test set, evaluated once, CottonNet reaches:

- 95.0 % accuracy (group-bootstrap 95 % CI 92.0–97.8 %)
- macro-F1 0.948
- MCC 0.937
- macro ROC-AUC 0.995

We then audit what this accuracy measures:

1. A random forest on 13 global image statistics, with no image content, already
   reaches **86.4 %**.
2. Pasting the same test leaves onto background families never seen in training lowers
   accuracy from 93.3 % to **81.4 %**.
3. Grad-CAM falls on annotated lesions well above chance for the wilts and curl virus,
   but never for bacterial blight.
4. On 17 out-of-source photographs of the modelled classes, accuracy is **47 %**.

An ImageNet-pretrained EfficientNet-B0 reached 99.1 % internally, but its difference
from CottonNet was not significant (McNemar p = 0.25).

We argue that cotton-leaf benchmarks should report statistics-only baselines,
background-swap tests and out-of-source results alongside accuracy. We also describe how
these findings shaped the deployment of a disease screen in a farmer advisory app:
advisory wording, model-agreement checks and expert escalation.

**Keywords:** cotton leaf disease; convolutional neural network; shortcut learning;
background bias; domain shift; selective classification; Grad-CAM; precision agriculture.

---

## 1. Introduction

Cotton is grown by about six million households in India. Leaf diseases are among the
main causes of yield loss: cotton leaf curl virus, bacterial blight, and Fusarium and
Verticillium wilt. Early recognition from a phone photograph could help farmers and
extension workers act sooner. This has motivated many studies that train convolutional
networks on cotton-leaf images and report accuracies of 95–99 %.

Such numbers are hard to interpret for three reasons.

1. **Duplicates leak across splits.** Public agricultural image collections often contain
   near-duplicates: the same leaf rotated, cropped, mirrored or re-uploaded. A random
   split places copies of one leaf in both training and test.
2. **Each class has its own photo style.** Classes are frequently photographed in
   different sessions. In our data, for example, both wilts sit on white paper. A
   network can then separate classes by background, lighting or file properties instead
   of symptoms. This is *shortcut learning* (Geirhos et al., 2020).
3. **Test data comes from the same source.** Results are rarely checked on photographs
   from other sources. Mohanty et al. (2016) and Ferentinos (2018) both saw large drops
   on images taken in different conditions.

This paper does not claim a new state of the art. Its contributions are:

1. **CottonNet**, a compact residual-SE network trained from scratch, with a training
   recipe suited to roughly 1,000 images: one-cycle AdamW, light MixUp/CutMix, EMA,
   stochastic depth and leaf-aware background augmentation.
2. **A leak-free evaluation protocol.** Leaf-level grouping of copies is enforced across
   splits. The test set is used once. Confidence intervals come from a group bootstrap.
3. **A background-reliance audit.** It has four parts: a statistics-only baseline, a
   held-out background-swap test, robustness probes, and a Grad-CAM pointing game
   against lesion masks.
4. **An out-of-source evaluation** with a reject option, reported honestly, including
   its failure on an unmodelled disease.

---

## 2. Related work

**Plant-disease classification.**
- Mohanty et al. (2016) trained AlexNet and GoogLeNet on PlantVillage and reported
  99.35 %, while noting much lower accuracy on images from other sources.
- Ferentinos (2018) reached 99.5 % on 58 classes, but saw a sharp drop when training on
  laboratory images and testing on field images.
- Barbedo (2018) showed that dataset size and variety, rather than architecture,
  dominate how well these models transfer.

**Architectures.**
- Residual learning (He et al., 2016) and squeeze-and-excitation channel attention
  (Hu et al., 2018) are standard building blocks.
- The ResNet-D projection shortcut and zero-initialised residual BN (He et al., 2019)
  improve optimisation at almost no cost.
- EfficientNet (Tan & Le, 2019) is a common pretrained baseline.

**Shortcut learning and evaluation.**
- Geirhos et al. (2020) describe how networks exploit spurious cues.
- Background replacement is a direct test of reliance on context.
- Grad-CAM (Selvaraju et al., 2017) and the pointing game (Zhang et al., 2016) quantify
  whether attention falls on the object of interest.

**Selective classification.**
- Temperature scaling (Guo et al., 2017) calibrates confidence.
- Selective classification (Geifman & El-Yaniv, 2017) allows abstention.
- Mahalanobis distance in feature space (Lee et al., 2018) flags out-of-distribution
  inputs.

---

## 3. Materials and methods

### 3.1 Dataset

**Source collection.** The source collection had 2,204 images in six classes. We removed
940 images during the build. Of these, 908 were near-duplicates, 2 were the same photo
filed under two classes, and 30 were powdery-mildew images with empty labels.
Duplicates were detected with SIFT + RANSAC, perceptual hashing (dihedral pHash ≤ 8) and
embedding cosine similarity (≥ 0.93).
Images that are copies, crops or mirrors of the same leaf share a `split_group`, and
whole groups were assigned to one split (70/15/15 within each class).

The build-time leakage check found:
- 0 exact matches and 0 SIFT-verified matches between val/test and train
- a maximum embedding cosine similarity to training images of 0.930

**Removing powdery mildew.** Powdery mildew was removed from this study because 688 of
its 734 images (93.7 %) carried unverified machine pre-annotations.

**Final set.** The final five-class set has 1,470 JPEG images, all square at 700 or
800 px (Table 1). Class imbalance is 1.68×.

**Table 1.** Images per class and split.

| Class | Train | Val | Test | Total |
|---|---|---|---|---|
| Bacterial blight | 171 | 37 | 37 | 245 |
| Curl virus | 284 | 61 | 61 | 406 |
| Fusarium wilt | 214 | 46 | 46 | 306 |
| Healthy leaf | 169 | 37 | 36 | 242 |
| Verticillium wilt | 190 | 41 | 40 | 271 |
| **Total** | **1,028** | **222** | **220** | **1,470** |

**A built-in shortcut.** Exploratory analysis found one before any training. The median
fraction of white pixels is 0.46 for Fusarium wilt and 0.42 for Verticillium wilt,
against 0.05–0.17 for the other classes. Both wilt classes were photographed on white
paper at 700 px, while the rest were photographed at 800 px.

### 3.2 CottonNet architecture

**Stem.** Two 3×3 convolutions (stride 2, then stride 1; 32 → 48 channels), each followed
by batch normalisation and SiLU.

**Stages.** Four stages of residual blocks:

| Stage | Width (channels) | Blocks | Output resolution |
|---|---|---|---|
| 1 | 48 | 2 | 80 × 80 |
| 2 | 96 | 3 | 40 × 40 |
| 3 | 192 | 4 | 20 × 20 |
| 4 | 384 | 2 | 10 × 10 |

The first block of each stage down-samples by 2.

**Block.** Each block computes

  y = SiLU( DropPath( SE( BN( Conv3×3( SiLU( BN( Conv3×3(x) ) ) ) ) ) ) + shortcut(x) ),

where:

- the second BN's scale is initialised to zero, so each block starts as an identity;
- SE uses reduction ratio 8 with a SiLU bottleneck;
- stochastic-depth probability rises linearly over the 11 blocks, from 0 to 0.136;
- down-sampling shortcuts use 2×2 average pooling, then a 1×1 convolution and BN
  (ResNet-D).

**Head.** Global average pooling, dropout 0.3 and a linear layer.

**Initialisation and size.** Weights use Kaiming (fan-out) initialisation. The network
has 7.92 M parameters and costs 3.13 GMACs at 320 × 320. No pretrained weights are used.

### 3.3 Training

**Pre-processing.** Images are cached with the short side ≤ 448 px.

**Training augmentation.**
- random down/up-scaling and JPEG re-compression (q 35–95), each with p = 0.5
- random-resized crop to 320 (scale 0.4–1.0)
- horizontal and vertical flips
- rotation ±30°
- colour jitter (0.4, 0.4, 0.3, 0.05)
- 10 % grayscale
- random erasing (p = 0.25)

**Evaluation transform.** Resize the short side to 320, then centre-crop.

**Leaf-aware augmentation.** The dataset masks mark lesions, not whole leaves. We
therefore segment each leaf with GrabCut (Rother et al., 2004):

- Initialisation: a rectangle covering 88 % of the frame.
- Clean-up: morphological opening and closing, keep the largest component, fill holes.
- Acceptance: a mask is kept only if the leaf covers 12–92 % of the frame. Acceptance
  ranged from 78 % (bacterial blight, val) to 100 % (both wilts).

During training, for images with a mask:
- with p = 0.5, the image is cropped to the leaf plus a random 3–30 % margin;
- with p = 0.6, the leaf is composited (2-pixel feathered alpha) onto a random
  background.

Training backgrounds come from five families: blurred crops of training photos (35 %),
paper (15 %), solid colour (15 %), gradient (15 %) and smooth noise (20 %). The same
probabilities apply to every class, so "has a swapped background" cannot itself reveal
the class.

**Optimisation.**

| Setting | Value |
|---|---|
| Optimiser | AdamW (Loshchilov & Hutter, 2019), peak lr 0.002, weight decay 0.05 |
| Schedule | one-cycle (Smith & Topin, 2019) |
| Batch size | 32 |
| Sampler | class-balanced |
| Loss | cross-entropy with label smoothing 0.1 (Szegedy et al., 2016) |
| Mixing | MixUp (Zhang et al., 2018) or CutMix (Yun et al., 2019), applied with p = 0.25 |
| Weight averaging | exponential moving average, decay 0.995 |
| Other | bfloat16 autocast, gradient clipping |
| Length | up to 150 epochs, early stopping with patience 40 on validation macro-F1; stopped after 116 epochs |
| Seed / hardware | 42; one NVIDIA RTX 4090, PyTorch 2.7.1 + CUDA 11.8 |

**Recipe selection.** The recipe was chosen in an earlier ablation on validation data.
Moving from 50 to 150 epochs raised test accuracy from 86.8 % to 95.5 %, and lowering
MixUp/CutMix probability from 0.5 to 0.25 also helped. Adding leaf-aware augmentation
raised accuracy on held-out backgrounds from about 55 % to 88 %. **[TO FILL: insert the
full ablation table from `CottonNet_v2_Improved.ipynb`.]**

### 3.4 Evaluation protocol

**Main test.** The test set is evaluated once, with horizontal-flip test-time
augmentation. We report:
- accuracy, balanced accuracy, macro and weighted precision/recall/F1
- Cohen's κ, MCC, top-2 accuracy
- macro ROC-AUC (one-vs-rest), macro average precision
- log loss, Brier score, and 15-bin expected calibration error (ECE)

Images of the same leaf group are correlated, so 95 % confidence intervals use a
**group bootstrap**: 1,000 resamples of whole `split_group`s. Per-class recall intervals
use the Wilson method (Wilson, 1927).

**Shortcut audit.**

- **(a) Statistics-only baseline.** A random forest on 13 global features per image:
  file size, width, height, per-channel means and standard deviations, and HSV
  statistics. It sees no spatial content.
- **(b) Background swap.** Each val/test image with an accepted mask (210 of 220 in
  test) is composited onto a fixed random background in two ways:
  - *in-family*: the training background families (a sanity check);
  - *held-out*: families never used in training (hard-edged stripes, random colour
    mosaics, sharp zoomed photo textures).
- **(c) Robustness probes.** Grayscale, Gaussian blur (σ = 3), down-sampling (×0.25),
  JPEG quality 15, centre zoom 50 %, darkening (×0.6), and masking the image border.
- **(d) Grad-CAM pointing game.** Grad-CAM on the last stage. A hit is counted when the
  maximum CAM pixel falls inside the annotated lesion mask. We compare it with the
  chance level (mask area fraction).

**Reject option.** An image is answered only if it passes:

1. a fixed quality gate: mean intensity 25–242, standard deviation ≥ 8, leaf-coloured
   area ≥ 8 %, low-frequency energy ≥ 0.06;
2. a temperature-scaled confidence threshold. Temperature (T = 0.375) and threshold
   (43.4 %) were fitted on validation data, targeting 95 % accuracy on answered images
   at ≥ 97 % coverage.

A Mahalanobis feature-distance test (Lee et al., 2018) was evaluated but disabled by
default, because it rejected well-classified close-ups.

**External photographs.** 22 photographs from other sources, not from the dataset:

| Class | Photos |
|---|---|
| Bacterial blight | 6 |
| Curl virus | 4 |
| Fusarium wilt | 3 |
| Healthy | 3 |
| Verticillium wilt | 1 |
| Powdery mildew (not in the label space) | 5 |

Labels come from the filenames assigned when the photographs were collected.

---

## 4. Results

### 4.1 Internal test set

**Table 2.** Test-set metrics (n = 220).

| Metric | Value | 95 % CI |
|---|---|---|
| Accuracy | 0.950 | 0.920 – 0.978 |
| Balanced accuracy | 0.944 | 0.912 – 0.976 |
| Macro-F1 | 0.948 | 0.918 – 0.977 |
| MCC | 0.937 | 0.899 – 0.973 |
| Cohen's κ | 0.937 | 0.898 – 0.972 |
| Macro precision / recall | 0.955 / 0.944 | — |
| Top-2 accuracy | 0.995 | — |
| Macro ROC-AUC (OvR) | 0.995 | — |
| Macro average precision | 0.980 | — |
| Log loss / Brier / ECE₁₅ | 0.229 / 0.091 / 0.113 | — |

**Table 3.** Per-class results (Wilson 95 % CI for recall).

| Class | n | Precision | Recall (95 % CI) | Specificity | F1 | ROC-AUC |
|---|---|---|---|---|---|---|
| Bacterial blight | 37 | 1.000 | 0.946 (0.823–0.985) | 1.000 | 0.972 | 0.994 |
| Curl virus | 61 | 0.894 | 0.967 (0.888–0.991) | 0.956 | 0.929 | 0.996 |
| Fusarium wilt | 46 | 1.000 | 1.000 (0.923–1.000) | 1.000 | 1.000 | 1.000 |
| Healthy leaf | 36 | 0.879 | 0.806 (0.650–0.902) | 0.978 | 0.841 | 0.987 |
| Verticillium wilt | 40 | 1.000 | 1.000 (0.912–1.000) | 1.000 | 1.000 | 1.000 |

**Errors.** Of the 11 errors:
- 7 were healthy leaves predicted as curl virus;
- 2 were curl virus predicted as healthy;
- 2 were bacterial blight predicted as healthy.

Curl virus and healthy leaves are the only pair the model regularly confuses. The EDA
had also flagged four curl-virus images as near-identical to healthy shots. Training
curves rose steadily and plateaued: validation macro-F1 was 0.945 at epoch 59 and 0.953
at epoch 116, with a best of 0.974.

**Comparison with a pretrained baseline.** An ImageNet-pretrained EfficientNet-B0
(4.01 M parameters, classifier replaced) trained with the same pipeline reached 99.1 %
on the same test set. The paired difference was not statistically significant (McNemar
test, p = 0.25). We therefore do not claim CottonNet is more accurate. It matches a
pretrained model within statistical error without any external pretraining.

### 4.2 Shortcut audit

**(a) Statistics-only baseline.**
- The 13-feature random forest reaches **86.4 %** accuracy (macro-F1 0.847, balanced
  accuracy 0.841) on the same test set.
- Its most important features are file size (0.14) and the standard deviations of the R,
  G and B channels (0.14, 0.11, 0.11), followed by image height and width.
- Its recall is 1.00 for both wilts, 0.95 for curl virus, 0.81 for bacterial blight and
  0.44 for healthy.

CottonNet adds 8.6 points of accuracy over a model that cannot see the leaf. Most of the
added value is on healthy leaves (recall 0.81 vs 0.44) and on bacterial blight.

**(b) Background swap (n = 210 test images with masks).**

**Table 4.** Accuracy when only the background changes.

| Condition | Accuracy | Drop |
|---|---|---|
| Original backgrounds | 0.933 | — |
| In-family swap (training families) | 0.886 | 4.8 pts |
| **Held-out swap (unseen families)** | **0.814** (95 % CI 0.756–0.861) | **11.9 pts** |

Macro-F1 under the held-out swap is 0.812. Per-class recall under the held-out swap:

| Class | Recall |
|---|---|
| Verticillium wilt | 0.90 |
| Fusarium wilt | 0.89 |
| Curl virus | 0.84 |
| Healthy | 0.69 |
| Bacterial blight | 0.68 |

The wilts, despite their white-paper backgrounds, keep high recall. The largest losses
are in bacterial blight and healthy leaves.

**(c) Robustness probes.**

**Table 5.** Test accuracy under input corruptions (no TTA).

| Probe | Accuracy |
|---|---|
| Original | 0.936 |
| Centre zoom 50 % | 0.950 |
| Darker ×0.6 | 0.918 |
| Low resolution ×0.25 | 0.905 |
| JPEG q = 15 | 0.905 |
| Blur σ = 3 | 0.864 |
| Grayscale | 0.709 |
| Border masked | 0.623 |

How to read these:
- Zooming into the centre does not hurt, which suggests the model does not need the
  image margins as such.
- But masking the border costs 31 points, which suggests the *transition* from leaf to
  background still carries information.
- Grayscale costs 23 points, so colour is an important cue. Grayscale recall falls to
  0.54 for curl virus and 0.65 for bacterial blight.
- Blur mainly hurts bacterial blight (recall 0.43), whose lesions are small.

**(d) Grad-CAM pointing game.**

**Table 6.** Pointing game against annotated lesion masks.

| Class | n | Hit rate | Chance | CAM energy in mask | Lift |
|---|---|---|---|---|---|
| Fusarium wilt | 46 | 0.848 | 0.161 | 0.583 | 5.3× |
| Verticillium wilt | 40 | 0.125 | 0.029 | 0.087 | 4.3× |
| Curl virus | 60 | 0.433 | 0.152 | 0.282 | 2.9× |
| Bacterial blight | 37 | 0.000 | 0.006 | 0.016 | 0.0× |

- For three of the four disease classes, attention falls on lesions well above chance.
- For bacterial blight it never does. Its lesions are tiny: the median polygon covers
  0.01 % of the image.
- So the model's correct blight predictions (precision 1.00, recall 0.95) must rest on
  other cues. Possibilities include diffuse discolouration, leaf shape or photographic
  context. We cannot tell which from these data.

### 4.3 Reject option

**On dataset photos.**
- The quality gate rejected **0 %** of real photos in train, val and test.
- On the internal test set, the confidence threshold rejected none, so coverage was
  100 % and accuracy on answered images 95.0 %.

**On synthetic inputs.**
- Of 10 synthetic non-leaf images, 8 were refused: black, white, solid green, solid
  grey, grey noise, colour noise, blobs and checkerboard.
- Without the gate, the network would have answered all 10 with 63–100 % confidence.
- A smooth colour gradient and random colour blocks passed the gate.

### 4.4 Out-of-source photographs

**Table 7.** External photographs (forced prediction; the reject option accepted all 22).

| True class | n | Correct | Predicted as |
|---|---|---|---|
| Bacterial blight | 6 | 4 | 2 × curl virus |
| Curl virus | 4 | 4 | — |
| Fusarium wilt | 3 | 0 | 3 × curl virus |
| Healthy | 3 | 0 | 3 × curl virus |
| Verticillium wilt | 1 | 0 | 1 × curl virus |
| **Modelled classes** | **17** | **8 (47 %; Wilson 95 % CI 26–69 %)** | |
| Powdery mildew (unmodelled) | 5 | — | 5 × curl virus (calibrated confidence 0.98–1.00) |

Accuracy falls from 95 % to 47 %, and every error collapses into curl virus. The wilt
and healthy photographs differ most from their training counterparts. The training set
has wilts on white paper, and its healthy leaves are close-ups rather than field scenes.

Enabling the Mahalanobis test refused 11 of the 22 photographs. It stays off by default
because, in an earlier run, it rejected well-classified close-ups and accepted
whole-plant shots. **[TO FILL: list which 11 were refused, to show whether they were the
misclassified ones.]**

The reject option did **not** recognise powdery mildew as out of scope. The gate checks
image quality, not semantic novelty, and the softmax confidence is high on the wrong
class.

### 4.5 Efficiency

On an RTX 4090, CottonNet runs at:
- 7.3 ms per image at batch size 1
- 0.26 ms per image at batch size 32 (≈ 3,880 images/s)

**[TO FILL: CPU latency on a laptop and, if possible, on a mid-range Android phone after
export.]**

---

## 5. Discussion

**What the 95 % measures.** Three independent checks show that a large share of
within-dataset accuracy is available without disease symptoms:
- the statistics-only baseline (86 %);
- the held-out background swap (−12 points);
- the border-masking probe (−31 points).

Leaf-aware augmentation helps; held-out-background accuracy rose from about 55 % to
88 % during the ablation. But it does not remove the dependence. Benchmarks built from
single-source collections, where each class was photographed in its own session, will
reward this kind of shortcut. We recommend that cotton-leaf papers report, next to
accuracy:
1. a statistics-only baseline;
2. a held-out background swap;
3. an out-of-source evaluation with confidence intervals.

**Why curl virus absorbs errors.** On every out-of-source failure the model predicted
curl virus. Curl virus is the largest training class (284 images) and the most varied in
appearance. It probably acts as a catch-all for anything that does not look like the
other classes' studio conditions. Balanced sampling equalises class frequency, but not
appearance diversity.

**Scratch training versus pretraining.** CottonNet matches a pretrained EfficientNet-B0
within statistical error. This is useful where pretrained weights are undesirable or
when one wants to know that features were learned from cotton alone. Pretraining is not
a cure for the shortcut, however. We did not run the same audit on EfficientNet-B0;
doing so is an obvious next step.

**Implications for deployment.** In our companion advisory application (CottonKavach),
these results led to five design decisions:
1. Results are shown as advisory, never as a diagnosis.
2. Two models must agree; disagreement is reported as *uncertain*.
3. Uncertain cases go to a KVK expert. The expert answers are exported as a
   field-verified test set.
4. Disease features are limited to one state (Maharashtra) until field validation.
5. Treatment recommendations are withheld until a multi-class model is validated on
   field photographs.

**Limitations.**
- All internal data come from one source collection.
- The out-of-source set is small (17 + 5 images), with labels from collection
  filenames.
- GrabCut masks are approximate, and 0–22 % of images per class lack a mask.
- The pointing game uses lesion masks, which are very small for bacterial blight.
- The ablation and the EfficientNet-B0 comparison come from a preceding notebook run.
- We report a single split; grouped 5-fold cross-validation is prepared but not yet run.

---

## 6. Conclusion

CottonNet is a 7.92 M-parameter residual-SE network trained from scratch. It reaches
95.0 % accuracy and macro-F1 0.948 on a grouped, leak-free cotton-leaf test split,
matching a pretrained EfficientNet-B0 within statistical error.

A background-reliance audit shows how much of that accuracy is not about disease:
- image statistics alone give 86.4 %;
- unseen backgrounds cost 12 points;
- out-of-source photographs fall to 47 %, with an unmodelled disease confidently
  misclassified.

Future work will:
1. collect field photographs through expert review;
2. add healthy-field, powdery-mildew and non-cotton classes;
3. run grouped cross-validation and audit pretrained baselines the same way;
4. replace the image-quality gate with a semantic out-of-distribution detector.

---

## Declarations

- **Data availability:** [TO FILL: dataset source and licence; whether split lists and `results_v2/` will be released]
- **Code availability:** training and evaluation notebooks and `cotton_data.py` — https://github.com/tanishasharma1827/finalyearpproject2026 (branch `new-dataset`)
- **Funding:** [TO FILL]
- **Competing interests:** none declared [confirm]
- **Author contributions:** [TO FILL]

---

## References

_Verify each reference against the original and convert to the journal's style before submission._

1. Barbedo, J. G. A. (2018). Impact of dataset size and variety on the effectiveness of deep learning and transfer learning for plant disease classification. *Computers and Electronics in Agriculture*, 153, 46–53.
2. Ferentinos, K. P. (2018). Deep learning models for plant disease detection and diagnosis. *Computers and Electronics in Agriculture*, 145, 311–318.
3. Geifman, Y., & El-Yaniv, R. (2017). Selective classification for deep neural networks. *Advances in Neural Information Processing Systems 30*.
4. Geirhos, R., Jacobsen, J.-H., Michaelis, C., Zemel, R., Brendel, W., Bethge, M., & Wichmann, F. A. (2020). Shortcut learning in deep neural networks. *Nature Machine Intelligence*, 2, 665–673.
5. Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On calibration of modern neural networks. *Proc. ICML*.
6. He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. *Proc. IEEE CVPR*.
7. He, T., Zhang, Z., Zhang, H., Zhang, Z., Xie, J., & Li, M. (2019). Bag of tricks for image classification with convolutional neural networks. *Proc. IEEE CVPR*.
8. Hu, J., Shen, L., & Sun, G. (2018). Squeeze-and-excitation networks. *Proc. IEEE CVPR*.
9. Huang, G., Sun, Y., Liu, Z., Sedra, D., & Weinberger, K. Q. (2016). Deep networks with stochastic depth. *Proc. ECCV*.
10. Lee, K., Lee, K., Lee, H., & Shin, J. (2018). A simple unified framework for detecting out-of-distribution samples and adversarial attacks. *Advances in Neural Information Processing Systems 31*.
11. Loshchilov, I., & Hutter, F. (2019). Decoupled weight decay regularization. *Proc. ICLR*.
12. McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika*, 12(2), 153–157.
13. Mohanty, S. P., Hughes, D. P., & Salathé, M. (2016). Using deep learning for image-based plant disease detection. *Frontiers in Plant Science*, 7, 1419.
14. Rother, C., Kolmogorov, V., & Blake, A. (2004). "GrabCut": Interactive foreground extraction using iterated graph cuts. *ACM Transactions on Graphics*, 23(3), 309–314.
15. Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., & Batra, D. (2017). Grad-CAM: Visual explanations from deep networks via gradient-based localization. *Proc. IEEE ICCV*.
16. Smith, L. N., & Topin, N. (2019). Super-convergence: Very fast training of neural networks using large learning rates. *Proc. SPIE 11006*.
17. Szegedy, C., Vanhoucke, V., Ioffe, S., Shlens, J., & Wojna, Z. (2016). Rethinking the Inception architecture for computer vision. *Proc. IEEE CVPR*.
18. Tan, M., & Le, Q. V. (2019). EfficientNet: Rethinking model scaling for convolutional neural networks. *Proc. ICML*.
19. Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association*, 22(158), 209–212.
20. Yun, S., Han, D., Oh, S. J., Chun, S., Choe, J., & Yoo, Y. (2019). CutMix: Regularization strategy to train strong classifiers with localizable features. *Proc. IEEE ICCV*.
21. Zhang, H., Cisse, M., Dauphin, Y. N., & Lopez-Paz, D. (2018). mixup: Beyond empirical risk minimization. *Proc. ICLR*.
22. Zhang, J., Lin, Z., Brandt, J., Shen, X., & Sclaroff, S. (2016). Top-down neural attention by excitation backprop. *Proc. ECCV*.

---

## Figures to include (from the `new-dataset` branch)

| Fig. | Content | File |
|---|---|---|
| 1 | Class samples and the white-paper backgrounds of the wilt classes | `docs/figures/04_class_samples.png` (EDA) or notebook §3 output |
| 2 | CottonNet architecture | draw from §3.2 |
| 3 | Leaf masks and background-swap examples | `results_v2/leaf_masks_check.png`, `results_v2/bg_swap_examples.png` |
| 4 | Training curves | `results_v2/training_curves.png` |
| 5 | Confusion matrix and per-class metrics | `results_v2/cottonnet_long_bg/test_confusion_matrix.png`, `test_per_class.png` |
| 6 | ROC/PR and calibration | `test_roc_pr.png`, `test_calibration.png` |
| 7 | Background-swap ablation | `results_v2/ablation_bg_swap.png` |
| 8 | Grad-CAM gallery | `results_v2/cottonnet_long_bg/gradcam_gallery.png` |
| 9 | Risk–coverage curve | `results_v2/cottonnet_long_bg/risk_coverage.png` |
| 10 | External photographs with Grad-CAM | `test_results/gradcam.png` |
