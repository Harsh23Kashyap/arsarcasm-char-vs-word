# Data and licenses

| Item | Source | License | In this package |
|---|---|---|---|
| ArSarcasm train and test CSVs | https://github.com/iabufarha/ArSarcasm, commit 62a114b6082e8ef652203605078de4bb16630380 | MIT, Copyright (c) 2020 iabufarha | Not included. Download at that commit; sha256 of both files is in FEASIBILITY.md and checked by the scripts. |
| 10 test tweets on the site | Same test CSV | MIT | Included in website/build/cases.json and the site data, with handles, links, emails and long digit runs redacted. |
| Paper PDF | https://aclanthology.org/2020.osact-1.5.pdf | CC BY-NC | Not included. Cited for the method and the reported numbers. |
| Our code, results and site | This project | MIT (LICENSE) | Included. |
| Python packages (scikit-learn, numpy, scipy, pytest) | PyPI, pinned in environment/uv.lock | BSD-3-Clause for scikit-learn, numpy and scipy; MIT for pytest | Not included; installed by `uv sync --frozen`. |
| Vite, TypeScript | npm, pinned in website/package-lock.json | MIT, Apache 2.0 | Not included; build tools only. |

No dependency requires a license other than MIT for our code.
