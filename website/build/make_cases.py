"""Write build/cases.json: a small set of real test tweets with both arms' calls and the terms that pushed each call.

Refits the two sealed arms on the full train file exactly as src/arsarcasm.py does, checks that the refit reproduces
the validated sarcastic F1 of both arms in results/evaluation/primary.json, then picks cases by fixed rules.
Handles, links, email addresses and long digit runs are replaced with tags before a tweet is stored.
"""
import json
import os
import re
import sys

import numpy as np
from sklearn.linear_model import LogisticRegression

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(PKG, "src"))
import arsarcasm as A  # noqa: E402

OUT = os.path.join(HERE, "cases.json")
EMAIL = re.compile(r"\S+@\S+\.\w+")
HANDLE = re.compile(r"@\w+")
LINK = re.compile(r"https?://\S+|www\.\S+")
PHONE = re.compile(r"\+?\d[\d\s-]{6,}\d")
# Rows read by hand and left out: each names a person in full (first and family name) or is crude.
EXCLUDE = {1164, 669, 950, 1489, 495, 257}


def redact(text):
    t = text.strip().strip('"').strip()
    t = EMAIL.sub("[email]", t)
    t = LINK.sub("[link]", t)
    t = HANDLE.sub("[user]", t)
    t = PHONE.sub("[number]", t)
    t = re.sub(r"^RT\s+\[user\]:?\s*", "", t)
    return re.sub(r"\s+", " ", t).strip()


def fit(kind, train_texts, train_y):
    vec = A.vectorizer(kind)
    clf = LogisticRegression(C=1.0, solver="liblinear", class_weight="balanced")
    clf.fit(vec.fit_transform(train_texts), train_y)
    return vec, clf


def top_terms(vec, clf, text, sign, k=4):
    row = vec.transform([text])
    names = vec.get_feature_names_out()
    contrib = row.multiply(clf.coef_[0]).tocoo()
    pairs = sorted(zip(contrib.col, contrib.data), key=lambda p: -sign * p[1])
    out = []
    for col, val in pairs:
        if sign * val <= 0 or len(out) == k:
            break
        term = names[col].strip()
        if len(term) >= 2 and term not in out and not re.search(r"[0-9A-Za-z@_\"/:.]", term):
            out.append(term)
    return out


def main():
    primary = json.load(open(os.path.join(PKG, "results", "evaluation", "primary.json")))
    tr_x, tr_y, _ = A.load("train")
    te_x, te_y, te_d = A.load("test")
    models = {k: fit(k, tr_x, tr_y) for k in ("word", "char")}
    pred = {k: m[1].predict(m[0].transform(te_x)) for k, m in models.items()}
    for k in pred:
        got = A.f1_sarcastic(te_y, pred[k])
        assert abs(got - primary["arms"][k]["sarcastic_f1"]) < 1e-12, f"{k} refit F1 {got} differs from primary.json"

    groups = [
        ("char-only", lambda i: te_y[i] == 1 and pred["char"][i] == 1 and pred["word"][i] == 0, 4),
        ("word-only", lambda i: te_y[i] == 1 and pred["word"][i] == 1 and pred["char"][i] == 0, 2),
        ("char-false-alarm", lambda i: te_y[i] == 0 and pred["char"][i] == 1 and pred["word"][i] == 0, 2),
        ("both-right", lambda i: te_y[i] == 1 and pred["char"][i] == 1 and pred["word"][i] == 1, 2),
    ]
    cases = []
    for tag, rule, n in groups:
        pool = []
        for i in range(len(te_x)):
            if not rule(i) or i in EXCLUDE:
                continue
            t = redact(te_x[i])
            if re.search(r"[0-9A-Za-z٠-٩]", t.replace("[user]", "").replace("[link]", "")):
                continue
            if 40 <= len(t) <= 120:
                pool.append((len(t), i, t))
        for _, i, t in sorted(pool)[:n]:
            call = {k: ("sarcastic" if pred[k][i] else "not sarcastic") for k in pred}
            ev = {}
            for k, (vec, clf) in models.items():
                ev[k] = top_terms(vec, clf, te_x[i], 1 if pred[k][i] else -1)
            cases.append({"row": int(i), "group": tag, "dialect": te_d[i], "gold": "sarcastic" if te_y[i] else "not sarcastic",
                          "call": call, "evidence": ev, "tweet": t})
    json.dump({"source": "ArSarcasm_test.csv", "test_sha256": A.TEST_SHA256, "redacted": ["handles", "links", "email addresses", "digit runs of 8 or more"],
               "cases": cases}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", len(cases), "cases")


if __name__ == "__main__":
    main()
