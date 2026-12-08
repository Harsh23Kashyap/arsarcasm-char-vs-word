# CLAIMS

Every sentence and number for the site or email. Evidence paths are relative to this folder; display values are listed in claims.json.

## C1

On the released ArSarcasm test file (2,110 tweets, 345 sarcastic), character 2 to 5 gram TF-IDF with logistic regression reached sarcastic F1 0.512, against 0.475 for a word unigram control with the same classifier and training data.

Label: actual local execution. Evidence: results/evaluation/primary.json#/n_test, results/evaluation/primary.json#/n_test_sarcastic, results/evaluation/primary.json#/arms/char/sarcastic_f1, results/evaluation/primary.json#/arms/word/sarcastic_f1.

## C2

The char minus word difference is +0.037, 95% paired bootstrap interval [0.003, 0.070] over 2,000 resamples, which meets the sealed target of at least +0.02 with the lower end above 0.

Label: locally frozen. Evidence: results/evaluation/primary.json#/primary/char_minus_word_sarcastic_f1, results/evaluation/primary.json#/primary/ci95, PROTOCOL.md, results/freeze.json.

## C3

The two models disagree on 264 of 2,110 test tweets (133 where only the char model is right, 131 where only the word model is right), above the floor of 30.

Label: actual local execution. Evidence: results/evaluation-amend1/discordant.json#/discordant, results/evaluation-amend1/discordant.json#/char_right_word_wrong, results/evaluation-amend1/discordant.json#/word_right_char_wrong, results/evaluation-amend1/discordant.json#/floor, AMENDMENT-1.md.

## C4

Sarcastic recall rose from 200 of 345 (0.580) to 231 of 345 (0.670); precision moved from 200 of 497 (0.402) to 231 of 557 (0.415); non-sarcastic F1 fell from 0.869 to 0.867.

Label: actual local execution. Evidence: results/evaluation/primary.json#/arms/word/sarcastic_recall, results/evaluation/primary.json#/arms/char/sarcastic_recall, results/evaluation/primary.json#/arms/word/sarcastic_precision, results/evaluation/primary.json#/arms/char/sarcastic_precision, results/evaluation/primary.json#/arms/word/non_sarcastic_f1, results/evaluation/primary.json#/arms/char/non_sarcastic_f1.

## C5

Unseen word token share is 0.248 in 700 dialectal tweets and 0.221 in 1,410 MSA tweets; the gain is 0.041 [-0.000, 0.081] dialectal and 0.037 [-0.021, 0.092] MSA, so the intervals overlap almost fully and the dialect effect is not shown.

Label: actual local execution. Evidence: results/evaluation/primary.json#/groups/dialectal, results/evaluation/primary.json#/groups/msa.

## C6

An independent validator passed 43 of 43 checks and rejected 8 of 8 planted corruptions; a clean rerun matched 32 of 32 fields within 1e-9.

Label: separately implemented local validation. Evidence: results/primary-validation.json, results/rerun.json.

## C7

The paper's BiLSTM (Table 8: sarcastic precision 0.62, recall 0.38, F1 0.46) was not reproduced; a balanced word TF-IDF stand-in on a 1,688 tweet development slice (267 sarcastic) reached F1 0.467 with recall 0.588 above precision 0.388, and the unweighted version found 14 of 267 (F1 0.097).

Label: actual local execution. Evidence: BASELINE_FIDELITY.md, results/baseline-dev.json, results/baseline-dev-balanced.json.

## C8

At 2,110 tweets the detectable difference is about 0.046 F1 at 80% power, so the observed +0.037 is below it and the lower end of the interval is close to 0.

Label: locally frozen. Evidence: PROTOCOL.md, results/evaluation/primary.json#/primary/bootstrap_sd.
