# SELECTION

Quick depth (Harsh, 1 Dec): at most 2 candidates, first one that passes the feasibility gate is taken. Candidate 1 passed, so candidate 2 was not gated.

## Candidate 1: From Arabic Sentiment Analysis to Sarcasm Detection: The ArSarcasm Dataset

- Venue and year: OSACT 4 workshop at LREC 2020, pages 32 to 39
- Authors: Ibrahim Abu-Farha (School of Informatics, The University of Edinburgh) and Walid Magdy (School of Informatics, The University of Edinburgh; The Alan Turing Institute). Magdy is the second and last author. His supervision page lists Abu-Farha as a PhD student who graduated in 2023.
- Open-access URL: https://aclanthology.org/2020.osact-1.5.pdf (paper licensed CC-BY-NC per its first page)
- Code: none released. The repository holds the dataset only.
- Data: https://github.com/iabufarha/ArSarcasm at commit 62a114b6082e8ef652203605078de4bb16630380, MIT License (LICENSE file read). 10,547 labelled tweets in two CSV files (8,437 train, 2,110 test), 2.2 MB total.
- Feasibility gate:
  - Authorship: pass (professor is an author, affiliation verified on the PDF)
  - Access: pass (open PDF)
  - Artifact: pass for the annotation analysis (Table 3, Figures 1 to 3 are counts over the released CSV); partial for the baseline (Table 8 used a BiLSTM over Mazajak embeddings that are not a pip package, so only a scikit-learn stand-in on the same split fits)
  - Data: pass (public, MIT)
  - Compute fit: pass. The label counts take under a second with the Python standard library; a TF-IDF plus logistic regression run on 8,437 short texts is estimated at under a minute on a laptop CPU. No LLM generation.
  - Scale: full scale. A local stdlib tabulation on 2026-12-06 matched every Table 3 cell (for example 799 of 2,383 Egyptian tweets sarcastic; 1,682 of 10,547 sarcastic overall) and the Figure 3 shares (for example 1,257 of 2,558 originally positive tweets stayed positive, 49%).
- Substance scores (judgement, not measured): scientific value 18/30, centrality 22/25 (his group's Arabic sarcasm line, later extended into ArSarcasm-v2 and the WANLP 2021 shared task), headroom 14/20, scale invariance 15/15, application and fit 9/10. Total 78/100.
- Result: passes.

## Candidate 2: iSarcasm: A Dataset of Intended Sarcasm

- Authors: Silviu Oprea and Walid Magdy, cited in candidate 1 as arXiv:1911.03123
- Not gated: candidate 1 passed first, and quick depth stops there.

## Chosen paper

Chosen paper: From Arabic Sentiment Analysis to Sarcasm Detection: The ArSarcasm Dataset (Abu-Farha and Magdy, OSACT 2020). It is the winner because its central result (the annotation statistics and the sentiment label shift) is fully recomputable from a public MIT-licensed CSV in seconds on a CPU, and its baseline can be paired with a pip-only classifier on the published split. Tweets are raw user posts: none are shown on the site.
