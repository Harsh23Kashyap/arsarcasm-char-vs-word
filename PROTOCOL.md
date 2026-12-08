# PROTOCOL

## Status at registration

UNRUN; locally frozen on 2026-12-06. The seal (results/freeze.json) covers this file, src/arsarcasm.py, scripts/run_evaluation.py, scripts/baseline_dev.py, tests/test_arsarcasm.py, environment/pyproject.toml and environment/uv.lock. Only development-slice runs on the train file happened before the seal (results/exposure-ledger.md).

## Question

On the released ArSarcasm test split, do character n-gram features detect sarcasm better than word unigram features, and is any gain larger for dialectal tweets than for MSA tweets?

## Hypothesis

Character 2 to 5 grams raise sarcastic-class F1 over word unigrams because they share subword pieces across spelling variants that a word vocabulary treats as unseen tokens. If that is the mechanism, the gain is larger for dialectal tweets, whose test tokens are more often unseen in training.

## Data

ArSarcasm, commit 62a114b6082e8ef652203605078de4bb16630380, MIT License. Train: ArSarcasm_train.csv, 8,437 tweets, 1,337 sarcastic. Test: ArSarcasm_test.csv, 2,110 tweets. sha256 of both files in FEASIBILITY.md; the runner checks them. Raw tweet text, no normalisation.

## Evaluation cohort

Rule fixed now: every row of the released ArSarcasm_test.csv (2,110 tweets), no exclusions. Development slice used before the seal: a stratified 80/20 split of the train file (seed 0), 1,688 development tweets, 267 sarcastic. The power check on that slice puts the smallest cohort that meets the precision floor (95% interval half-width at most 0.05 F1 for the primary difference) at 857 tweets. The full 2,110 is used instead of an 857-tweet subsample for two reasons: the released split is the paper's own evaluation unit, so no extra sampling rule or seed is needed, and the mechanism check splits the cohort into dialectal (about 700 by the Table 3 counts) and MSA (1,410) groups, which an 857 subsample would cut to roughly 285 and 570.

## Methods

Both arms: scikit-learn TfidfVectorizer with sublinear tf, then LogisticRegression (C=1.0, liblinear, class_weight balanced), trained on all 8,437 train tweets and scored once on the test file.
- Control arm: word unigrams, default token pattern.
- Treatment arm: char_wb 2 to 5 grams, min_df 2.
Balanced class weights were chosen before the seal because the unweighted word model reached sarcastic recall 14 of 267 on the development slice (BASELINE_FIDELITY.md).

Mechanism check (one): for each dialect group (dialectal = egypt, gulf, levant, magreb; MSA = msa), the share of test word tokens unseen in the train vocabulary, and the char minus word sarcastic F1 gain with a 95% paired bootstrap interval.

## Control

The word unigram TF-IDF model with the same classifier, weights and training data. It is the closest available stand-in for the paper's word-embedding baseline and is equally informed: same text, same labels, no extra features.

## Primary endpoint

Sarcastic-class F1 of the char arm minus that of the word arm on the 2,110 test tweets. Numerical target: observed difference at least +0.02 with the lower end of the 95% paired bootstrap interval above 0.

## Analysis plan

- Independent unit: the tweet. No clustering is applied; user ids are not released, so tweets by the same author cannot be grouped (stated limitation).
- Interval: paired bootstrap over tweets, 2,000 resamples, seed 0, percentile 2.5 and 97.5.
- Minimum detectable effect: the development bootstrap SD of the difference was 0.0182 at 1,688 tweets, projected to 0.0163 at 2,110. At two-sided alpha 0.05 and 80% power the detectable difference is about 2.8 times that, 0.046 F1. Smaller true gains may be missed.
- Discordant-pair floor: at least 30 test tweets on which the two arms predict differently; below that the result is inconclusive.
- Equivalence margin for a tie: the whole interval inside plus or minus 0.02 F1.
- Outcomes: support if the target is met; tie if inside the margin; refuted if the upper end of the interval is below 0; inconclusive otherwise.
- Mechanism: supported only if the dialectal OOV share exceeds the MSA share and the dialectal gain exceeds the MSA gain. The group gain intervals are reported but the group comparison is descriptive: the development slice showed a small OOV gap (0.266 dialectal against 0.243 MSA), so a clear group difference is not expected to be resolvable.
- Seeds: liblinear is deterministic; the only random seed is the bootstrap seed 0.

## Secondary measures

Sarcastic precision and recall and non-sarcastic F1 for both arms; per-group sarcastic count and size.

## Costs

Seconds of laptop CPU, no network, no GPU, no paid service.

## Rerun tolerance

The pipeline is deterministic. A clean rerun must reproduce every number in results/evaluation/primary.json exactly (absolute difference below 1e-9).

## Failure handling

If the seal check or an input hash fails, the runner stops and writes nothing. If results/evaluation/primary.json exists, the runner refuses to run. A failed run keeps its directory and logs; any change to code or plan is written as AMENDMENT-<n>.md with a new run directory.

## Validation scope

Validated: the metric, bootstrap, OOV and group functions on synthetic inputs, and the seal and overwrite refusals (tests/test_arsarcasm.py, 10 tests). Not validated: equivalence of either arm to the paper's BiLSTM.

## Unrun

- The sealed evaluation: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_evaluation.py`
- The paper's BiLSTM over Mazajak embeddings (no released code; embeddings not on pip).
- Novelty search for character n-gram results on ArSarcasm or ArSarcasm-v2 (quick depth).
