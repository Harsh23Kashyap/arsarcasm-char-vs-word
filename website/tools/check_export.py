"""Check an exported case file against the site's data.json. Exit 0 if it matches, 1 otherwise."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main(path):
    exp = json.load(open(path, encoding="utf-8"))
    data_path = next(p for p in (os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")) if os.path.exists(p))
    data = json.load(open(data_path, encoding="utf-8"))
    problems = []
    for key in ("package_version", "data_sha256"):
        if exp.get(key) != data[key]:
            problems.append(f"{key} does not match data.json")
    ids = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= ids:
        problems.append("claim_ids missing or not in data.json")
    case = exp.get("case") or {}
    saved = next((c for c in data["cases"] if c["row"] == case.get("row")), None)
    if saved is None:
        problems.append("case row is not one of the saved cases")
    elif saved != case:
        problems.append("case fields differ from the saved case")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
