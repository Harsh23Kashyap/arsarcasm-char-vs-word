# Findings

## Primary result

On the released ArSarcasm test file (2,110 tweets, 345 sarcastic), a character 2 to 5 gram TF-IDF model with logistic regression reached sarcastic F1 0.512. The word unigram control, with the same classifier, class weights and 8,437 training tweets, reached 0.475. The difference is +0.037, with a 95% paired bootstrap interval of [0.003, 0.070] over 2,000 resamples. The sealed target was at least +0.02 with the lower end above 0, so it was met. The two models disagree on 264 of 2,110 tweets (133 where only the char model is right, 131 where only the word model is right), above the floor of 30, so the outcome under the sealed plan is support. Label: actual local execution, locally frozen.

| Arm | Sarcastic precision | Sarcastic recall | Sarcastic F1 | Non-sarcastic F1 |
|---|---|---|---|---|
| Word unigrams (control) | 200 of 497 (0.402) | 200 of 345 (0.580) | 0.475 | 0.869 |
| Char 2 to 5 grams | 231 of 557 (0.415) | 231 of 345 (0.670) | 0.512 | 0.867 |

Most of the gain comes from recall: the char model finds 31 more of the 345 sarcastic tweets while flagging 60 more tweets overall. Non-sarcastic F1 falls by 0.002.

## Mechanism check

The idea was that character pieces help most where word tokens are unseen in training, which should be dialectal tweets. The dialectal share of test word tokens unseen in training is 0.248 (700 tweets), against 0.221 for MSA (1,410 tweets). The char minus word gain is 0.041 [-0.000, 0.081] for dialectal tweets and 0.037 [-0.021, 0.092] for MSA. Both directions match the sealed rule, but the gap in gain is 0.004 and the two intervals overlap almost fully, so this check is descriptive and does not show that the gain depends on dialect.

## Checks on the result

- An independent validator (validate/validate_primary.py, no imports from the run code) refit both arms and recomputed every number: 43 of 43 checks pass, and 8 of 8 planted corruptions were rejected. Label: separately implemented local validation.
- A clean rerun reproduced 32 of 32 fields within 1e-9. Label: clean rerun.

## What failed or changed

- The paper's model was not reproduced. Table 8 reports a BiLSTM over Mazajak embeddings at sarcastic precision 0.62, recall 0.38, F1 0.46. On a development slice of the train file (1,688 tweets, 267 sarcastic), the unweighted word model found 14 of 267 sarcastic tweets (F1 0.097). With balanced class weights it reached F1 0.467, close to 0.46, but recall came out above precision (0.588 against 0.388), the reverse of the paper. Both arms use balanced weights, chosen before the seal. This is a difference in setup, not a test of the paper's model.
- The sealed runner did not write the disagreement count needed for the floor. AMENDMENT-1 added a separate script in a new run directory; it changes no sealed number.

## Limits

- Both arms are linear TF-IDF stand-ins. Nothing here says how character features compare with the paper's BiLSTM.
- The detectable difference at 2,110 tweets is about 0.046 F1 at 80% power; the observed +0.037 is below that, and the lower end of the interval (0.003) is close to 0.
- One split, one classifier setting, no tuning. User ids are not released, so tweets by the same author cannot be grouped in the bootstrap.
- Raw text with no Arabic normalisation; a normalised word model might close part of the gap.

## Unrun

- The paper's BiLSTM over Mazajak embeddings (no released code; the embeddings are not a pip package).
- A novelty search for character n-gram results on ArSarcasm or ArSarcasm-v2.
- Any test on ArSarcasm-v2 or with Arabic normalisation.
