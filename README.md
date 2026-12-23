# Cyber Evidence Skills

**Evidence-first defensive cybersecurity workflows for AI coding assistants.**

Cyber Evidence Skills is a repository of 20 independently usable Agent Skills, designed for security engineers and software teams who need actionable findings, explicit scope, honest uncertainty, and verifiable remediation instead of a generic security checklist.

> Development preview v0.1.1. This is a skill library, not an automated vulnerability scanner, agent runtime, certification, or replacement for human security review.

## What is different?

- **Evidence before conclusions:** confirmed failures require direct evidence; uncertain findings stay suspected.
- **Coverage, not a false all-clear:** blocked and unreviewed components remain visible.
- **Close the loop:** a fix requires original evidence, current fix evidence, and passed verification before it can be marked resolved.
- **Agent security as a first-class concern:** separate reviews for AI-agent trust boundaries and third-party skill/MCP adoption.
- **Portable, low-side-effect design:** plain Markdown skills; no runtime hooks or offensive scripts; offline validator with Python's standard library.
- **Version integrity:** a checked-in SHA-256 manifest detects local release drift. It is not a signature or proof of trust.
- **Reproducible report contract:** JSON Schema, offline consistency validator and advisory release gate.

## Skill catalog

| Skill | Focus |
| --- | --- |
| [security-orchestrator](skills/security-orchestrator/SKILL.md) | Assessment |
| [scope-and-safety](skills/scope-and-safety/SKILL.md) | Governance |
| [threat-model](skills/threat-model/SKILL.md) | Design |
| [secure-code-review](skills/secure-code-review/SKILL.md) | Application security |
| [authz-identity-review](skills/authz-identity-review/SKILL.md) | Application security |
| [api-web-security](skills/api-web-security/SKILL.md) | Application security |
| [dependency-risk-review](skills/dependency-risk-review/SKILL.md) | Supply chain |
| [ci-supply-chain-review](skills/ci-supply-chain-review/SKILL.md) | Supply chain |
| [cloud-iac-review](skills/cloud-iac-review/SKILL.md) | Infrastructure |
| [secrets-exposure-response](skills/secrets-exposure-response/SKILL.md) | Operational security |
| [ai-agent-hardening](skills/ai-agent-hardening/SKILL.md) | AI security |
| [skill-mcp-review](skills/skill-mcp-review/SKILL.md) | AI security |
| [vulnerability-triage](skills/vulnerability-triage/SKILL.md) | Risk management |
| [patch-verification](skills/patch-verification/SKILL.md) | Quality assurance |
| [incident-triage](skills/incident-triage/SKILL.md) | Security operations |
| [phishing-triage](skills/phishing-triage/SKILL.md) | Security operations |
| [detection-coverage-review](skills/detection-coverage-review/SKILL.md) | Security operations |
| [data-protection-review](skills/data-protection-review/SKILL.md) | Data governance |
| [recovery-readiness](skills/recovery-readiness/SKILL.md) | Resilience |
| [evidence-report](skills/evidence-report/SKILL.md) | Governance |

## Start safely

1. Review the repository and the integrity manifest against a trusted release. Do not execute unreviewed code or trust a checksum distributed by an untrusted publisher.
2. Read [the scope skill](skills/scope-and-safety/SKILL.md) before any assessment involving external systems or sensitive data.
3. Select the most relevant skill from the catalog, then provide it with authorized local files or sanitized evidence. Example:
   - “Follow `skills/secure-code-review/SKILL.md` to review the supplied repository diff. Read-only; do not run network operations.”
   - “Follow `skills/patch-verification/SKILL.md` on this supplied patch and test log.”
   - “Follow `skills/skill-mcp-review/SKILL.md` to inspect these local manifests without installing or executing anything.”
4. For a broad assessment, start with [security-orchestrator](skills/security-orchestrator/SKILL.md) and hand findings to [evidence-report](skills/evidence-report/SKILL.md).
5. Use the JSON contract when machine-readable reporting is needed.

### Use in an AI assistant

Each skill has a self-contained folder and `SKILL.md` frontmatter following the [Agent Skills specification](https://agentskills.io/specification). Copy the selected folder into the skill location documented by your specific assistant, or provide the skill file manually. Candidate hosts include Codex and Claude Code; adapter, plugin-marketplace and automatic activation compatibility have **not** yet been runtime-tested. No auto-install script is provided.

### Offline validation

Python 3.10+; no package installation or internet connection is needed.
Run from the repository root:

```sh
python3 tools/validate.py repo
python3 -m unittest discover -s tests -v
python3 tools/validate.py report tests/fixtures/example-report.json
python3 tools/validate.py gate tests/fixtures/example-report.json
```

A gate outcome is advisory: `hold`, `insufficient-evidence`, or `candidate-for-human-review`. It does **not** prove that the input is true, complete, or safe. The CLI exits nonzero for malformed/inconsistent reports, not for adverse advisory decisions. Integrators must examine the decision field.

After an intentional, reviewed source change, refresh the release manifest:

```sh
python3 tools/validate.py refresh-integrity
python3 tools/validate.py repo
```

`refresh-integrity` lists every added, removed and changed file; review that list. Local-only paths named in `.gitignore` are never hashed. Never use manifest regeneration to hide an unexplained mismatch. A trusted signed release and independent provenance are future work.

## Repository layout

- `skills/`: independently readable skill directories.
- `catalog.json`: discovery metadata and handoff recommendations.
- `schemas/`: report structure; CLI checks additional inter-field consistency.
- `tools/`: local-only validator and advisory gate.
- `tests/`: executable structural and consistency tests; fictional example report.
- `docs/`: research, reporting contract, evaluation plan, Arabic quick start.
- `.github/workflows/`: CI workflow running the offline checks.

## Research, limitations and contribution

- [Comparative research and roadmap](docs/research-and-roadmap.md)
- [Report contract](docs/report-contract.md)
- [Behavioral evaluation plan](docs/evaluation.md)
- [دليل الاستخدام بالعربية](docs/quickstart-ar.md)
- [Contributing](CONTRIBUTING.md)
- [Security and responsible reporting](SECURITY.md)

The 20 skills are newly written. Existing public projects and standards were researched as design references, not copied or repackaged. No endorsement or affiliation is implied. This preview is not a claim of superior detection performance: cross-model execution and true-positive/false-positive benchmarking are pending.

**Terms:** free to use and to share unmodified copies; modification and sale require written permission. See [COPYRIGHT.md](COPYRIGHT.md). This is not an open-source license. Maintained by M. G. Elagmy.
