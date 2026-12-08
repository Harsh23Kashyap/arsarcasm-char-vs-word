import json
import os
import subprocess
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import arsarcasm as a


def test_prf_known_counts():
    y = np.array([1, 1, 1, 0, 0, 0])
    pred = np.array([1, 1, 0, 1, 0, 0])
    p, r, f = a.prf(y, pred)
    assert (p, r) == (2 / 3, 2 / 3)
    assert f == pytest.approx(2 / 3)


def test_prf_no_positive_predictions():
    assert a.prf(np.array([1, 0]), np.array([0, 0])) == (0.0, 0.0, 0.0)


def test_bootstrap_identical_arms_is_zero():
    y = np.array([1, 0] * 50)
    pred = np.array([1, 1] * 50)
    obs, lo, hi, sd = a.paired_bootstrap(y, pred, pred, n=200)
    assert obs == lo == hi == 0.0 and sd == 0.0


def test_bootstrap_is_seeded():
    rng = np.random.default_rng(1)
    y = rng.integers(0, 2, 300)
    pa, pb = rng.integers(0, 2, 300), rng.integers(0, 2, 300)
    assert a.paired_bootstrap(y, pa, pb, n=100, seed=3) == a.paired_bootstrap(y, pa, pb, n=100, seed=3)


def test_oov_share():
    assert a.oov_share(["aa bb"], ["aa cc"]) == 0.5


def test_dialect_groups():
    assert a.is_dialectal("egypt") and not a.is_dialectal("msa")


def test_fit_predict_runs_both_arms():
    texts = ["حلو جدا", "سيء جدا", "حلو كثير", "سيء كثير"] * 5
    y = np.array([0, 1, 0, 1] * 5)
    for kind in ("word", "char"):
        assert len(a.fit_predict(kind, texts, y, texts[:4])) == 4


def test_dev_split_never_uses_test_sizes():
    texts = [str(i) for i in range(100)]
    y = np.array([1] * 20 + [0] * 80)
    (tr, ty, _), (dv, dy, _) = a.dev_split(texts, y, ["msa"] * 100)
    assert len(tr) == 80 and len(dv) == 20 and dy.sum() == 4
    assert not set(tr) & set(dv)


def test_runner_refuses_when_seal_changed(tmp_path):
    import shutil
    pkg = tmp_path / "pkg"
    (pkg / "results").mkdir(parents=True)
    shutil.copytree(os.path.join(PKG, "src"), pkg / "src")
    shutil.copytree(os.path.join(PKG, "scripts"), pkg / "scripts")
    (pkg / "PROTOCOL.md").write_text("sealed")
    (pkg / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    toolkit = os.path.abspath(os.path.join(PKG, "..", "..", "toolkit"))
    env = dict(os.environ, PYTHONPATH=toolkit)
    proc = subprocess.run([sys.executable, str(pkg / "scripts" / "run_evaluation.py")], capture_output=True, text=True, env=env)
    assert proc.returncode != 0 and "seal check failed" in proc.stderr


def test_runner_refuses_existing_results(tmp_path):
    import hashlib
    import shutil
    pkg = tmp_path / "pkg"
    (pkg / "results" / "evaluation").mkdir(parents=True)
    shutil.copytree(os.path.join(PKG, "src"), pkg / "src")
    shutil.copytree(os.path.join(PKG, "scripts"), pkg / "scripts")
    (pkg / "PROTOCOL.md").write_text("sealed")
    digest = hashlib.sha256(b"sealed").hexdigest()
    (pkg / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": digest}}))
    (pkg / "results" / "evaluation" / "primary.json").write_text("{}")
    toolkit = os.path.abspath(os.path.join(PKG, "..", "..", "toolkit"))
    env = dict(os.environ, PYTHONPATH=toolkit)
    proc = subprocess.run([sys.executable, str(pkg / "scripts" / "run_evaluation.py")], capture_output=True, text=True, env=env)
    assert proc.returncode != 0 and "exists" in proc.stderr
