# CottonKavach Blackbook — Review Before Submission

_Reviewed on 24 Oct 2026. Sources: `CottonKavach_BlackBook.pdf` (90 pages), the project plan (`docs/KapasKavach – Updated Project Plan.md`, 3 Oct 2026), `docs/realitychk.md`, and the code on `main` (`5aa63ca`)._

---

## 1. Verdict

| Question | Answer |
|---|---|
| Is the blackbook good enough to submit? | **Almost.** It is well structured (10 chapters, 56 references, real results, honest limitations). About 11 `[TO FILL]` items and a few fixes are left (see §5). |
| Does it match the code? | **Yes, mostly.** I checked these against the code and they match: 67 API endpoints, 19 tables, 26 pages, the 62-day calendar limit, posts hidden after 3 reports, the CottonNet figures and the region rule. **One exception:** the 47 "verification checks" in Chapter 8 point to scripts that are **not in the repository or on this laptop** (see §3.1). |
| Are we on track with what we planned? | **The app is on track; the research part changed direction.** The plan (3 Oct) made **Kapas Sahayak, the Marathi RAG assistant**, the graded research contribution. The blackbook presents the **CottonNet shortcut audit** as the research and moves Kapas Sahayak to future work. That is a reasonable change, but **the guide has to approve it** before submission. |
| Biggest risk at the viva | (1) "What accuracy does the model *in your app* have?" The report has no number. (2) "Why is CottonNet not in the app?" (3) "Show us the test scripts." |

---

## 2. Plan vs. what the blackbook delivers

### 2.1 The 16 modules + Kapas Sahayak

| # | Module (plan) | Planned priority | Status in blackbook / code |
|---|---|---|---|
| New | **Kapas Sahayak (Marathi RAG)** | **MVP – research core** | ❌ Not built. Only in Future Scope §10.3. |
| 1 | Farmer and farm profiling | MVP | ✅ Done |
| 2 | AI crop health analysis | MVP | ⚠️ Partly done. The app gives **binary** healthy/unhealthy (ResNet-50 + ResNet-101). The 5-class CottonNet lives on the `new-dataset` branch only. |
| 3 | Growth stage | MVP | ✅ Done |
| 4 | Recommendation engine (treatments) | MVP | ❌ Deliberately withheld; the report gives a good reason (§7.10). |
| 5 | Weather intelligence | MVP | ✅ Done, using Open-Meteo instead of IMD/MahaVedh (the report says why). |
| 6 | Pest early warning | Research extension | ✅ Done, rule-based against ICAR ETLs |
| 7 | Yield prediction | Later | ❌ Not built (future scope) |
| 8 | Boll health / quality | Later | ❌ Not built (future scope) |
| 9 | Market intelligence | Later | ✅ Done, more than planned (signal and alerts) |
| 10 | Warehouse and storage | Later | ❌ Not built; **not mentioned in Future Scope** |
| 11 | Scheme advisor + PMFBY | Later | ✅ Done |
| 12 | Multilingual and voice | MVP | ✅ Voice input in 3 languages. ❌ Voice output and Varhadi not done (the report says so). |
| 13 | Farm activity log | Later | ✅ Done |
| 14 | Farm finance and profit | Later | ✅ Done |
| 15 | Explainable AI | MVP | ✅ Reasons are shown for pests, prices and weather. Grad-CAM exists in the notebook but **not in the app**. |
| 16 | Post-harvest / CCI hand-off | Later | ❌ Not built |
| USP | Price alerts | Low | ✅ Done (in-app only) |
| USP | WhatsApp voice bulletin | Low | ❌ Not built |

**Summary:**
- 10 of the 16 modules are fully done. 3 are partly done: 2, 12 and 15.
- 3 of the "Later" modules (7, 8, 16) are listed as future work. Module 10 is missing from that list.
- The planned research core (RAG) is **not done**. It has been replaced by the CottonNet study.

### 2.2 Plan's evaluation plan vs. the blackbook

| Planned evaluation step | Status |
|---|---|
| 200–300 Marathi questions checked by an agronomist | ❌ Not started (needs the RAG system and a KVK contact) |
| Compare a plain LLM, a general-crop RAG system and KapasKavach | ❌ Not started |
| Photo model precision, recall and F1 **on Maharashtra field images** | ⚠️ Only on a single-source dataset, plus 17 outside photos with labels taken from file names. There are no field images from Maharashtra. |
| User study with 10–20 farmers | ❌ Not done (future scope) |
| Related work covers MahaVISTAAR, Farmer.Chat, CottonAce and Plantix | ✅ Done (Table 2.1) |

### 2.3 Open decisions in the plan (Q2–Q9)

| Decision | What the blackbook did |
|---|---|
| Q2: RAG as the voice front door | Not built |
| Q4: Android app + WhatsApp bot | Built as a **PWA web app** (the plan allowed this for the prototype). No WhatsApp bot. |
| Q5: Vidarbha pilot | The demo farmer is in Yavatmal. No pilot was run. |
| Q7: Research contribution | **Changed** to the CottonNet shortcut audit. Get the guide's approval. |
| Q9: KVK or agronomist contact | **Still none.** This blocks the field test set, the content review and the acknowledgement. |

