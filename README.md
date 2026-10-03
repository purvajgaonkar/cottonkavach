# 🌿 CottonNet: Cotton Leaf Disease Classification & Robustness Suite

This repository contains the training pipeline, testing suite, models, and evaluation results for **CottonNet** trained on the cleaned 5-class cotton dataset (**Without PWM**).

---

## 📌 Project Overview

CottonNet is a deep learning architecture designed for robust classification of cotton leaf diseases, featuring:
- **5 Target Classes**: `Bacterial_Blight`, `Curl_Virus`, `Fusarium_Wilt`, `Healthy_Leaf`, and `Verticillium_Wilt`.
- **Background Robustness & Domain Invariance**: Active leaf segmentation via GrabCut and randomized background swapping during training to eliminate background shortcut learning.
- **Selective Classification & Rejection Option**: Rejection head calibrated using Mahalanobis distance in feature space and softmax confidence to flag ambiguous, low-quality, or synthetic probe images instead of guessing.
- **Interpretability**: Grad-CAM saliency maps and pointing game validation to verify attention focuses on actual leaf pathology.

---

## 📊 Model Performance on Cleaned Test Set (220 images)

| Metric | Score | 95% Confidence Interval |
| :--- | :---: | :---: |
| **Accuracy** | **95.00%** | [91.96%, 97.81%] |
| **Macro F1** | **94.84%** | [91.75%, 97.74%] |
| **Balanced Accuracy** | **94.37%** | [91.19%, 97.57%] |
| **Top-2 Accuracy** | **99.55%** | — |
| **Macro ROC-AUC (OvR)** | **99.52%** | — |
| **Matthews Correlation (MCC)** | **0.937** | [0.899, 0.973] |
| **Cohen's Kappa** | **0.937** | [0.898, 0.972] |

---

## 📁 Repository Structure

```
├── CottonNet_FINAL.ipynb      # Complete training pipeline, ablation, and evaluation
├── CottonNet_Test_v2.ipynb    # Inference & robustness testing notebook on custom photos
├── cotton_data.py             # Data loading, GrabCut leaf segmentation, & augmentation
├── my_images/                 # Real-world test photographs (camera/phone captured)
├── results_v2/                # Evaluation plots, confusion matrices, metrics, & checkpoints
│   ├── final_cottonnet.pt     # Final model checkpoint
│   ├── training_curves.png    # Training & validation progression
│   ├── bg_swap_examples.png   # Examples of background swap augmentations
│   └── cottonnet_long_bg/     # Full metrics, ROC curves, calibration, and Grad-CAM gallery
└── test_results/              # Inference outputs, Grad-CAM maps, and synthetic probe tests
```

---

## 🚀 Getting Started

### 1. Environment Requirements
- Python 3.10+
- PyTorch 2.x with CUDA (tested with CUDA 11.8 on RTX 4090)
- Dependencies: `torch`, `torchvision`, `numpy`, `pandas`, `scipy`, `scikit-learn`, `matplotlib`, `opencv-python`, `pillow`

### 2. Running Training
Open and run `CottonNet_FINAL.ipynb` in VS Code or Jupyter Lab. Ensure your dataset path is configured in Cell 5.

### 3. Evaluating Custom Photos
Run `CottonNet_Test_v2.ipynb` to evaluate images in `my_images/`. The notebook evaluates confidence, applies selective rejection thresholds, and renders Grad-CAM heatmaps.
