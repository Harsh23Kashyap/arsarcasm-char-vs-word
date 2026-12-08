"""Independent validator for results/evaluation/primary.json and results/evaluation-amend1/discordant.json.

Written from PROTOCOL.md and the released CSVs only. Does not import src/ or scripts/.
Refits both arms with scikit-learn as PROTOCOL.md describes, recomputes every reported number,
checks identities, splits and hashes, then plants corruptions and confirms each is rejected.
Run with the package venv: environment/.venv/bin/python validate/validate_primary.py
"""
import copy
import csv
import hashlib
import io
import json
import os
import sys

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "..", "..", "cache", "arsarcasm", "ArSarcasm", "dataset")
PRIMARY = "results/evaluation/primary.json"
DISCORDANT = "results/evaluation-amend1/discordant.json"
OUT = os.environ.get("VALIDATION_OUT", os.path.join(PKG, "results", "primary-validation.json"))
HASHES = {  # FEASIBILITY.md
    "train": "6705a3d11572a6f20d41e32a38abee1462c38aa93eec7d9996db8545a3da5364",
    "test": "1a0e0df65d6dde96f7e01ad81c512bf8397cc9b66a7b3ff2fa0318b793883a34",
}
DIALECTAL = {"egypt", "gulf", "levant", "magreb"}
EXACT = 1e-9
BOOT_TOL = 0.01  # bootstrap RNG is not specified in PROTOCOL.md, so intervals get a loose tolerance


def sha(b):
    return hashlib.sha256(b).hexdigest()


def parse(raw):
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"), newline="")))
    texts = [r["tweet"] for r in rows]
    y = np.array([1 if r["sarcasm"] == "True" else 0 for r in rows])
    d = [r["dialect"] for r in rows]
    return texts, y, d


def prf(y, p, pos):
    tp = int(((p == pos) & (y == pos)).sum())
    fp = int(((p == pos) & (y != pos)).sum())
    fn = int(((p != pos) & (y == pos)).sum())
    pr = tp / (tp + fp) if tp + fp else 0.0
    rc = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * pr * rc / (pr + rc) if pr + rc else 0.0
    return pr, rc, f


def fit(kind, tr_t, tr_y, te_t):
    if kind == "word":
        v = TfidfVectorizer(sublinear_tf=True)
    else:
        v = TfidfVectorizer(sublinear_tf=True, analyzer="char_wb", ngram_range=(2, 5), min_df=2)
    m = LogisticRegression(C=1.0, solver="liblinear", class_weight="balanced")
    m.fit(v.fit_transform(tr_t), tr_y)
    return m.predict(v.transform(te_t))


def boot(y, a, b, n=2000, seed=0):
    rng = np.random.default_rng(seed)
    obs = prf(y, b, 1)[2] - prf(y, a, 1)[2]
    ds = []
    for _ in range(n):
        i = rng.integers(0, len(y), len(y))
        ds.append(prf(y[i], b[i], 1)[2] - prf(y[i], a[i], 1)[2])
    return obs, float(np.percentile(ds, 2.5)), float(np.percentile(ds, 97.5)), float(np.std(ds))


def oov(tr_t, te_t):
    tok = TfidfVectorizer().build_analyzer()
    vocab = {w for t in tr_t for w in tok(t)}
    toks = [w for t in te_t for w in tok(t)]
    return sum(w not in vocab for w in toks) / len(toks)


def recompute(train_raw, test_raw):
    tr_t, tr_y, _ = parse(train_raw)
    te_t, te_y, te_d = parse(test_raw)
    p = {k: fit(k, tr_t, tr_y, te_t) for k in ("word", "char")}
    r = {"n_train": len(tr_y), "n_train_sarcastic": int(tr_y.sum()), "n_test": len(te_y),
         "n_test_sarcastic": int(te_y.sum()), "arms": {}, "groups": {}}
    for k in p:
        sp, sr, sf = prf(te_y, p[k], 1)
        r["arms"][k] = {"sarcastic_precision": sp, "sarcastic_recall": sr, "sarcastic_f1": sf,
                        "non_sarcastic_f1": prf(te_y, p[k], 0)[2]}
    obs, lo, hi, sd = boot(te_y, p["word"], p["char"])
    r["primary"] = {"char_minus_word_sarcastic_f1": obs, "ci95": [lo, hi], "bootstrap_sd": sd}
    for g, keep in (("dialectal", lambda x: x in DIALECTAL), ("msa", lambda x: x == "msa")):
        idx = [i for i, x in enumerate(te_d) if keep(x)]
        go, glo, ghi, _ = boot(te_y[idx], p["word"][idx], p["char"][idx])
        r["groups"][g] = {"n": len(idx), "n_sarcastic": int(te_y[idx].sum()), "gain": go,
                          "ci95": [glo, ghi], "oov_share": oov(tr_t, [te_t[i] for i in idx])}
    diff = p["word"] != p["char"]
    r["discordant"] = {"n_test": len(te_y), "discordant": int(diff.sum()),
                       "char_right_word_wrong": int((diff & (p["char"] == te_y)).sum()),
                       "word_right_char_wrong": int((diff & (p["word"] == te_y)).sum())}
    r["dialect_values"] = sorted(set(te_d))
    return r


