# BASELINE_FIDELITY

Written 2026-12-06 before the baseline ran. The Verdict section is filled after the run.

## Reported

Table 8 (Section 6, page 7): BiLSTM over Mazajak embeddings, 80/20 split, sarcastic class only: precision 0.62, recall 0.38, F1 0.46. No non-sarcastic score, seeds or epoch count are given. The authors release no outputs, logs or checkpoints, so a released-output replay is not possible.

## Ours

- Model: TF-IDF word unigrams (scikit-learn TfidfVectorizer, default token pattern, sublinear tf) plus LogisticRegression (C=1.0, liblinear, no class weighting). Not the paper's BiLSTM; Mazajak embeddings are not a pip package.
- Data: development slice only. The released ArSarcasm_train.csv (8,437 tweets) is split 80/20, stratified on the sarcasm label, seed 0, into 6,749 training and 1,688 development tweets. The released test CSV is not touched by any model at this stage.
- Text: the raw tweet field, with no Arabic normalisation.

## Tolerance

Stated before running. The stand-in is a different model, so the check is the reported ordering, not the exact number:
1. Sarcastic recall below sarcastic precision (paper: 0.38 against 0.62).
2. Sarcastic F1 below non-sarcastic F1.
3. Sarcastic F1 within 0.15 of 0.46, that is in [0.31, 0.61].
All three hold: within tolerance. Any one fails: discrepancy, recorded here with the decision.

## Verdict

Run 2026-12-06 on the development slice (6,749 train, 1,688 development, 267 sarcastic). Outputs: results/baseline-dev.json and results/baseline-dev-balanced.json, receipts beside them. Status: actual local execution, development slice only.

| Setting | Sarc. precision | Sarc. recall | Sarc. F1 | Non-sarc. F1 | Criteria met |
|---|---|---|---|---|---|
| Paper, BiLSTM (Table 8) | 0.62 | 0.38 | 0.46 | not reported | |
| Word TF-IDF + LR, no class weighting | 0.667 | 0.052 | 0.097 | 0.916 | 1, 2 (3 fails) |
| Word TF-IDF + LR, balanced class weights | 0.388 | 0.588 | 0.467 | 0.868 | 2, 3 (1 fails) |

Discrepancy: neither stand-in setting meets all three criteria. Without class weighting the model flags 21 of 1,688 tweets as sarcastic and recall is 14 of 267 (0.052), so the F1 is far below the paper. With balanced weights the F1 (0.467) is within 0.01 of the paper but precision and recall swap order. Decision: the study uses balanced weights for both arms. The primary endpoint is sarcastic F1, and at 14 true positives the unweighted design cannot resolve a difference (see the power check in PROTOCOL.md). The paper's precision above recall ordering is not reproduced by this stand-in and no claim about it is made.
