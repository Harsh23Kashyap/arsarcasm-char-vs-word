# IDEAS

## Candidates

1. Character n-grams against word unigrams for sarcasm, with the gain split by dialect group (dialectal against MSA). Cheap, CPU only, uses the released split.
2. Source shortcut test: train on SemEval tweets only and test on ASTD tweets only (and the reverse) to see how much of the sarcastic F1 survives a change of source corpus. Uses the `source` column.
3. Sentiment as a cue: add the reannotated sentiment label as an input feature and measure the sarcastic F1 gain, as an upper bound on what a joint sentiment and sarcasm model could get from the 88% negative share. Needs gold labels at test time, so it is a diagnostic only.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the ArSarcasm paper itself (Abu-Farha and Magdy, OSACT 2020, https://aclanthology.org/2020.osact-1.5.pdf), whose only detection result is the word-embedding BiLSTM of Table 8. Its later extension and shared task (ArSarcasm-v2, WANLP 2021) were noted at stage 3 but not read, so any overlap with candidate 1 there is unknown.

## Chosen hypothesis

Candidate 1. Mechanism: dialectal tweets carry more spelling variation than MSA tweets, so a word unigram vocabulary leaves a larger share of their test tokens unseen in training; character 2 to 5 grams recover shared subword pieces of those unseen words. Prediction: (a) character n-grams raise sarcastic-class F1 over word unigrams on the test split; (b) the mechanism check: the share of test word tokens not seen in training is higher for dialectal than for MSA tweets, and the F1 gain is larger for the dialectal group. Outcomes that can be told apart: gain with (b) holding supports the mechanism; gain with no dialect difference means the gain comes from something other than spelling variation; no gain or a loss refutes (a).
