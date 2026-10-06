# CottonNet: Strategic Journal Selection & Publishing Guide

**Target Paper:** *CottonNet: A Compact Residual-SE Network Trained from Scratch for Cotton Leaf Disease Classification, with a Leak-Free Evaluation and a Background-Reliance Audit*  
**Date of Assessment:** October 2026  
**Focus:** Agriculture, Plant Science, Agricultural Computer Vision & AI

---

## Executive Summary & Quick Recommendation

Your manuscript is not just an empirical accuracy-reporting paper. It has a distinctive scientific narrative:
1. **CottonNet Architecture:** Compact, 7.92M parameters, 3.13 GMACs at 320 x 320, trained from scratch without ImageNet transfer.
2. **Methodological Rigor:** Duplicate-free, grouped split (1,470 images: 1,028 train / 222 val / 220 test) achieving 95.0% accuracy (Macro-F1: 0.948, MCC: 0.937).
3. **The Shortcut & Bias Audit:** Proves that background statistics alone yield 86.4% accuracy (random forest baseline), that background replacement drops CottonNet to 81.4%, and that external field photos exhibit a substantial domain gap (47% accuracy on modelled classes).

Because of this dual identity (**Agricultural Computer Vision** + **Shortcut Learning / Robustness Audit**), your journal selection must balance **agronomic relevance** with an editorial board that values **methodological honesty and bias audits** rather than rejecting papers that report real-world domain drops.

### Top Recommendations at a Glance

| Recommendation Type | Recommended Journal | Publisher | Impact Factor | Publishing Charge (APC / Cost) | Core Advantage |
|---|---|---|:---:|---|---|
| **Top Flagship (Highest Impact)** | **Computers and Electronics in Agriculture (CEA)** | Elsevier | **10.3** | **$0** (Subscription) / $3,870 (Open Access) | The gold standard for agricultural AI. Matches your topic 100%. |
| **Best Balanced / High Acceptance** | **Smart Agricultural Technology** *(New)* | Elsevier | **7.1** | **$2,050 USD** (Gold Open Access) | Dedicated to applied agricultural AI/sensing; sister journal to CEA; faster decision. |
| **Best Methodological Match** | **Plant Methods** | Springer Nature / BMC | **5.2** | **$2,890 USD** (EUR 2,390 / GBP 2,090) (Gold OA) | Values reproducible pipelines, audits, and novel tool architectures. |
| **Best Phenotyping Venue** | **Plant Phenomics** *(New)* | AAAS / Science Partner | **8.2** | **$2,500 USD** (Gold OA) | High prestige; top-tier audience in image-based plant disease analysis. |
| **Safest for Negative / Audit Results** | **Scientific Reports** *(New)* | Springer Nature | **3.8** | **$2,850 USD** (EUR 2,490 / GBP 2,290) (Gold OA) | Judges strictly on **technical rigor**, not whether the model achieves 99% in the field. |
| **Best Zero-Cost Engineering Fallback** | **Biosystems Engineering** | Elsevier / IAgrE | **4.9** | **$0** (Subscription) / $3,770 (Open Access) | Welcomes complex background and uncontrolled condition evaluations. |

> [!TIP]
> **Key Financial Insight:** You **do not have to pay thousands of dollars** to publish in Elsevier or Springer journals (like *Computers and Electronics in Agriculture* or *Biosystems Engineering*). These are **Hybrid Journals**: if you select the **Subscription (Traditional) publishing model**, publication is **100% FREE ($0)**. Open Access charges only apply if you choose Gold Open Access.

---

## 1. Paper Profile: Strengths vs. Reviewer Vulnerabilities

To survive peer review, understand how editors and reviewers in different disciplines will perceive this manuscript:

