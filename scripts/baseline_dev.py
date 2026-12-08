"""Pre-seal development-slice run: word baseline fidelity check and discriminating-power check. Never reads the test file."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "toolkit"))
import arsarcasm as a
from prt.integrity import open_new, sha256_file

FLOOR = 0.05


def main(out, class_weight):
    texts, y, dialect = a.load("train")
    assert sha256_file(os.path.join(a.DATA_DIR, "ArSarcasm_train.csv")) == a.TRAIN_SHA256
    (tr_t, tr_y, _), (dv_t, dv_y, dv_d) = a.dev_split(texts, y, dialect)
    preds = {k: a.fit_predict(k, tr_t, tr_y, dv_t, class_weight) for k in ("word", "char")}
    scores = {}
    for k, p in preds.items():
        sp, sr, sf = a.prf(dv_y, p, 1)
        scores[k] = {"sarcastic_precision": sp, "sarcastic_recall": sr, "sarcastic_f1": sf,
                     "non_sarcastic_f1": a.prf(dv_y, p, 0)[2]}
    obs, lo, hi, sd = a.paired_bootstrap(dv_y, preds["word"], preds["char"])
    n_dev = len(dv_y)
    n_min = math.ceil(n_dev * (1.96 * sd / FLOOR) ** 2)
    mask = {"dialectal": [a.is_dialectal(d) for d in dv_d], "msa": [not a.is_dialectal(d) for d in dv_d]}
    oov = {g: a.oov_share(tr_t, [t for t, m in zip(dv_t, ms) if m]) for g, ms in mask.items()}
    record = {
        "slice": "train.csv 80/20 stratified seed 0", "class_weight": class_weight, "n_train": len(tr_y), "n_dev": n_dev,
        "n_dev_sarcastic": int(dv_y.sum()), "scores": scores,
        "char_minus_word_f1": {"observed": obs, "ci95": [lo, hi], "bootstrap_sd": sd},
        "precision_floor_halfwidth": FLOOR, "n_min_for_floor": n_min,
        "projected_halfwidth_at_test_2110": 1.96 * sd * math.sqrt(n_dev / 2110),
        "dev_oov_share": oov, "dev_group_sizes": {g: int(sum(m)) for g, m in mask.items()},
    }
    with open_new(out) as f:
        json.dump(record, f, indent=1)
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], None if sys.argv[2] == "none" else sys.argv[2])
