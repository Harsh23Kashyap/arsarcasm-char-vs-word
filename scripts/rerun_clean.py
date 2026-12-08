"""Clean rerun: re-run both arms, the bootstrap, the groups and the AMENDMENT-1 discordant count into
results/rerun-1/, then compare every field with the first run by PROTOCOL.md's rule (exact, below 1e-9).
Run with python -B and PYTHONDONTWRITEBYTECODE=1 in the existing locked venv."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import arsarcasm as a
import run_evaluation
from prt.integrity import append_progress, check_seal, open_new, sha256_file

TOL = 1e-9


def flatten(x, prefix=""):
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            out.update(flatten(v, f"{prefix}/{k}"))
        return out
    if isinstance(x, list):
        out = {}
        for i, v in enumerate(x):
            out.update(flatten(v, f"{prefix}/{i}"))
        return out
    return {prefix: x}


def main():
    problems = check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    for name, digest in (("train", a.TRAIN_SHA256), ("test", a.TEST_SHA256)):
        if sha256_file(os.path.join(a.DATA_DIR, f"ArSarcasm_{name}.csv")) != digest:
            sys.exit(f"input hash mismatch: {name}")
    run_dir = os.path.join(PKG, "results", "rerun-1")
    record = os.path.join(PKG, "results", "rerun.json")
    if os.path.exists(record) or os.path.exists(run_dir):
        sys.exit("rerun output exists; a rerun record is never overwritten")
    os.makedirs(run_dir)
    progress = os.path.join(run_dir, "progress.jsonl")
    append_progress(progress, {"t": time.time(), "event": "start"})
    train, test = a.load("train"), a.load("test")
    primary = run_evaluation.evaluate(train, test)
    tr_t, tr_y, _ = train
    te_t, te_y, _ = test
    word = a.fit_predict("word", tr_t, tr_y, te_t)
    char = a.fit_predict("char", tr_t, tr_y, te_t)
    differ = word != char
    disc = {"n_test": int(len(te_y)), "discordant": int(differ.sum()),
            "char_right_word_wrong": int((differ & (char == te_y)).sum()),
            "word_right_char_wrong": int((differ & (word == te_y)).sum()), "floor": 30}
    with open_new(os.path.join(run_dir, "primary.json")) as f:
        json.dump(primary, f, indent=1)
    with open_new(os.path.join(run_dir, "discordant.json")) as f:
        json.dump(disc, f, indent=1)
    append_progress(progress, {"t": time.time(), "event": "done"})

    differences, compared = [], []
    for label, first_path, new in (("primary", "results/evaluation/primary.json", primary),
                                   ("discordant", "results/evaluation-amend1/discordant.json", disc)):
        old = flatten(json.load(open(os.path.join(PKG, first_path))))
        fresh = flatten(json.loads(json.dumps(new)))
        for k in sorted(set(old) | set(fresh)):
            compared.append(f"{first_path}#{k}")
            o, n = old.get(k), fresh.get(k)
            if o is None or n is None or abs(float(o) - float(n)) >= TOL:
                differences.append({"field": f"{first_path}#{k}", "first": o, "rerun": n})
    out = {
        "label": "clean rerun",
        "environment": "existing locked venv environment/.venv (uv.lock, sealed); no new build; python -B with PYTHONDONTWRITEBYTECODE=1, so no bytecode cache is read or written; scikit-learn has no on-disk cache in this pipeline",
        "commands": ["cd ../../toolkit && PYTHONDONTWRITEBYTECODE=1 python3 -m prt heavy -- ./environment/.venv/bin/python -B ./scripts/rerun_clean.py"],
        "methods_rerun": ["word arm", "char arm", "paired bootstrap (primary and both groups)", "group OOV shares", "AMENDMENT-1 discordant count"],
        "output_dir": "results/rerun-1/",
        "compared": compared,
        "excluded_fields": ["progress.jsonl timestamps"],
        "tolerances": {"all numeric fields": f"absolute difference below {TOL} (PROTOCOL.md Rerun tolerance)"},
        "matched": not differences,
        "differences": differences,
    }
    with open_new(record) as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"matched": out["matched"], "fields": len(compared), "differences": len(differences)}))


if __name__ == "__main__":
    main()
