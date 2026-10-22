# CottonKavach — Reality Check

_Checked on 23 Oct 2026 against GitHub `main` (`d367ae3`) and the `new-dataset` branch (`53ea08e`)._

This compares what the docs say with what the code does, and lists what is left.

---

## 1. Short answer

| Question | Answer |
|---|---|
| Is the app built? | **Yes.** 16 features, 67 API endpoints, 19 database tables, in English, मराठी and हिंदी. |
| Is CottonNet in the app? | **No.** The app's scan still uses the old ResNet-50 + ResNet-101 healthy/unhealthy pair. CottonNet exists only in the notebooks on the `new-dataset` branch. |
| Is the research core built? | **No.** Kapas Sahayak, the Marathi RAG assistant, has no code yet. The evaluation hasn't been done either. |
| Are the report and paper ready? | **Drafted, not finished.** The blackbook has 23 `[TO FILL]` items and the paper has 8. |

---

## 2. CottonNet — integrated or not?

**Not integrated.**

| | The app (`main`) | CottonNet (`new-dataset` branch) |
|---|---|---|
| Model | ResNet-50 + ResNet-101 (`backend/services/disease_detection.py`) | CottonNet: residual + SE network, 7.92 M parameters, trained from scratch |
| Output | `healthy` / `unhealthy` / `uncertain` (when the two models disagree) | 5 diseases: Bacterial blight, Curl virus, Fusarium wilt, Healthy, Verticillium wilt |
| Input | 224 × 224 | 320 × 320 |
| Rejecting bad photos | Only through model disagreement | Photo-quality check, plus a check that the image looks like the training data (Mahalanobis distance), plus a confidence threshold |
| Weights file | `resnet50_best.pth`, `resnet101_best.pth` (project root, not in git) | `results_v2/final_cottonnet.pt` (33 MB, **in git**) |
| Test accuracy | Not reported in the repo | 95.0 % accuracy, macro-F1 0.948 on 220 test images |

Where the notebooks are:
- `CottonNet_FINAL.ipynb` (training, ablation, evaluation) and `CottonNet_Test_v2.ipynb` (testing on your own photos) are on the **`new-dataset`** branch, not on `main`.
- That branch has **separate git history**: it shares no commits with `main`, so it can't be merged normally. Copy the needed files across instead.
- `best_densenet121_binary.pth` sits in the project root, but nothing in the code uses it.

The docs are honest about this. Blackbook §8.2 says *"The deployed app still uses the binary ResNet-50/101 pair; CottonNet is not yet integrated,"* and §8.3 lists it as future work.

### Integrating it is a small job

`final_cottonnet.pt` already holds everything inference needs: the weights, the class names, `img_size`, the reject settings (`mu`, `prec`, `thr_maha`, `temperature`) and the photo-quality settings. The steps:

1. Copy the `CottonNet` class (notebook cell 9) and the photo-quality and accept/reject logic (cell 22) into a backend service.
2. Return the disease name, or *"please retake the photo"* when the photo is rejected.
3. Store the disease name on the `scans` table, and show it on the result page in all three languages.
4. Optionally keep the ResNet pair as a second opinion.

**Before showing CottonNet's disease names to farmers, remember:**
- On photos from outside the dataset, accuracy drops to **47 %**.
- Background statistics alone reach 86.4 %.
- Unseen backgrounds cost about 12 points.

So keep the reject option switched on, keep the *advisory* wording, and keep the KVK expert queue.

---

## 3. Doc claims checked against the code

| Claim | Where | Check |
|---|---|---|
| 67 REST endpoints | Blackbook abstract | ✅ 67 |
| 19 database tables | Blackbook abstract | ✅ 19 |
| CottonNet results (95.0 %, F1 0.948, MCC 0.937, 7.92 M params, 3.13 GMACs) | Paper, blackbook, journal guide | ✅ Match `results_v2/` |
| Dataset 1,470 images (1,028 / 222 / 220) | Blackbook §5.3, EDA | ✅ Matches `run_info.json` |
| Scan uses two models; disagreement → uncertain | Blackbook §4.6, §7.3 | ✅ Matches the code |
| Installable on a phone with its own icon (TC26) | Blackbook §6.2 | ✅ `manifest.webmanifest`, `sw.js`, icons are in place |
| CottonNet latency 7.3 ms/image | Paper §4.5 | ⚠️ Measured on an **RTX 4090 GPU**. The app runs on **CPU** (`MODEL_DEVICE=cpu`). The CPU and phone numbers are still `[TO FILL]`. |

