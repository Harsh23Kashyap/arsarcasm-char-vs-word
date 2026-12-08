# Exposure ledger

Every read of evaluation data before and after the seal.

- 2026-12-06, stage 3: label counts (dialect, sarcasm, sentiment, original_sentiment) of ArSarcasm_test.csv were tabulated to recount Table 3. No model was trained or scored on the test file.
- 2026-12-06, stage 6: two development-slice runs on ArSarcasm_train.csv only (80/20 stratified, seed 0): results/baseline-dev.json (no class weighting) and results/baseline-dev-balanced.json (balanced). The test file was not opened.
- Evaluation runner (scripts/run_evaluation.py) sealed, not run. The first read of test tweets by any model happens when it runs.
- 2026-12-06, stage 9: sealed evaluation ran once (results/evaluation/primary.json, receipt results/evaluation.receipt.json.gz). This was the first model read of the test file. AMENDMENT-1 then refit the same two arms once more to count discordant test tweets (results/evaluation-amend1/).
