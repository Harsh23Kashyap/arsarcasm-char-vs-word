# SUBSTANCE

## What an expert learns

On the released ArSarcasm test split, character 2 to 5 gram TF-IDF beats word unigram TF-IDF by +0.037 sarcastic F1 [0.003, 0.070] (0.512 against 0.475, 2,110 tweets), mostly through recall, while the dialect split does not show where the gain comes from.

## Strongest objection

The gain is small and its interval lower end (0.003) is close to 0, below the 0.046 detectable difference at this sample size, and both arms are linear stand-ins with no normalisation or tuning, so a normalised or tuned word model, or the paper's BiLSTM, could erase it.

## Auditor verdict

Accept. All 8 claims trace to saved results with matching numbers (checked 2026-12-06), the primary target was sealed before the test file was scored, and the strongest objection is stated on the site, in FINDINGS.md and in the email. The result is narrow (one split, linear stand-ins, gain below the detectable difference), and the package says so; it is not thin.