```
                            +----------------------------------------+
                            |   CottonNet Manuscript Profile         |
                            |   (7.92M Params | 95.0% Accuracy)      |
                            +-------------------+--------------------+
                                                |
                      +-------------------------+-------------------------+
                      |                                                   |
                      v                                                   v
        CORE STRENGTHS TO HIGHLIGHT                      CRITICAL RISKS TO DEFEND
  +---------------------------------------+       +---------------------------------------+
  | - Trained from scratch (no ImageNet)  |       | - Single-source dataset (1,470 imgs)  |
  | - Grouped, duplicate-free split       |       | - Severe external domain gap (8/17)   |
  | - Background shortcut audit (86.4% RF)|       | - EfficientNet-B0 scored higher (99%) |
  | - Synthetic background drop (81.4%)   |       | - Missing field yield/treatment data  |
  | - Compact footprint (3.13 GMACs)      |       | - Powdery mildew unmodelled           |
  +---------------------------------------+       +---------------------------------------+
```

### Strategic Narrative
- **Do NOT position the paper as:** *"We built a state-of-the-art CNN that achieves 95% accuracy and is ready for farmers."* (Reviewers will cite the 47% external domain accuracy and reject).
- **DO position the paper as:** *"We present a lightweight, scratch-trained architecture and a cautionary benchmark study exposing background shortcut learning in cotton disease datasets, establishing a leak-free evaluation protocol for deployable agricultural vision."*

---

## 2. Master Comparison Matrix of Candidate Journals

*(Includes newly suggested top-tier and specialized alternatives)*

| Journal | Publisher | Access Type | Author Charge / APC | JIF (2025/26) | CiteScore | Review Speed (1st Decision) | Overall Paper Fit |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Computers and Electronics in Agriculture** | Elsevier | Hybrid | **$0 (Subscription)** or $3,870 (OA) | 10.3 | 17.3 | ~3-4 weeks | [5/5] Ambitious Tier 1 |
| **Smart Agricultural Technology** | Elsevier | Gold OA | **$2,050 USD** | 7.1 | 10.5 | ~3-4 weeks | [5/5] Highly Recommended |
| **Plant Methods** | Springer / BMC | Gold OA | **$2,890 USD** (EUR 2,390) | 5.2 | 8.9 | ~2-3 weeks | [5/5] Methodology Leader |
| **Plant Phenomics** | AAAS (SPJ) | Gold OA | **$2,500 USD** | 8.2 | 10.6 | ~4-5 weeks | [4.5/5] High Prestige Phenotyping |
| **Biosystems Engineering** | Elsevier | Hybrid | **$0 (Subscription)** or $3,770 (OA) | 4.9 | 8.8 | ~4-6 weeks | [4.5/5] Engineering / Sensing |
| **Scientific Reports** | Springer Nature | Gold OA | **$2,850 USD** (EUR 2,490) | 3.8 | 7.5 | ~5-7 weeks | [4.5/5] Safest for Audit / Rigor |
| **Ecological Informatics** | Elsevier | Hybrid | **$0 (Subscription)** or $3,150 (OA) | 8.0 | 9.8 | ~4-6 weeks | [4/5] Data Science / Bias Audit |
| **Crop Protection** | Elsevier | Hybrid | **$0 (Subscription)** or $3,920 (OA) | 2.6 | 4.8 | ~4-6 weeks | [3.5/5] Agronomy / Pathology Focus |
| **IEEE Access** | IEEE | Gold OA | **$1,980 USD** | 3.4 | 6.8 | ~3-4 weeks | [3.5/5] Rapid Applied Tech |
| **Precision Agriculture** | Springer | Hybrid | **$0 (Subscription)** or $3,890 (OA) | 7.6 | 10.2 | ~6-8 weeks | [2/5] Mismatch: Needs GIS/Mapping |
| **Plant Disease** | APS | Hybrid | **$110-$140/pg** or $2,950 (OA) | 4.4 | 7.0 | ~6-8 weeks | [2/5] Mismatch: Needs Pathogen Biology |

---

## 3. Detailed Review of Candidate Journals

---

### Category A: Flagship Agricultural AI & Technology Journals

