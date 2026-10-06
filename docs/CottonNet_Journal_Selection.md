# CottonNet: Strategic Journal Selection & Publishing Guide

**Target Paper:** *CottonNet: A Compact Residual-SE Network Trained from Scratch for Cotton Leaf Disease Classification, with a Leak-Free Evaluation and a Background-Reliance Audit*  
**Date of Assessment:** October 2026  
**Focus:** Agriculture, Plant Science, Agricultural Computer Vision & AI  

---

## Executive Summary & Strategic Positioning

Your manuscript is not merely an empirical accuracy-reporting paper. It presents a clear and distinctive scientific contribution:
1. **CottonNet Architecture:** A compact convolutional network (7.92M parameters, 3.13 GMACs at 320 × 320) trained entirely from scratch without ImageNet transfer.
2. **Methodological Rigor:** A duplicate-free, grouped split (1,470 images: 1,028 train / 222 val / 220 test) achieving 95.0% test accuracy (Macro-F1: 0.948, MCC: 0.937).
3. **Shortcut & Bias Audit:** A systematic evaluation demonstrating that background color/texture statistics alone yield 86.4% classification accuracy via a random forest baseline, synthetic background replacement degrades CottonNet accuracy to 81.4%, and out-of-source photographs exhibit a substantial domain gap (47% accuracy on modelled classes).

Because of this dual focus (**Agricultural Computer Vision** + **Shortcut Learning & Robustness Audit**), target journal selection must balance agronomic relevance with editorial boards that value methodological transparency and bias audits rather than penalizing manuscripts that report real-world domain drops.

### Strategic Summary: Final Priority Recommendations

* **Recommended First Choice:** **Computers and Electronics in Agriculture (CEA)** — One of the strongest established journals at the intersection of agricultural technology, computer vision and AI.
* **Strongest Methodological Fallback:** **Plant Methods** — Ideal venue for leak-free evaluation protocols, diagnostic benchmarking, and reproducible computer vision workflows.
* **Strongest Applied-Agriculture Alternative:** **Smart Agricultural Technology (SAT)** — Rapidly emerging, dedicated applied-AI sister journal to CEA with a fast decision turnaround.

| Rank & Candidate Journal | Publisher | Access Model | Author Charge (APC / Cost) | JIF (2025/26) | CiteScore | Core Alignment |
|:---:|---|---|:---:|:---:|:---:|---|
| **1. Computers and Electronics in Agriculture** | Elsevier | Hybrid | **$0** (Subscription) / $3,870 (OA) | **10.3** | **17.3** | First-choice flagship; established benchmark venue for agricultural machine learning. |
| **2. Plant Methods** | Springer Nature / BMC | Gold OA | **$2,890 USD** (EUR 2,390) | **5.2** | **8.9** | Strongest methodological fallback; prioritizes reproducible pipelines, tools, and validation audits. |
| **3. Smart Agricultural Technology** | Elsevier | Gold OA | **$2,050 USD** | **7.1** | **10.5** | Strongest applied alternative; sister journal to CEA focused on practical, edge-oriented agricultural AI. |
| **4. Biosystems Engineering** | Elsevier / IAgrE | Hybrid | **$0** (Subscription) / $3,770 (OA) | **4.9** | **8.8** | Established engineering venue welcoming imaging evaluations under variable background conditions. |
| **5. Plant Phenomics** | AAAS / Science Partner | Gold OA | **$2,500 USD** | **8.2** | **10.6** | High-prestige phenotyping venue; strong interest in plant disease image analysis and feature interpretability. |
| **6. Scientific Reports** | Springer Nature | Gold OA | **$2,850 USD** (EUR 2,490) | **3.8** | **7.5** | Evaluates manuscripts on technical validity and methodological soundness; accommodates robustness audits. |

> [!TIP]
> **Financial Insight ($0 Publishing Option):** Publishing in prominent Elsevier and Springer hybrid journals (such as *Computers and Electronics in Agriculture* and *Biosystems Engineering*) does not require grant funding. Authors who select the **Subscription (Traditional) publishing model** incur **$0 in author fees**. Article Processing Charges (APCs) apply only when opting for Gold Open Access.

---

## 1. Manuscript Profile: Strengths vs. Reviewer Vulnerabilities