---

## 3. Odd points: fix before printing

### 3.1 Serious (an examiner can catch these)

1. **The verification scripts don't exist.**
   - Chapter 8 and Appendix E say `scripts/verify_services.py` and `scripts/verify_api.py` were run on commit `d367ae3` and passed 47 of 47 checks.
   - Neither file is in the repo, on any branch, or anywhere on this laptop.
   - Appendix E itself says "[TO FILL: commit them to tests/]".
   - **Fix:** write and commit the two scripts, run them, and paste the real output. Otherwise remove the "47 checks passing" claim from the Abstract, §1.7, Ch. 8 and §10.1. *(I can write and run these — about an hour.)*
2. **No accuracy for the model the app actually uses.**
   - §4 and §9.3.2 say the training data and metrics of the ResNet-50/101 pair "are not in the repository".
   - But `resnet50_best.pth` and `resnet101_best.pth` **are on this laptop**, in the project root.
   - **Fix:** run both on the CottonNet test set (220 images; healthy vs. the other four classes = unhealthy) and add a small table: accuracy, precision, recall, F1, and the agreement or uncertain rate. *(Can be done today.)*
   - `best_densenet121_binary.pth` is also in the root and is never used or mentioned. Either explain it or remove it.
3. **The dataset's origin and licence are unknown** (§4.1 `[TO FILL]`).
   - A report that cannot name its dataset's source will fail a plagiarism or integrity review.
   - Find where `Original_Annotated_Dataset` came from (Kaggle / Mendeley / Roboflow link, author, licence) and cite it in the references.
4. **The research contribution changed without saying so.**
   - The project plan and earlier reviews promised the Marathi RAG.
   - Add one honest paragraph to §1.6 or §1.5: "the planned RAG assistant was moved to future work because no KVK contact was available to build its evaluation set; the research effort was put into a rigorous audit of the disease model instead". Do this **after** the guide agrees.
5. **The EfficientNet-B0 99.1 % and the ablation result (55 % → 88 %)** come from a notebook that is not in the repo. The report already says it does not rely on them.
   - Either re-run them, or remove these numbers completely.
   - Leaving them in invites the question "where is this run?"

### 3.2 Smaller inconsistencies

| Where | Problem | Fix |
|---|---|---|
| Title page vs. Certificate | Title page: "Bachelor of Technology in Computer Engineering". Certificate: "Undergraduate in 'Computer Engineering'". | Use the exact degree wording from the department template on both pages. |
| Declaration (p. III) | "I declare… my ideas", but there are four authors | Change to "We declare… our ideas", unless the template insists on "I". |
| Acknowledgement | Thanks lab staff for a "GPU workstation" (an RTX 4090) | Check this is true. If the GPU was someone's own machine or a cloud service, say that instead. Also fill or delete the KVK `[TO FILL]`. |
| Appendices, first line | "Appendix text is set in Times New Roman 10 pt as required by the report guidelines." | Delete. This is a note to the writer, not report content. |
| §1.7 / §10.1 "16 farmer-facing features" | Readers will confuse this with the plan's 16 modules, and only 10 of those are fully built | Write "16 screens/features (listed in Table 3.1)", or list them, so nobody counts modules. |
| §4.2 vs. §7.5.1 | The statistics-only random forest gets 89.3 % (EDA: 6 classes, 8 features) and also 86.4 % (5 classes, 13 features) | Add one sentence saying these are two different set-ups. |
| §6.2 repository tree | Shows `scripts/` content under Ch. 8, but `scripts/` and `tests/` do not exist | Fix together with point 3.1-1. |
| §6.5 | "No production deployment is documented" | Fine for a prototype. If a Cloudflare/ngrok demo link is used at the viva, mention it. |
| Fig. 6.5 "More" menu | Shows features marked "Soon" | Fine, but be ready to explain them at the viva. |
| References [11], [12] | Recent papers (2025, 2026) | Open every DOI once to confirm it resolves and the author names and volume are correct. |
| Title | The PDF uses the old title. A new "Empowering… Agentic, Edge-Ready" title was being considered. | Agentic and edge features are **not built** (see §4). If the title changes, update the title page, both certificate pages and the abstract, and check that the department allows a change of the registered title. |

---

## 4. What is missing (examiners usually look for these)

Check your department's blackbook template. These are common requirements, and they are **not** in the PDF:

- [ ] **Project timeline / Gantt chart** (Jul–Apr), with the semester-wise split of the work.
- [ ] **Team contribution table**: who did the frontend, backend, CottonNet and report.
- [ ] **Cost estimate** (hardware, SMS OTP, hosting). Feasibility §3.5 mentions cost but has no table.
- [ ] **Risk analysis** (data, model, privacy, API changes): short table.
- [ ] **Mapping to SDGs / POs / PSOs**, if the college asks for it (SDG 2 Zero Hunger, SDG 8, SDG 12).
- [ ] **Plagiarism report** (Appendix F, `[TO FILL]`).
- [ ] **Paper submission proof** (Appendix G, `[TO FILL]`). Many colleges require at least a submission acknowledgement.
- [ ] **UI test cases TC10–TC14** (camera scan, GPS photo, spoken complaint, voice command, add to home screen). All marked "Not executed".
  - These can be done in an afternoon with a phone over an HTTPS tunnel (ngrok / Cloudflare), using the model files on the laptop.
