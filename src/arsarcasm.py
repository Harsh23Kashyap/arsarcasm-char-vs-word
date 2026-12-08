"""Data loading, split, models, metrics and paired bootstrap for the ArSarcasm study."""
import csv
import os
import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

DATA_DIR = os.environ.get(
    "ARSARCASM_DATA",
    os.path.join(os.path.dirname(__file__), "..", "..", "..", "cache", "arsarcasm", "ArSarcasm", "dataset"),
)
TRAIN_SHA256 = "6705a3d11572a6f20d41e32a38abee1462c38aa93eec7d9996db8545a3da5364"
TEST_SHA256 = "1a0e0df65d6dde96f7e01ad81c512bf8397cc9b66a7b3ff2fa0318b793883a34"
TOKEN = re.compile(r"(?u)\b\w\w+\b")


def load(name):
    with open(os.path.join(DATA_DIR, f"ArSarcasm_{name}.csv"), encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    texts = [r["tweet"] for r in rows]
    y = np.array([r["sarcasm"] == "True" for r in rows], dtype=int)
    dialect = [r["dialect"] for r in rows]
    return texts, y, dialect


def dev_split(texts, y, dialect, seed=0):
    idx = np.arange(len(texts))
    tr, dv = train_test_split(idx, test_size=0.2, stratify=y, random_state=seed)
    pick = lambda ids: ([texts[i] for i in ids], y[ids], [dialect[i] for i in ids])
    return pick(tr), pick(dv)


def vectorizer(kind):
    if kind == "word":
        return TfidfVectorizer(analyzer="word", sublinear_tf=True)
    if kind == "char":
        return TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True)
    raise ValueError(kind)


def fit_predict(kind, train_texts, train_y, eval_texts, class_weight="balanced"):
    vec = vectorizer(kind)
    clf = LogisticRegression(C=1.0, solver="liblinear", class_weight=class_weight)
    clf.fit(vec.fit_transform(train_texts), train_y)
    return clf.predict(vec.transform(eval_texts))


def prf(y, pred, positive=1):
    tp = int(np.sum((pred == positive) & (y == positive)))
    fp = int(np.sum((pred == positive) & (y != positive)))
    fn = int(np.sum((pred != positive) & (y == positive)))
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


def f1_sarcastic(y, pred):
    return prf(y, pred, 1)[2]


def paired_bootstrap(y, pred_a, pred_b, n=2000, seed=0):
    """Resample tweets with replacement; return the observed F1(b) - F1(a) and the 2.5 and 97.5 percentiles."""
    rng = np.random.default_rng(seed)
    obs = f1_sarcastic(y, pred_b) - f1_sarcastic(y, pred_a)
    m = len(y)
    diffs = np.empty(n)
    for i in range(n):
        s = rng.integers(0, m, m)
        diffs[i] = f1_sarcastic(y[s], pred_b[s]) - f1_sarcastic(y[s], pred_a[s])
    return obs, float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5)), float(diffs.std(ddof=1))


def oov_share(train_texts, eval_texts):
    vocab = {t for x in train_texts for t in TOKEN.findall(x.lower())}
    toks = [t for x in eval_texts for t in TOKEN.findall(x.lower())]
    return sum(t not in vocab for t in toks) / len(toks) if toks else 0.0


def is_dialectal(d):
    return d != "msa"