Understanding how peer reviewers across computational and agronomic disciplines will evaluate the manuscript is essential for positioning:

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
  | - Grouped, duplicate-free split       |       | - Domain drop on external photos (47%)|
  | - Background shortcut audit (86.4% RF)|       | - EfficientNet comparison (99.1% int) |
  | - Synthetic background drop (81.4%)   |       | - Unmodelled Powdery Mildew error (5/5|
  | - Compact footprint (3.13 GMACs)      |       | - Missing agronomic treatment data    |
  +---------------------------------------+       +---------------------------------------+
```

### Strategic Narrative
- **Do NOT position the paper as:** *"We present a state-of-the-art classifier that achieves 95% accuracy and is fully ready for commercial farm deployment."* (Reviewers will cite the 47% accuracy on external photographs and challenge the claim).
- **DO position the paper as:** *"We introduce a compact, scratch-trained architecture evaluated under a strict leak-free protocol, coupled with a systematic background-reliance audit that exposes severe shortcut learning in agricultural image benchmarks and establishes rigorous evaluation standards for plant disease classification."*

---

## 2. Master Comparison Matrix of Candidate Journals

The journals below are ordered according to our final prioritized ranking for the CottonNet manuscript:

*Note on Evaluation:* **Estimated Submission Risk for Our Paper** is our qualitative assessment based on the manuscript's specific scope, dataset characteristics, and methodology, rather than an official journal acceptance rate or probability.

| Rank | Journal | Publisher | Access Type | Author Charge / APC | JIF (2025/26) | CiteScore | 1st Decision | Estimated Submission Risk for Our Paper | Strategic Fit |
|:---:|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **1** | **Computers and Electronics in Agriculture** | Elsevier | Hybrid | **$0 (Subscription)** or $3,870 (OA) | 10.3 | 17.3 | ~3-4 wks | Moderate–High | First-Choice Flagship |
| **2** | **Plant Methods** | Springer / BMC | Gold OA | **$2,890 USD** (EUR 2,390) | 5.2 | 8.9 | ~2-3 wks | Moderate | Methodological Fallback |
| **3** | **Smart Agricultural Technology** | Elsevier | Gold OA | **$2,050 USD** | 7.1 | 10.5 | ~3-4 wks | Moderate | Applied-Ag Alternative |
| **4** | **Biosystems Engineering** | Elsevier / IAgrE | Hybrid | **$0 (Subscription)** or $3,770 (OA) | 4.9 | 8.8 | ~4-6 wks | Moderate | Established Engineering |
| **5** | **Plant Phenomics** | AAAS (SPJ) | Gold OA | **$2,500 USD** | 8.2 | 10.6 | ~4-5 wks | High | Image Phenotyping |
| **6** | **Scientific Reports** | Springer Nature | Gold OA | **$2,850 USD** (EUR 2,490) | 3.8 | 7.5 | ~5-7 wks | Low–Moderate | Methodological Rigor |
| **7** | **Crop Protection** | Elsevier | Hybrid | **$0 (Subscription)** or $3,920 (OA) | 2.6 | 4.8 | ~4-6 wks | High | Pathology / Agronomy Focus |
| **8** | **Ecological Informatics** | Elsevier | Hybrid | **$0 (Subscription)** or $3,150 (OA) | 8.0 | 9.8 | ~4-6 wks | Moderate | Computational Ecology / ML |
| **9** | **The Crop Journal** | KeAi / Elsevier / CAAS | Gold OA | **$1,890 USD** | 6.7 | 12.0 | ~4-6 wks | High | Crop Science & Agronomy |
| **10** | **Plant Disease** | APS | Hybrid | **$110–$140/pg** or $2,950 (OA) | 4.4 | 7.0 | ~6-8 wks | Very High | Phytopathology Focus |

*(Supplementary Note: **IEEE Access** [JIF 3.4, Gold OA $1,980] remains an available rapid-turnaround engineering fallback if agricultural venue options are exhausted, whereas **Precision Agriculture** [JIF 7.6] is not recommended due to its strict requirement for spatial GNSS/GIS field variability).*

---

## 3. Detailed Review of Candidate Journals

---

### Rank 1: Computers and Electronics in Agriculture (CEA) — *Elsevier*
* **Scope Fit:** High | **Prestige:** High | **Estimated Submission Risk for Our Paper:** Moderate–High
* **Publication Charges:**
  * **Subscription Route:** **$0 (Free of charge)**
  * **Gold Open Access:** **$3,870 USD** (excl. taxes)
* **Turnaround:** First decision typically in ~3–4 weeks.
* **Why it fits:** It is one of the strongest established journals at the intersection of agricultural technology, computer vision and AI. It closely aligns with the technical scope of the manuscript and has published extensive work on crop leaf classification.
* **Review Challenges & Manuscript Defense:** Reviewers will examine the single-source dataset and observe that EfficientNet-B0 reached 99.1% internal accuracy versus CottonNet's 95.0%.
* **Correct Editorial Framing:** Do not claim that EfficientNet-B0 overfits photographic backgrounds, because the manuscript does not directly prove that mechanism. Instead, state clearly that EfficientNet-B0 achieved 99.1% internal accuracy, but the difference from CottonNet was not statistically significant; therefore, CottonNet should not be presented as superior on accuracy alone. Emphasize that CottonNet’s primary contribution lies in its scratch-trained architecture together with the robustness and shortcut-learning evaluation.

---

### Rank 2: Plant Methods — *Springer Nature / BMC*
* **Scope Fit:** High | **Prestige:** High | **Estimated Submission Risk for Our Paper:** Moderate
* **Publication Charges:**
  * **Gold Open Access (APC):** **$2,890 USD** (EUR 2,390 / GBP 2,090). Commonly covered under university Springer Nature Transformative Agreements.
* **Metrics:** Impact Factor: **5.2** | 5-Year JIF: **5.7** | CiteScore: **8.9**.
* **Why it fits:** *Plant Methods* focuses explicitly on novel tools, reproducible techniques, and methodological pipelines for plant science.
* **Why it is the strongest methodological fallback:** The journal prioritizes clean experimental protocols, duplicate-free split methodology, reject-option calibration, and background-replacement testing over raw dataset size. The audit narrative fits the journal's methodological mission seamlessly.

---

### Rank 3: Smart Agricultural Technology (SAT) — *Elsevier*
* **Scope Fit:** High | **Prestige:** Moderate–High | **Estimated Submission Risk for Our Paper:** Moderate
* **Publication Charges:**
  * **Gold Open Access (APC):** **$2,050 USD** (Waivers available for qualifying low- and middle-income country institutions).
* **Metrics:** Impact Factor: **7.1** | CiteScore: **10.5** | Q1 in Agronomy and Electrical & Electronic Engineering.
* **Why it fits:** Founded as an applied companion to CEA, SAT has rapidly established a strong citation footprint. It specifically targets smart algorithms, edge-oriented sensing, and applied machine learning in farming systems.
* **Why it is the strongest applied alternative:** It maintains a rapid review process, charges a lower APC than CEA's open access route, and is receptive to lightweight, edge-deployable architectures evaluated on targeted diagnostic datasets.

---

### Rank 4: Biosystems Engineering — *Elsevier / IAgrE*
* **Scope Fit:** Moderate–High | **Prestige:** Moderate–High | **Estimated Submission Risk for Our Paper:** Moderate
* **Publication Charges:**
  * **Subscription Route:** **$0 (Free of charge)**
  * **Gold Open Access:** **$3,770 USD**
* **Metrics:** Impact Factor: **4.9** | CiteScore: **8.8** | Q1.
* **Why it fits:** The official journal of EurAgEng, *Biosystems Engineering* has a respected track record in biological imaging and machine vision under unstructured, complex background conditions. It offers a zero-cost subscription route and values engineering rigor.

---

### Rank 5: Plant Phenomics — *AAAS / Science Partner Journal*
* **Scope Fit:** Moderate–High | **Prestige:** High | **Estimated Submission Risk for Our Paper:** High
* **Publication Charges:**
  * **Gold Open Access (APC):** **$2,500 USD**.
* **Metrics:** Impact Factor: **8.2** | CiteScore: **10.6** | Q1.
* **Why it fits:** Published under the AAAS Science Partner program, it is a leading venue for plant phenotyping and image-based crop analysis.
* **Review Challenges:** Reviewers expect deep phenotypic relevance, comprehensive ablation of visual features (such as Grad-CAM heatmaps), and extensive code and data reproducibility.

---

### Rank 6: Scientific Reports — *Springer Nature*
* **Scope Fit:** Moderate | **Prestige:** Moderate | **Estimated Submission Risk for Our Paper:** Low–Moderate
* **Publication Charges:**
  * **Gold Open Access (APC):** **$2,850 USD** (EUR 2,490 / GBP 2,290).
* **Metrics:** Impact Factor: **3.8** | CiteScore: **7.5**.
* **Why it fits:** *Scientific Reports* may be suitable because its emphasis on technical validity and methodological soundness can accommodate studies where robustness limitations and domain shift are important findings.
* **Alignment with CottonNet:** Unlike venues that expect only optimistic accuracy numbers, *Scientific Reports* assesses whether experiments are well-designed and conclusions are supported by the data, making it well-suited for a manuscript presenting shortcut audits and external photograph generalization gaps.

---

### Rank 7: Crop Protection — *Elsevier*
* **Scope Fit:** Moderate | **Prestige:** Moderate | **Estimated Submission Risk for Our Paper:** High
* **Publication Charges:**
  * **Subscription Route:** **$0 (Free of charge)**
  * **Gold Open Access:** **$3,920 USD**
* **Metrics:** Impact Factor: **2.6** | CiteScore: **4.8**.
* **Why the submission risk is elevated:** While cotton pathology matches the subject area, *Crop Protection* is primarily an agronomic journal. Reviewers typically expect disease management recommendations (e.g., spray intervals, fungicide efficacy, yield impact assessment) that fall outside CottonNet's computer vision focus.

---

### Rank 8: Ecological Informatics — *Elsevier*
* **Scope Fit:** Moderate | **Prestige:** Moderate–High | **Estimated Submission Risk for Our Paper:** Moderate
* **Publication Charges:**
  * **Subscription Route:** **$0 (Free of charge)**
  * **Gold Open Access:** **$3,150 USD**
* **Metrics:** Impact Factor: **8.0** | CiteScore: **9.8** | Q1.
* **Why it fits:** Dedicated to computational ecology, environmental data science, and applied machine learning. It frequently publishes research investigating dataset bias, out-of-distribution generalization, and computer vision robustness in biological imagery, with a $0 subscription option.

---

### Rank 9: The Crop Journal — *KeAi / Elsevier / CAAS*
* **Scope Fit:** Moderate | **Prestige:** Moderate–High | **Estimated Submission Risk for Our Paper:** High
* **Publication Charges:**
  * **Gold Open Access (APC):** **$1,890 USD**
* **Metrics:** Impact Factor: **6.7** | CiteScore: **12.0** | Q1 Agronomy & Plant Sciences.
* **Why it was considered & Submission Risk:** Co-published by KeAi, the Crop Science Society of China, and the Institute of Crop Sciences (CAAS), *The Crop Journal* has built a strong reputation in crop genetics, breeding, and physiology. While digital agriculture and high-throughput phenotyping fall within scope, purely diagnostic computer vision models without agronomic trait mapping or field physiological experiments face higher desk-reject risk.

---

### Rank 10: Plant Disease — *American Phytopathological Society (APS)*
* **Scope Fit:** Low–Moderate | **Prestige:** Moderate–High | **Estimated Submission Risk for Our Paper:** Very High
* **Publication Charges:**
  * **Page Charges:** ~$110–$140 per page (Subscription) or $2,950 (Open Access).
* **Metrics:** Impact Factor: **4.4** | CiteScore: **7.0**.
* **Why the submission risk is elevated:** *Plant Disease* is a traditional phytopathological journal that requires pathogen isolation, biological characterization, or molecular (PCR) confirmation. Engineering-centric image classification without wet-lab biological validation is outside the primary scope.

---

## 4. Understanding Publishing Charges & How to Publish for $0

Many researchers assume that publishing in indexed Q1/Q2 journals requires thousands of dollars in author fees. The distinction between publishing models clarifies how to avoid unexpected costs:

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
    Cost: $0 (FREE)        Cost: ~$3,150-$3,870               Cost: ~$1,890 - $2,890
  - Author pays nothing    - Author pays APC                  - Waivers for eligible countries
  - Institutional access   - Open access worldwide            - Transformative agreements
```

### Strategic Recommendations on Publication Costs:
1. **Zero-Grant / Self-Funded Scenario ($0 Cost):**  
   Target **Computers and Electronics in Agriculture (CEA)**, **Biosystems Engineering**, or **Ecological Informatics** and select the **Subscription / Traditional Model ($0)** upon acceptance.
2. **Moderate Grant Budget (~$1,900 – $2,100):**  
   Target **The Crop Journal ($1,890)**, **Smart Agricultural Technology ($2,050)**, or **IEEE Access ($1,980)**.
3. **Institutional Transformative Agreements:**  
   Springer Nature and Elsevier have agreements with hundreds of universities worldwide where APCs for journals such as *Plant Methods* or *Scientific Reports* are covered in full for corresponding authors. Check your university library's agreement status before making financial commitments.

> [!IMPORTANT]
> **Pre-Submission Verification Note:** Article Processing Charges (APCs), Impact Factors, CiteScores, waiver eligibility criteria, and journal publishing policies are subject to periodic updates by publishers. Always recheck the official journal homepage immediately before submitting your manuscript.

---

## 5. Strategic Step-by-Step Submission Roadmap

```mermaid
graph TD
    A["Manuscript Refinement & Framing"] --> B{"Funding Available for APC?"}
    
    B -->|"Prefer $0 / No Grant"| C["Plan A: Computers and Electronics in Agriculture (Subscription $0)"]
    C -->|"If revision/scope issue arises"| D["Plan D1: Biosystems Engineering ($0) OR Ecological Informatics ($0)"]
    
    B -->|"APC Budget Available"| E["Plan B: Smart Agricultural Technology (Gold OA $2,050)"]
    E -->|"If reviewer emphasizes methodology"| F["Plan C: Plant Methods (Gold OA $2,890)"]
    
    D -->|"Technical validity focus"| G["Plan D2: Scientific Reports (Gold OA $2,850)"]
    F -->|"Broad multidisciplinary focus"| G
```

### Recommended Multi-Stage Submission Plan:

* **Plan A (Recommended First Choice):**  
  **Computers and Electronics in Agriculture (CEA)** via the **Subscription Route ($0)**.  
  *Positioning:* One of the strongest established journals at the intersection of agricultural technology, computer vision and AI. Position CottonNet as a compact, scratch-trained architecture coupled with a rigorous shortcut-reliance audit and leak-free validation protocol.
* **Plan B (Strongest Applied-Agriculture Alternative):**  
  **Smart Agricultural Technology (SAT)** ($2,050 APC).  
  *Positioning:* Practical, lightweight edge-oriented neural network for cotton foliar health with systematic out-of-source robustness evaluation.
* **Plan C (Strongest Methodological Fallback):**  
  **Plant Methods** ($2,890 APC).  
  *Positioning:* A reproducible, leak-free evaluation methodology and compact attention-based CNN benchmarking framework for plant pathology image analysis.
* **Plan D (Technical Validity & Data Science Fallbacks):**  
  **Biosystems Engineering** ($0 Subscription), **Scientific Reports** ($2,850 APC), or **Ecological Informatics** ($0 Subscription).  
  *Positioning:* Rigorous empirical quantification of background reliance and domain shifts in deep learning models applied to crop disease imagery.

---

## 6. Pre-Submission Manuscript Strengthening Checklist

Before submitting to any high-impact journal, verify that the following points are accurately and transparently handled in the manuscript:

- [ ] **Frame the Domain Shift Proactively:** Discuss the 47% accuracy on external photographs (out-of-source photographs) in the Abstract and Discussion as an important finding on domain generalization and photographic bias, rather than concealing it.
- [ ] **Clarify the External Dataset Phrasing:** Refer to external test images strictly as **"external photographs"** or **"out-of-source photographs"**, since the dataset origin does not establish that all were field-acquired photographs.
- [ ] **State the Scratch-Training Rationale:** Clarify that training from scratch (7.92M parameters, 3.13 GMACs) verifies true agricultural feature learning and avoids reliance on non-agricultural ImageNet inductive biases.
- [ ] **Correct the EfficientNet Comparison:** State that EfficientNet-B0 achieved 99.1% internal accuracy, but the difference from CottonNet (95.0%) was not statistically significant, so CottonNet should not be presented as superior on accuracy alone. Emphasize that CottonNet’s contribution is its scratch-trained architecture together with the robustness and shortcut-learning evaluation.
- [ ] **Correct the Powdery Mildew Statement:** Clarify that Powdery Mildew was outside the model's five-class label space and was included in the external-photo evaluation, where all five Powdery Mildew photographs were incorrectly classified as Curl Virus, demonstrating a limitation of the current reject mechanism rather than a successful rejection experiment.
- [ ] **Report Inference Latency on Hardware:** Provide measured inference runtime (milliseconds per image) on CPU and GPU hardware to substantiate the lightweight, practical suitability of the 7.92M parameter design.


## **Concerns: https://chatgpt.com/s/t_6ac527b5f9cc8191aa81e01d61ebcbbb**