- [ ] **CPU latency** of CottonNet (§7.8 `[TO FILL]`). Run it on the laptop CPU; it takes 5 minutes.
- [ ] **A user-feedback paragraph**, even an informal one: show the app to 3–5 farmers or relatives from farming families. Note who they were, what they liked and what confused them.

---

## 5. All `[TO FILL]` items left in the PDF

| # | Location | Item | Who / how |
|---|---|---|---|
| 1 | Acknowledgement | KVK experts / farmers consulted | Team; or delete the sentence |
| 2 | §4.1 | Dataset origin and licence | Team: **must do** |
| 3 | §7.8 Table 7.10 | CPU / phone latency | Claude can measure the CPU latency now |
| 4–8 | Table 8.4 TC10–TC14 | Phone tests | Team with a phone; Claude can set up the tunnel |
| 9 | Appendix E | Commit the verification scripts | Claude can write, run and commit them |
| 10 | Appendix F | Plagiarism report | Institute |
| 11 | Appendix G | Paper submission / certificate | Team, after submitting `docs/research_paper.md` |

---

## 6. What can still be added (if time allows)

Ranked by value for effort:

| Priority | Item | Effort | Why it helps |
|---|---|---|---|
| 1 | **Integrate CottonNet into the app** (5 diseases + "please retake the photo") | ~1 day | Then the app and Chapter 7 describe the same model. This removes the biggest viva question. `final_cottonnet.pt` already holds the weights and the reject settings. |
| 2 | **Evaluate the ResNet pair** on the 220 test images | 1–2 h | Gives the deployed model a number (§3.1-2). |
| 3 | **Commit and run the verification scripts** under `tests/` | ~1 h | Makes Chapter 8 true and reproducible. |
| 4 | **Session tokens** for the API | ~½ day | The report calls this the top priority (§9.3.3, §10.2). Doing it turns a limitation into a feature. |
| 5 | **Show the Grad-CAM heatmap** on the scan result page | ~½ day | Backs module 15 (Explainable AI) visually. Good for the demo. |
| 6 | **Edge export** (CottonNet → ONNX/TFLite) + CPU latency | ~½ day | Fills §7.8. It is also the only honest way to use "edge-ready" in the title. |
| 7 | **Minimal Kapas Sahayak prototype** (RAG over 5–10 CICR/PDKV PDFs, Marathi Q&A with citations) | 2–3 days | Brings back the planned research core and supports the word "agentic". Without the 200–300 question evaluation it stays a demo, not a result. |

---

## 7. Current status of the project (24 Oct 2026)

| Area | Status |
|---|---|
| **App** (React + FastAPI) | ✅ Working. 26 pages, 67 endpoints, 19 tables, EN/MR/HI, PWA install, CottonKavach logo, 17 screenshots in `screenshots/`. |
| **Disease model in the app** | ⚠️ Binary ResNet-50 + ResNet-101. The weights are on the laptop, not in git. No reported accuracy. |
| **CottonNet** (research model) | ✅ Trained and fully audited (`new-dataset` branch): 95.0 % test accuracy, macro-F1 0.948, 47 % on outside photos. ❌ Not in the app. |
| **Kapas Sahayak** (RAG) | ❌ No code |
| **Tests** | ⚠️ Chapter 8 describes 47 automated checks, but the scripts are not in the repo. No `tests/` folder. |
| **Security** | ⚠️ PIN/OTP hashing done. **No session tokens**: API calls are keyed only by the farmer id. |
| **Blackbook** | ⚠️ 90 pages, about 11 `[TO FILL]` items plus the fixes in §3. |
| **Research paper** (`docs/research_paper.md`) | ⚠️ Draft with 8 `[TO FILL]` items. Not submitted, and Appendix G needs proof of submission. |
| **Repo** | `main` is up to date with GitHub. `new-dataset` has separate history (copy files across; don't merge). The blackbook PDF is not committed. |
| **Servers** | Stopped (they were shut down because the laptop was low on memory). Restart when needed. |

### Suggested order for the next few days

1. Ask the guide to approve the research change (RAG → CottonNet audit) and the final title.
2. Find the dataset source and licence.
3. Write and run the verification scripts; evaluate the ResNet pair; measure CPU latency. *(Claude can do this.)*
4. Run TC10–TC14 on a phone.
5. Integrate CottonNet into the app, then update §1.5, §7.10 and §9.3.2.
6. Add the Gantt chart, the contribution table and the cost table; get the plagiarism report.
7. Submit the paper so that Appendix G has proof of submission.
8. Re-export the PDF.
