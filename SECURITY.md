# Security policy

## Reporting a vulnerability

Please do not report security vulnerabilities in public issues, pull requests or
discussions.

IAR Systems is part of Qt Group. Reports are handled by the Qt Group Product
Security Incident Response Team (PSIRT) under Qt Group's
[Coordinated Vulnerability Disclosure Policy](https://www.qt.io/terms-conditions/coordinated-vulnerability-disclosure-policy-2026-09).

Report them privately in either way:

- by email to **psirt@qt.io**, naming `iar-cspy-mcp` in the subject;
- through GitHub: **Security** tab > **Report a vulnerability**
  (<https://github.com/iarsystems/cspy-mcp/security/advisories/new>).

Please include:

- the affected version (`iar-cspy-mcp --version`, which also prints the
  `iar-cspy` version) or commit;
- the transport (stdio or `--web`) and the `MCP_HOST` setting;
- the steps to reproduce, and what an attacker gains.

Response times, embargo, credit and safe harbor follow the CVD policy. Qt Group
is a CVE Numbering Authority and assigns the CVE. The fix is released as a new
version, and the advisory is published in this repository's **Security** tab
as the policy sets out.

## Scope

In scope: this repository (the MCP server, its tools, the release workflow and
the published release files).

Report vulnerabilities in the Python API under it
([`iar-cspy`](https://github.com/iarsystems/cspy-py)) the same way, in that
repository. Vulnerabilities in the IAR debugger itself (CSpyServer2, the IDE,
drivers) belong to the IAR product, not to this repository. Report them to
psirt@qt.io as well.

Not vulnerabilities by themselves:

- An MCP client, or an AI model driving it, doing what the tools allow. The
  tools control a debugger: they read and write target memory and registers,
  load and flash programs, and run macros, by design. Whoever can call the tools
  controls the debug session. See [Security](README.md#security) in the README.
- Exposing the HTTP transport to a network with `MCP_HOST` set to a
  non-loopback address. The server warns when you do this.

## Supported versions

Security fixes go into the latest release, and are released as a new version.
Upgrading is free: see "Releases and versions" in the [README](README.md).

| Version | Supported |
| --- | --- |
| Latest release | Yes |
| Older releases | No. Upgrade to the latest |

## Verifying a release

Each GitHub Release carries `SHA256SUMS`, a CycloneDX SBOM and signed
build-provenance attestations. Verify a downloaded file with:

```sh
gh attestation verify <file> --repo iarsystems/cspy-mcp
```

## Security advisories

Advisories are published under this repository's **Security** tab. To be told
about them, watch the repository with **Watch > Custom > Security alerts**.
