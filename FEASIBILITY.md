# FEASIBILITY

Checked 2026-12-06 on a laptop CPU (Apple silicon, macOS).

## Tools

- uv 0.11.31 (Homebrew), Python 3.13.14 picked by uv for the environment.
- numpy 2.3.4, scipy 1.16.3, scikit-learn 1.7.2, pytest 8.4.2, pinned in environment/pyproject.toml and locked in environment/uv.lock.

## Install commands used

```
cd environment
uv lock
uv sync
```

## Inputs

- ArSarcasm commit 62a114b6082e8ef652203605078de4bb16630380 (MIT), in the shared cache under arsarcasm/ArSarcasm/dataset/.
- ArSarcasm_train.csv sha256 6705a3d11572a6f20d41e32a38abee1462c38aa93eec7d9996db8545a3da5364 (8,437 rows).
- ArSarcasm_test.csv sha256 1a0e0df65d6dde96f7e01ad81c512bf8397cc9b66a7b3ff2fa0318b793883a34 (2,110 rows).
- The runners check both hashes before reading.

## Preflight

- pytest: 10 of 10 tests passed (results/pytest-preseal.log).
- Development-slice run, both arms plus a 2,000-resample bootstrap: 2.1 s wall time per run (receipts in results/).
- The sealed evaluation trains on 8,437 tweets and scores 2,110, so it is expected to take seconds. No GPU, no network, no credentials.

## Not feasible here

- The paper's BiLSTM over Mazajak embeddings: no code was released and the embeddings are not a pip package. Unrun.
