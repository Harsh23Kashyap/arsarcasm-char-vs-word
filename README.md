# Character n-grams against word unigrams on ArSarcasm

This project uses the ArSarcasm dataset (Abu-Farha and Magdy, "From Arabic Sentiment Analysis to Sarcasm Detection: The ArSarcasm Dataset", OSACT 4 at LREC 2020) and asks one question: on the released test file, does a character 2 to 5 gram TF-IDF model find sarcastic tweets better than a word unigram TF-IDF model, when both use the same logistic regression, class weights and training tweets?

## Finding

On the 2,110 test tweets (345 sarcastic), the character model reached sarcastic F1 0.512 and the word unigram control reached 0.475. The difference is +0.037, with a 95% paired bootstrap interval of [0.003, 0.070] over 2,000 resamples. The sealed target (at least +0.02, lower end above 0) was met, and the models disagree on 264 of 2,110 tweets, above the floor of 30. Most of the gain is recall: 231 of 345 against 200 of 345. Full numbers are in FINDINGS.md and every public sentence is traced in CLAIMS.md and claims.json.

## What was reproduced, extended and built

- Reproduced: the dataset counts. A recount of the released CSVs matched every cell of the paper's Table 3 and the Figure 2 and 3 counts.
- Not reproduced: the paper's BiLSTM over Mazajak embeddings (no released code; the embeddings are not a pip package). A balanced word TF-IDF stand-in on a development slice reached sarcastic F1 0.467 against the reported 0.46, with recall above precision, the reverse of the paper (BASELINE_FIDELITY.md).
- Extended and measured: the sealed char against word comparison above (PROTOCOL.md, results/freeze.json) and a dialect check, which was descriptive only: gain 0.041 [-0.000, 0.081] on 700 dialectal tweets against 0.037 [-0.021, 0.092] on 1,410 MSA tweets.
- Application: a static site (website/) that shows 10 redacted test tweets where the models agree or disagree, with character pieces and word boxes marked, and an export of any case with a checker.

## Install and run

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

Data: clone https://github.com/iabufarha/ArSarcasm at commit 62a114b6082e8ef652203605078de4bb16630380 so that its dataset/ folder sits at ../../cache/arsarcasm/ArSarcasm/dataset/ from this folder, or set ARSARCASM_DATA to that folder (the validator reads the cache path only). The scripts check the sha256 of both CSV files.

- Validator: `environment/.venv/bin/python validate/validate_primary.py` (set VALIDATION_OUT to a new path to keep the saved record).
- Seal check: `PYTHONPATH=../../toolkit python3 -B -m prt check-seal .`
- Clean rerun: `environment/.venv/bin/python -B scripts/rerun_clean.py` (writes a new run directory and compares it with results/evaluation/primary.json).
- Site: `cd website && npm ci && npm run build && npm run check && npm run preview`.

## Evidence labels

Results carry one of: actual local execution, locally frozen, separately implemented local validation, clean rerun. The meaning of each is in FINDINGS.md beside the numbers it covers.

## Limits

- Both arms are linear TF-IDF stand-ins; nothing here compares character features with the paper's BiLSTM.
- At 2,110 tweets the detectable difference is about 0.046 F1 at 80% power; the observed +0.037 is below it.
- One split, one classifier setting, no tuning, no Arabic normalisation. User ids are not released, so tweets by one author cannot be grouped in the bootstrap.

## Licenses and credits

Our code is under the MIT License (LICENSE). The ArSarcasm dataset is MIT licensed by its authors; the paper is CC BY-NC and is not redistributed here. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

This project was written with AI assistance and checked by running the code. It is an independent study, not affiliated with or endorsed by the paper's authors or the University of Edinburgh.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