def close(a, b, tol):
    return abs(a - b) < tol


def check(prim, disc, train_raw, test_raw, rec):
    """Return a list of (name, ok, detail). rec is the recomputation from the untouched data."""
    c = []
    add = lambda n, ok, d="": c.append((n, bool(ok), d))
    add("train csv sha256", sha(train_raw) == HASHES["train"])
    add("test csv sha256", sha(test_raw) == HASHES["test"])
    _, tr_y, _ = parse(train_raw)
    _, te_y, te_d = parse(test_raw)
    add("n_train recount 8437", prim["n_train"] == len(tr_y) == 8437)
    add("train sarcastic 1337 (PROTOCOL.md)", int(tr_y.sum()) == 1337)
    add("n_test recount 2110", prim["n_test"] == len(te_y) == 2110)
    add("n_test_sarcastic recount", prim["n_test_sarcastic"] == int(te_y.sum()))
    add("dialect values cover only the five protocol groups",
        set(te_d) <= DIALECTAL | {"msa"}, str(sorted(set(te_d))))
    g = prim["groups"]
    add("group sizes partition the test set", g["dialectal"]["n"] + g["msa"]["n"] == prim["n_test"])
    add("group sarcastic counts sum", g["dialectal"]["n_sarcastic"] + g["msa"]["n_sarcastic"] == prim["n_test_sarcastic"])
    for gname, keep in (("dialectal", lambda x: x in DIALECTAL), ("msa", lambda x: x == "msa")):
        idx = [i for i, x in enumerate(te_d) if keep(x)]
        add(f"{gname} membership recount", g[gname]["n"] == len(idx) and g[gname]["n_sarcastic"] == int(te_y[idx].sum()))
    n_pos = prim["n_test_sarcastic"]
    for k, a in prim["arms"].items():
        f = 2 * a["sarcastic_precision"] * a["sarcastic_recall"] / (a["sarcastic_precision"] + a["sarcastic_recall"])
        add(f"{k} F1 equals harmonic mean of P and R", close(f, a["sarcastic_f1"], EXACT))
        tp = round(a["sarcastic_recall"] * n_pos)
        pred_pos = round(tp / a["sarcastic_precision"])
        add(f"{k} P and R map to integer counts", close(tp / n_pos, a["sarcastic_recall"], EXACT)
            and close(tp / pred_pos, a["sarcastic_precision"], EXACT), f"tp {tp}, predicted sarcastic {pred_pos}")
        fp, fn = pred_pos - tp, n_pos - tp
        tn = prim["n_test"] - n_pos - fp
        nsf = 2 * tn / (2 * tn + fn + fp)
        add(f"{k} non-sarcastic F1 from the same confusion counts", close(nsf, a["non_sarcastic_f1"], EXACT))
        for m, v in a.items():
            add(f"{k} {m} matches independent refit", close(v, rec["arms"][k][m], EXACT), f"{v} vs {rec['arms'][k][m]}")
    pr = prim["primary"]
    add("primary equals char F1 minus word F1",
        close(pr["char_minus_word_sarcastic_f1"], prim["arms"]["char"]["sarcastic_f1"] - prim["arms"]["word"]["sarcastic_f1"], EXACT))
    add("primary matches independent refit", close(pr["char_minus_word_sarcastic_f1"], rec["primary"]["char_minus_word_sarcastic_f1"], EXACT))
    add("primary CI brackets the estimate", pr["ci95"][0] <= pr["char_minus_word_sarcastic_f1"] <= pr["ci95"][1])
    add("primary CI within bootstrap tolerance of independent bootstrap",
        all(close(a, b, BOOT_TOL) for a, b in zip(pr["ci95"], rec["primary"]["ci95"])), f"{pr['ci95']} vs {rec['primary']['ci95']}")
    add("bootstrap SD within tolerance", close(pr["bootstrap_sd"], rec["primary"]["bootstrap_sd"], BOOT_TOL))
    for gname in ("dialectal", "msa"):
        add(f"{gname} gain matches independent refit", close(g[gname]["gain"], rec["groups"][gname]["gain"], EXACT))
        add(f"{gname} gain CI within bootstrap tolerance",
            all(close(a, b, BOOT_TOL) for a, b in zip(g[gname]["ci95"], rec["groups"][gname]["ci95"])))
        add(f"{gname} OOV share matches independent recount", close(g[gname]["oov_share"], rec["groups"][gname]["oov_share"], EXACT),
            f"{g[gname]['oov_share']} vs {rec['groups'][gname]['oov_share']}")
    rd = rec["discordant"]
    add("discordant n_test", disc["n_test"] == prim["n_test"])
    add("discordant split sums", disc["char_right_word_wrong"] + disc["word_right_char_wrong"] == disc["discordant"])
    for k in ("discordant", "char_right_word_wrong", "word_right_char_wrong"):
        add(f"{k} matches independent refit", disc[k] == rd[k], f"{disc[k]} vs {rd[k]}")
    add("discordant floor is the protocol's 30", disc["floor"] == 30)
    # Two arms disagree on D tweets; char right on A, word right on B. Then TP_char - TP_word + TN_char - TN_word = A - B.
    corr = {}
    for k, a in prim["arms"].items():
        tp = round(a["sarcastic_recall"] * n_pos)
        fp = round(tp / a["sarcastic_precision"]) - tp
        corr[k] = tp + (prim["n_test"] - n_pos - fp)
    add("accuracy gap equals discordant split", corr["char"] - corr["word"] == disc["char_right_word_wrong"] - disc["word_right_char_wrong"])
    return c