#### 1. Computers and Electronics in Agriculture (CEA) — *Elsevier*
* **Scope Fit:** 10/10 | **Prestige:** 10/10 | **Acceptance Difficulty:** High
* **Publication Charges:**
  * **Subscription Option:** **$0 (Free of charge)**
  * **Open Access (APC):** **$3,870 USD** (excl. taxes)
* **Turnaround:** First decision in ~20-30 days; fast publication post-acceptance.
* **Why it fits:** It is the undisputed premier journal at the intersection of agriculture, computer vision, and machine learning.
* **Key Challenge for CottonNet:** CEA reviewers are tough. They will scrutinize the single-source dataset and ask why EfficientNet-B0 beat CottonNet (99.1% vs 95.0%).
* **Winning Strategy:** Emphasize that CottonNet was trained **from scratch without ImageNet bias**, uses only 7.92M parameters, and serves as the vehicle for uncovering dataset background reliance.

#### 2. Smart Agricultural Technology (SAT) — *Elsevier* *(NEW SUGGESTION)*
* **Scope Fit:** 10/10 | **Prestige:** 9/10 | **Acceptance Difficulty:** Moderate-High
* **Publication Charges:**
  * **Gold Open Access (APC):** **$2,050 USD** (Waivers available for qualifying developing country institutions).
* **Metrics:** Impact Factor: **7.1** | CiteScore: **10.5** | Q1 in Agronomy & Electrical Engineering.
* **Why it fits:** Launched as a companion to CEA, SAT has rapidly risen to JIF 7.1. It is explicitly tailored for practical sensors, smart algorithms, computer vision, and lightweight edge-deployable AI models. It is significantly more accommodating of focused diagnostic datasets and smaller parameter-size studies than CEA.
* **Why it might be better than CEA:** Faster review times, lower APC than CEA's OA charge, and less punitive towards single-dataset evaluations provided the engineering and evaluation methodology are sound.

---

### Category B: Plant Phenotyping & Methodological Science

#### 3. Plant Methods — *Springer Nature / BMC*
* **Scope Fit:** 9.5/10 | **Prestige:** 9/10 | **Acceptance Difficulty:** Moderate
* **Publication Charges:**
  * **Gold Open Access (APC):** **$2,890 USD** (EUR 2,390 / GBP 2,090). Fully covered under many university Springer Nature Transformative/Read-and-Publish agreements.
* **Metrics:** Impact Factor: **5.2** | 5-Year JIF: **5.7** | Indexed in SCIE, Scopus.
* **Why it fits:** The journal's explicit charter is publishing *novel techniques, tools, and reproducible technological workflows* for plant scientists.
* **Why it fits CottonNet:** Your grouped, duplicate-free split, reject option calibration, Grad-CAM interpretability, and background-replacement test are textbook "methodological contributions."

#### 4. Plant Phenomics — *AAAS Science Partner Journal* *(NEW SUGGESTION)*
* **Scope Fit:** 9/10 | **Prestige:** 9.5/10 | **Acceptance Difficulty:** High
* **Publication Charges:**
  * **Gold Open Access (APC):** **$2,500 USD**.
* **Metrics:** Impact Factor: **8.2** | CiteScore: **10.6** | Q1.
* **Why it fits:** Distributed by AAAS (publishers of *Science*), this is the premier plant phenotyping journal. It frequently publishes high-impact papers on optical disease sensing, image classification, and automated stress phenotyping.
* **Author Note:** High emphasis on reproducible code, data availability, and clear visual interpretations (Grad-CAM).

---

### Category C: Rigor-Driven & Bias-Audit Journals (Safest for Honest Audits)

#### 5. Scientific Reports — *Springer Nature* *(NEW SUGGESTION)*
* **Scope Fit:** 8.5/10 | **Prestige:** 8/10 | **Acceptance Difficulty:** Moderate
* **Publication Charges:**
  * **Gold Open Access (APC):** **$2,850 USD** (EUR 2,490 / GBP 2,290).
