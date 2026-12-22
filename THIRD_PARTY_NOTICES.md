# Third-party notices

`iar-cspy-mcp` is licensed under the [MIT License](LICENSE). It depends on the
open source packages below at runtime. They are installed from PyPI (and
`iar-cspy` from GitHub) and are not copied into this repository.

The licenses were read from the installed package metadata of a clean
installation of version 0.2.x on Python 3.12 (`pip install .`). Versions float
within the constraints in `pyproject.toml`; the exact set of a release is in the
`requirements.lock.txt` and the CycloneDX SBOM attached to the GitHub Release,
which are the authoritative inventory. Regenerate this table when dependencies
change.

| Package | Version checked | License (as declared) |
| --- | --- | --- |
| iar-cspy | 0.2.0 | MIT |
| mcp | 1.30.0 | MIT |
| annotated-types | 0.8.0 | MIT |
| anyio | 4.16.0 | MIT |
| attrs | 26.1.0 | MIT |
| certifi | 2026.11.20 | MPL-2.0 |
| cffi | 2.1.1 | MIT-0 |
| click | 8.5.1 | BSD-3-Clause |
| cryptography | 51.0.1 | Apache-2.0 OR BSD-3-Clause |
| h11 | 0.16.0 | MIT |
| httpcore | 1.0.9 | BSD-3-Clause |
| httpx | 0.29.0 | BSD-3-Clause |
| httpx-sse | 0.4.3 | MIT |
| idna | 3.22 | BSD-3-Clause |
| ijson | 3.6.0 | BSD-3-Clause AND ISC |
| jsonschema | 4.26.0 | MIT |
| jsonschema-specifications | 2025.9.1 | MIT |
| ply | 3.11 | "BSD" (see below) |
| pycparser | 3.12 | BSD-3-Clause |
| pydantic | 2.14.4 | MIT |
| pydantic-settings | 2.16.4 | MIT |
| pydantic_core | 2.50.5 | MIT |
| PyJWT | 2.15.1 | MIT |
| python-dotenv | 1.2.4 | BSD-3-Clause |
| python-multipart | 0.0.37 | Apache-2.0 |
| referencing | 0.37.0 | MIT |
| rpds-py | 2026.9.1 | MIT |
| sse-starlette | 4.0.1 | BSD-3-Clause |
| starlette | 1.11.2 | BSD-3-Clause |
| thriftpy2 | 0.7.3 | MIT |
| typing-inspection | 0.4.5 | MIT |
| typing_extensions | 4.16.0 | PSF-2.0 |
| uvicorn | 0.58.0 | BSD-3-Clause |

## Licenses that need a closer look

These need a license review before a release is treated as cleared. They are
listed so the review is not forgotten; this file does not decide it.

- **certifi** is licensed under MPL-2.0, a file-level copyleft license. It is
  used unmodified, as a separately installed package, and is not vendored here.
  Redistributing it unmodified is generally straightforward, but the review
  should confirm the conditions that apply to how the package is distributed.
- **cffi** is licensed under MIT-0 (MIT No Attribution), a permissive license
  that needs no notice. It is an uncommon license identifier, so it needs to be
  confirmed as acceptable.
- **ply** declares only "BSD" in its metadata, without saying which variant. The
  upstream license text is a BSD 3-clause style license; the review should
  confirm that and record it.

## Not listed here

- Build and test tools (`setuptools`, `setuptools-scm`, `pytest`, ...) are not
  part of what a user installs.
- The IAR toolchain (CSpyServer2, the IDE) that the server drives is not
  distributed with this package and is licensed separately.
