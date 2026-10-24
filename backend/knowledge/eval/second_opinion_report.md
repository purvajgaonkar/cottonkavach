# Second-opinion evaluation

Run on 2026-10-24.

## Field evaluation: scans labelled by a KVK expert

No cases yet.

## Semi-synthetic benchmark: 22 outside photos + simulated farmer

Cases: 23

| Measure | Result |
|---|---|
| Photo only (CottonNet) correct | 8/23 (35%) |
| Description only correct | 23/23 (100%) |
| Photo and description agree | 8/23 — of these correct: 8/8 |
| Wrong photo answers caught (sent to expert) | 15/15 |
| Right photo answers confirmed without expert | 7/8 |
| Wrong answer given to the farmer without an expert | 0/23 |

Verdicts: agree 8, photo_blind 5, partial 4, disagree 3, photo_only 3

Description alone, before any follow-up question: 23/23 correct.

## Same, with a farmer who answers 20% of questions wrongly (5 runs)

Cases: 115

| Measure | Result |
|---|---|
| Photo only (CottonNet) correct | 40/115 (35%) |
| Description only correct | 102/115 (89%) |
| Photo and description agree | 41/115 — of these correct: 40/41 |
| Wrong photo answers caught (sent to expert) | 75/75 |
| Right photo answers confirmed without expert | 35/40 |
| Wrong answer given to the farmer without an expert | 0/115 |

Verdicts: agree 41, photo_blind 36, partial 20, disagree 16, photo_only 2

| True problem | Photos | Photo correct | Verdicts |
|---|---|---|---|
| bacterial_blight | 6 | 4 | agree 4, partial 2 |
| curl_virus | 4 | 4 | agree 4 |
| fusarium_wilt | 3 | 0 | disagree 2, partial 1 |
| healthy | 3 | 0 | photo_only 3 |
| verticillium_wilt | 2 | 0 | disagree 1, partial 1 |
| grey_mildew | 5 | 0 | photo_blind 5 |

Details: second_opinion_benchmark_2026-10-24.csv
