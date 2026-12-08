"""Sealed evaluation: word against char n-grams on the released test split. Refuses to run if the seal changed or results exist."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import arsarcasm as a
from prt.integrity import append_progress, check_seal, open_new, sha256_file

N_BOOT = 2000
SEED = 0


def evaluate(train, test):
    tr_t, tr_y, _ = train
    te_t, te_y, te_d = test
    preds = {k: a.fit_predict(k, tr_t, tr_y, te_t) for k in ("word", "char")}
    out = {"n_train": len(tr_y), "n_test": len(te_y), "n_test_sarcastic": int(te_y.sum()), "arms": {}, "groups": {}}
    for k, p in preds.items():
        sp, sr, sf = a.prf(te_y, p, 1)
        out["arms"][k] = {"sarcastic_precision": sp, "sarcastic_recall": sr, "sarcastic_f1": sf,
                          "non_sarcastic_f1": a.prf(te_y, p, 0)[2]}
    obs, lo, hi, sd = a.paired_bootstrap(te_y, preds["word"], preds["char"], N_BOOT, SEED)
    out["primary"] = {"char_minus_word_sarcastic_f1": obs, "ci95": [lo, hi], "bootstrap_sd": sd}
    for g, keep in (("dialectal", a.is_dialectal), ("msa", lambda d: not a.is_dialectal(d))):
        idx = [i for i, d in enumerate(te_d) if keep(d)]
        gy = te_y[idx]
        go, glo, ghi, _ = a.paired_bootstrap(gy, preds["word"][idx], preds["char"][idx], N_BOOT, SEED)
        out["groups"][g] = {"n": len(idx), "n_sarcastic": int(gy.sum()), "gain": go, "ci95": [glo, ghi],
                            "oov_share": a.oov_share(tr_t, [te_t[i] for i in idx])}
    return out


def main():
    problems = check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    run_dir = os.path.join(PKG, "results", "evaluation")
    result_path = os.path.join(run_dir, "primary.json")
    if os.path.exists(result_path):
        sys.exit("results/evaluation/primary.json exists; start a new run directory with an amendment")
    for name, digest in (("train", a.TRAIN_SHA256), ("test", a.TEST_SHA256)):
        if sha256_file(os.path.join(a.DATA_DIR, f"ArSarcasm_{name}.csv")) != digest:
            sys.exit(f"input hash mismatch: {name}")
    progress = os.path.join(run_dir, "progress.jsonl")
    os.makedirs(run_dir, exist_ok=True)
    append_progress(progress, {"t": time.time(), "event": "start"})
    out = evaluate(a.load("train"), a.load("test"))
    with open_new(result_path) as f:
        json.dump(out, f, indent=1)
    append_progress(progress, {"t": time.time(), "event": "done"})
    print(json.dumps(out["primary"]))


if __name__ == "__main__":
    main()