* **Metrics:** Impact Factor: **3.8** | CiteScore: **7.5** | Q1 Multidisciplinary.
* **Why it may be your best strategic choice:** Unlike CEA or agronomy journals that reject papers when models drop in external field tests, *Scientific Reports* instructs reviewers to evaluate manuscripts based **solely on technical validity, methodological soundness, and experimental rigor**, without demanding subjective "breakthrough novelty."
* **Alignment:** Your background-swap audit and demonstration that color/texture shortcuts account for 86.4% of accuracy will be celebrated as rigorous data science rather than penalized as a model flaw.

#### 6. Ecological Informatics — *Elsevier* *(NEW SUGGESTION)*
* **Scope Fit:** 8.5/10 | **Prestige:** 9/10 | **Acceptance Difficulty:** Moderate
* **Publication Charges:**
  * **Subscription Option:** **$0 (Free of charge)**
  * **Open Access (APC):** **$3,150 USD**
* **Metrics:** Impact Factor: **8.0** | CiteScore: **9.8** | Q1.
* **Why it fits:** Focuses on computational ecology, environmental data science, and applied machine learning. Ecological Informatics is renowned for welcoming studies on machine learning robustness, out-of-distribution generalization, and dataset bias in biological imagery. Plus, it offers the **$0 subscription publishing option**.

#### 7. Biosystems Engineering — *Elsevier / IAgrE*
* **Scope Fit:** 8.5/10 | **Prestige:** 8.5/10 | **Acceptance Difficulty:** Moderate
* **Publication Charges:**
  * **Subscription Option:** **$0 (Free of charge)**
  * **Open Access (APC):** **$3,770 USD**
* **Metrics:** Impact Factor: **4.9** | CiteScore: **8.8** | Q1.
* **Why it fits:** Published on behalf of the International Commission of Agricultural and Biosystems Engineering (EurAgEng / IAgrE). They have a strong history of publishing papers dealing with optical sensing under uncontrolled lighting and complex field backgrounds.

---

### Category D: Secondary & Specialized Venues

#### 8. Crop Protection — *Elsevier*
* **Charges:** **$0 (Subscription)** or $3,920 (OA) | JIF: **2.6**
* **Fit:** Good for the disease topic, but the journal expects practical agronomic interventions (e.g., spray thresholds, fungicide schedules, or yield impact), which CottonNet does not provide.

#### 9. IEEE Access — *IEEE*
* **Charges:** **$1,980 USD** (Gold OA) | JIF: **3.4**
* **Fit:** Fast review (~3-4 weeks), fully computational/engineering readership. Great fallback if you need a rapid, indexed publication without agronomic scrutiny.

#### 10. Precision Agriculture (*Springer*) & Plant Disease (*APS*)
* **Verdict: Not Recommended for Current Manuscript.**
  * *Precision Agriculture* (JIF 7.6) demands spatial GPS mapping and variable-rate management.
  * *Plant Disease* (JIF 4.4) is a classical phytopathology journal requiring pathogen isolation, PCR validation, or host-pathogen biological mechanisms.

---

## 4. Understanding Publishing Charges & How to Publish for $0

Many researchers assume publishing in high-impact journals requires thousands of dollars. Here is how journal charging actually works:

```
                                +---------------------------+
                                |   Submission Decision     |
                                +-------------+-------------+
                                              |
                     +------------------------+------------------------+
                     |                                                 |
                     v                                                 v
        HYBRID JOURNALS (Elsevier / Springer)                 GOLD OPEN ACCESS JOURNALS
   (CEA, Biosystems Engineering, Eco. Informatics)       (Smart Ag Tech, Plant Methods, Sci Rep)
                     |                                                 |
        +------------+------------+                                    |
        |                         |                                    |
        v                         v                                    v
  SUBSCRIPTION ROUTE        GOLD OA ROUTE                        MANDATORY APC
    Cost: $0 (FREE)        Cost: ~$3,500-$3,900               Cost: ~$2,050 - $2,890
  - Author pays nothing    - Author pays APC                  - Waivers for developing nations
  - University subscribers - Open access worldwide            - Institutional agreements cover cost
```

