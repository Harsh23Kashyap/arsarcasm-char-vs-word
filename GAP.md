# GAP

## Demonstrated

The paper reannotates 10,547 Arabic tweets (8,075 from SemEval 2017 Task 4-A, 2,472 from ASTD) for sarcasm, sentiment and dialect through crowdsourcing with at least 3 annotators per tweet. It shows that 1,682 of 10,547 tweets (16%) are sarcastic, that the sarcasm rate differs by dialect (Egyptian 799 of 2,383, 34%; MSA 631 of 7,062, 9%), that 1,480 of 1,682 sarcastic tweets (88%) carry negative sentiment, and that sentiment labels shift on reannotation (1,257 of 2,558 originally positive tweets stay positive, 49%). Its baseline is a BiLSTM over Mazajak embeddings on an 80/20 split, reported only for the sarcastic class: precision 0.62, recall 0.38, F1 0.46 (Table 8). Assumptions: sarcasm is binary and decided from the text alone; the crowd majority is the truth.

## Reproducible here

- The annotation statistics: done at stage 3 by a standard library recount of the released CSVs (commit 62a114b), which matched every Table 3 cell and the Figure 2 and 3 counts.
- The baseline ordering: not with the paper's model. No code was released, and the Mazajak embeddings are not a pip package. A TF-IDF plus logistic regression stand-in on the released train split runs on a laptop CPU in seconds, so the qualitative result (sarcastic recall well below precision, sarcastic F1 well below non-sarcastic F1) can be checked, not the exact 0.46.

## Weakness

- The baseline reports one split, one run, no seeds, no epochs and no per-dialect breakdown, although the paper's own statistics show a 3.7-fold spread in sarcasm rate between Egyptian (34%) and MSA (9%) tweets.
- Mazajak embeddings are word level. Dialectal Arabic has spelling variation (letter elongation, alternative spellings of the same word), which a word-level vocabulary splits into separate rare tokens. The paper does not test whether a representation below the word helps, nor whether any gain depends on dialect.
- The authors name the 32 Maghrebi tweets as too few to read; any per-dialect claim must pool or skip that group.

## Prior work

- Not searched (quick depth). The closest work met in the reading is the authors' own pointer to context features for English sarcasm (Oprea and Magdy, 2019a, cited in Section 6). Character n-gram features for Arabic dialect text are a common baseline in general; whether they were reported on this dataset with a per-dialect split is not checked here and stays an open question.

## Outcomes

- Useful: character n-grams raise sarcastic-class F1 over word unigrams on the released test split with a 95% paired bootstrap interval above zero, and the gain is larger on dialectal tweets than on MSA tweets.
- Tie: the interval for the overall difference lies inside plus or minus 0.02 F1.
- Failure: character n-grams lower sarcastic F1, or the interval is wide and spans both signs (inconclusive).