def outcome(prim):
    d, (lo, hi) = prim["primary"]["char_minus_word_sarcastic_f1"], prim["primary"]["ci95"]
    if d >= 0.02 and lo > 0:
        return "support"
    if -0.02 <= lo and hi <= 0.02:
        return "tie"
    if hi < 0:
        return "refuted"
    return "inconclusive"


def main():
    with open(os.path.join(DATA, "ArSarcasm_train.csv"), "rb") as f:
        train_raw = f.read()
    with open(os.path.join(DATA, "ArSarcasm_test.csv"), "rb") as f:
        test_raw = f.read()
    prim = json.load(open(os.path.join(PKG, PRIMARY)))
    disc = json.load(open(os.path.join(PKG, DISCORDANT)))
    rec = recompute(train_raw, test_raw)
    checks = check(prim, disc, train_raw, test_raw, rec)

    def rejected(p, d, tr=train_raw, te=test_raw):
        return not all(ok for _, ok, _ in check(p, d, tr, te, rec))

    lines = test_raw.split(b"\n")
    tests = []
    p = copy.deepcopy(prim); p["arms"]["word"], p["arms"]["char"] = p["arms"]["char"], p["arms"]["word"]
    tests.append(("reorder: swap the word and char arms", rejected(p, disc)))
    tests.append(("reorder: swap two test csv rows", rejected(prim, disc, te=b"\n".join([lines[0], lines[2], lines[1]] + lines[3:]))))
    p = copy.deepcopy(prim); p["arms"]["char"]["sarcastic_f1"] += 0.001
    tests.append(("score change: char F1 +0.001", rejected(p, disc)))
    p = copy.deepcopy(prim); p["primary"]["char_minus_word_sarcastic_f1"] += 0.005
    tests.append(("score change: primary +0.005", rejected(p, disc)))
    p = copy.deepcopy(prim); p["groups"]["dialectal"]["n"] += 1; p["groups"]["msa"]["n"] -= 1
    tests.append(("membership change: move one tweet from msa to dialectal", rejected(p, disc)))
    te_mod = test_raw.replace(b"\nmsa,", b"\ngulf,", 1)
    tests.append(("membership change: relabel one test tweet's dialect", rejected(prim, disc, te=te_mod)))
    te_flip = test_raw.replace(b",True,", b",False,", 1)
    tests.append(("label flip: one sarcastic test label to False", rejected(prim, disc, te=te_flip)))
    d = copy.deepcopy(disc); d["discordant"] -= 1; d["char_right_word_wrong"] -= 1
    tests.append(("count change: discordant minus one", rejected(prim, d)))

    passed = all(ok for _, ok, _ in checks) and all(r for _, r in tests)
    out = {
        "validator": "validate/validate_primary.py",
        "inputs": {PRIMARY: sha(open(os.path.join(PKG, PRIMARY), "rb").read()),
                   DISCORDANT: sha(open(os.path.join(PKG, DISCORDANT), "rb").read()),
                   "ArSarcasm_train.csv": sha(train_raw), "ArSarcasm_test.csv": sha(test_raw)},
        "passed": passed,
        "checks": [{"name": n, "ok": ok, "detail": dt} for n, ok, dt in checks],
        "corruption_tests": [{"name": n, "rejected": r} for n, r in tests],
        "recomputed": {"primary_endpoint": rec["primary"]["char_minus_word_sarcastic_f1"],
                       "primary_ci95_independent_bootstrap": rec["primary"]["ci95"],
                       "outcome_from_reported": outcome(prim),
                       "n_test": rec["n_test"], "n_test_sarcastic": rec["n_test_sarcastic"],
                       "discordant": rec["discordant"]["discordant"],
                       "groups": {k: {"n": v["n"], "n_sarcastic": v["n_sarcastic"], "gain": v["gain"],
                                      "oov_share": v["oov_share"]} for k, v in rec["groups"].items()}},
        "tolerances": {"exact": EXACT, "bootstrap_interval_and_sd": BOOT_TOL,
                       "why": "PROTOCOL.md fixes 2,000 resamples, seed 0 and percentiles but not the RNG, so an independent bootstrap can only match approximately"},
    }
    if os.path.exists(OUT):
        sys.exit(f"{OUT} exists; a validation record is never overwritten")
    with open(OUT, "x") as f:
        json.dump(out, f, indent=1)
    bad = [n for n, ok, _ in checks if not ok] + [n for n, r in tests if not r]
    print(json.dumps({"passed": passed, "checks": len(checks), "corruptions": len(tests), "failures": bad}))


if __name__ == "__main__":
    main()