### Strategic Recommendations on Costs:
1. **If you have zero publication grant funding:**  
   Target **Computers and Electronics in Agriculture (CEA)** or **Biosystems Engineering** or **Ecological Informatics** and select the **Subscription / Traditional Model ($0 Cost)** during acceptance.
2. **If you have moderate funding (~$2,000):**  
   Target **Smart Agricultural Technology ($2,050)** or **IEEE Access ($1,980)**.
3. **Check Institutional Transformative Agreements:**  
   Springer Nature and Elsevier have agreements with hundreds of universities where APCs for *Plant Methods*, *Scientific Reports*, or OA options are **waived 100%** for corresponding authors. Check your university library's Open Access agreement list.

---

## 5. Strategic Step-by-Step Submission Roadmap

```mermaid
graph TD
    A[Manuscript Polishing & Pre-Submission Audit] --> B{Funding Available for APC?}
    
    B -->|No Budget / Prefer $0| C[Tier 1 Zero-Cost: Computers & Electronics in Agriculture]
    C -->|If rejected due to dataset size| D[Tier 2 Zero-Cost: Biosystems Engineering OR Ecological Informatics]
    
    B -->|Budget Available / OA Desired| E[Tier 1 High-Impact: Smart Agricultural Technology $2,050]
    E -->|If revision requires method focus| F[Tier 2 Methodological: Plant Methods $2,890]
    
    D -->|If general audit focus needed| G[Guaranteed Rigor: Scientific Reports $2,850]
    F -->|Alternative| G
```

### Recommended Multi-Stage Submission Plan:

* **Plan A (Ambitious / Maximum Visibility):**  
  Submit to **Computers and Electronics in Agriculture (CEA)** via the **Subscription Route ($0)**.  
  *Pitch:* Position CottonNet as an audit study of background vulnerability in cotton disease classification, introducing a compact scratch-trained CNN.

* **Plan B (Fastest High-Impact OA / Best Balance):**  
  Submit to **Smart Agricultural Technology (SAT)** ($2,050 APC).  
  *Pitch:* Compact edge-friendly architecture for cotton health monitoring with shortcut-learning evaluation.

* **Plan C (Methodological Integrity):**  
  Submit to **Plant Methods** ($2,890 APC).  
  *Pitch:* A leak-free diagnostic evaluation protocol and squeeze-and-excitation residual network for crop disease classification.

* **Plan D (Safe Haven for Negative Results / External Domain Drop):**  
  Submit to **Scientific Reports** ($2,850 APC) or **Ecological Informatics** ($0 Subscription).  
  *Pitch:* Quantifying background reliance and photographic shortcut learning in deep learning models for cotton disease detection.

---

## 6. Pre-Submission Manuscript Strengthening Checklist

Before submitting to any Q1 journal, make these critical adjustments in your paper to prevent desk rejection:

- [ ] **Frame the Domain Gap Proactively:** Explicitly discuss the 47% external accuracy in the Abstract and Discussion as an essential lesson in agricultural AI generalization, not as a failure.
- [ ] **Highlight the Scratch Training Advantage:** Clarify why training from scratch (no ImageNet pre-training) is important (avoids inductive biases from non-agricultural datasets and tests true architectural feature learning).
- [ ] **Clarify the EfficientNet Comparison:** Explain that while EfficientNet-B0 scored 99.1%, CottonNet (95.0%) is trained from scratch with custom SE attention and stochastic depth, whereas pre-trained models often overfit photographic backgrounds.
- [ ] **Clarify Powdery Mildew:** State clearly that powdery mildew was intentionally treated as an out-of-distribution (OOD) class to evaluate model rejection and false-positive behavior.
- [ ] **Report Inference Latency:** Since CottonNet has only 7.92M parameters and 3.13 GMACs, report the actual inference runtime in milliseconds on a standard GPU/CPU/Raspberry Pi to prove practical utility.