**Docs that are out of date:**
- `docs/WORK_LEFT.md` (4 Oct):
  - still uses the name *KapasKavach*;
  - lists the phone app (PWA) as not done, though phone install now works;
  - doesn't mention CottonNet, the paper or the blackbook.
- `docs/KapasKavach – Updated Project Plan.md` and the `.docx` still use the old name.

---

## 4. What is left

### A. To submit the project (do first)

- [ ] **Blackbook:** 23 `[TO FILL]` items:
  - names, roll numbers, guide, college, acknowledgements;
  - **17 test cases** whose *actual result* column is empty (TC02–TC26);
  - the plagiarism report and the publication certificate.
- [ ] **Paper:** 8 `[TO FILL]` items:
  - authors and affiliation;
  - the background-swap figure (line 248);
  - the list of 11 refused photos (line 462);
  - **CPU / Android latency** (line 475);
  - data availability, funding, author contributions.
- [ ] Pick a journal. The guide recommends *Computers and Electronics in Agriculture*, which costs $0 on the subscription model.
- [ ] Update `WORK_LEFT.md` and the project plan to the CottonKavach name and current state.

### B. Research core (graded; not started)

- [ ] **Kapas Sahayak**, the Marathi RAG assistant. No code exists yet.
  - Collect ICAR-CICR, PDKV/VNMKV/MPKV, agro-met and PMFBY/MahaDBT documents.
  - Build the search index.
  - Give answers with citations, aware of crop stage and weather.
  - Let it call the app's modules as tools.
  - Voice in and out; send unsure answers to the KVK queue.
- [ ] **Evaluation:**
  - 200–300 Marathi questions with answers checked by an agronomist;
  - compare a plain chatbot, a general crop RAG system and Sahayak;
  - precision, recall and F1 of the scan model on field photos;
  - a user study with 10–20 farmers.
- [ ] **Find a KVK or agronomist contact.** Both the test set and the content review are blocked without one.

### C. Disease model

- [ ] **Integrate CottonNet** into the app (see §2).
- [ ] Treatment advice (module 4), possible once CottonNet names the disease. Only CIB&RC-approved products.
- [ ] Show the Grad-CAM heatmap in the app. It already exists in the notebook.
- [ ] Collect field photos through the expert queue, and add *healthy field*, *powdery mildew* and *not a cotton leaf* classes.
- [ ] Offline model on the phone.

### D. Planned features not built

- [ ] Yield prediction (7), boll quality (8), warehouses (10), CCI hand-off (16).
- [ ] Village outbreak map, seed and pesticide label check, brand-neutral shopping list, WhatsApp voice bulletin.
- [ ] Alerts and reminders as SMS, WhatsApp or phone notifications (now in-app only).
- [ ] Live updates and a moderator screen for the community.

### E. Before real farmers use it

- [ ] **Login tokens (top priority).** Anyone who knows a farmer id can read that farmer's data. There is no token check anywhere in the backend.
- [ ] **Automated tests.** There are none.
- [ ] Alembic migrations and PostgreSQL.
- [ ] Expert review of the advice text, and native-speaker review of the Marathi and Hindi.
- [ ] Permanent HTTPS hosting. The Cloudflare/ngrok links are for demos only.
- [ ] Replace Google News RSS and Open-Meteo before any public launch.

---

## 5. Suggested order

1. **Integrate CottonNet.** Small job, big win: the app and the paper then describe the same model.
2. **Measure CPU latency** while integrating. That fills the paper's line 475.
3. **Run the 17 test cases** and fill in the blackbook results.
4. **Ask for a KVK contact now.** The RAG evaluation can't start without one.
5. **Build Kapas Sahayak**, then run the evaluation.
6. Add login tokens before anyone outside the team uses the app.
