"""AMENDMENT-1: count test tweets on which the word and char arms disagree (the protocol's discordant-pair floor)."""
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


def main():
    problems = check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    for name, digest in (("train", a.TRAIN_SHA256), ("test", a.TEST_SHA256)):
        if sha256_file(os.path.join(a.DATA_DIR, f"ArSarcasm_{name}.csv")) != digest:
            sys.exit(f"input hash mismatch: {name}")
    run_dir = os.path.join(PKG, "results", "evaluation-amend1")
    result_path = os.path.join(run_dir, "discordant.json")
    if os.path.exists(result_path):
        sys.exit("results/evaluation-amend1/discordant.json exists")
    os.makedirs(run_dir, exist_ok=True)
    progress = os.path.join(run_dir, "progress.jsonl")
    append_progress(progress, {"t": time.time(), "event": "start"})
    tr_t, tr_y, _ = a.load("train")
    te_t, te_y, _ = a.load("test")
    word = a.fit_predict("word", tr_t, tr_y, te_t)
    char = a.fit_predict("char", tr_t, tr_y, te_t)
    differ = word != char
    out = {
        "n_test": int(len(te_y)),
        "discordant": int(differ.sum()),
        "char_right_word_wrong": int((differ & (char == te_y)).sum()),
        "word_right_char_wrong": int((differ & (word == te_y)).sum()),
        "floor": 30,
    }
    with open_new(result_path) as f:
        json.dump(out, f, indent=1)
    append_progress(progress, {"t": time.time(), "event": "done"})
    print(json.dumps(out))


if __name__ == "__main__":
    main()
