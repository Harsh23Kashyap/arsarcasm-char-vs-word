# Environment

Setup on a fresh machine with uv installed:

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

The data is the ArSarcasm repository at commit 62a114b6082e8ef652203605078de4bb16630380 (https://github.com/iabufarha/ArSarcasm). Put its dataset/ folder at cache/arsarcasm/ArSarcasm/dataset/ three levels above src/, or set ARSARCASM_DATA to that folder. The scripts check the sha256 of both CSV files listed in FEASIBILITY.md.

Development-slice run (train file only):

```
.venv/bin/python ../scripts/baseline_dev.py ../results/<new-name>.json balanced
```

Sealed evaluation (writes results/evaluation/, refuses to overwrite):

```
.venv/bin/python ../scripts/run_evaluation.py
```
