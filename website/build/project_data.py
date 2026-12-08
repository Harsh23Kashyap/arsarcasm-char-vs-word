"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA = os.environ.get("ARSARCASM_DATA", os.path.join(PKG, "..", "..", "cache", "arsarcasm", "ArSarcasm", "dataset"))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            path = os.path.join(PKG, rel)
            if not os.path.exists(path):
                path = os.path.join(DATA, rel)
            assert sha256(path) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    primary = json.load(open(os.path.join(PKG, "results", "evaluation", "primary.json")))
    data["arms"] = {k: {m: primary["arms"][k][m] for m in ("sarcastic_precision", "sarcastic_recall", "sarcastic_f1")} for k in ("word", "char")}
    data["n_test"] = primary["n_test"]
    cases = json.load(open(os.path.join(os.path.dirname(__file__), "cases.json"), encoding="utf-8"))
    val = json.load(open(os.path.join(PKG, "results", "primary-validation.json")))
    assert cases["test_sha256"] == val["inputs"]["ArSarcasm_test.csv"], "cases come from a different test file"
    data["cases"] = cases["cases"]
    data["redacted"] = cases["redacted"]
    body = json.dumps(data, sort_keys=True, ensure_ascii=False)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
